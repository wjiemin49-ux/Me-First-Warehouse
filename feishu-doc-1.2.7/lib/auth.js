const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

// Keep dotenv loading local to the current workspace or the skill itself.
const possibleEnvPaths = [
  path.resolve(process.cwd(), '.env'),
  path.resolve(__dirname, '../.env')
];

for (const envPath of possibleEnvPaths) {
  if (fs.existsSync(envPath)) {
    try {
      require('dotenv').config({ path: envPath });
      break;
    } catch (e) {
      // Ignore load error
    }
  }
}

let tokenCache = {
  token: null,
  expireTime: 0
};

let opBinaryCache = null;
const opSecretCache = new Map();

function loadConfig() {
  const configPath = path.join(__dirname, '../config.json');
  let config = {};
  if (fs.existsSync(configPath)) {
    try {
      config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
    } catch (e) {
      console.error("Failed to parse config.json");
    }
  }
  
  return config;
}

function isOpReference(value) {
  return typeof value === 'string' && value.trim().startsWith('op://');
}

function getOpCandidates() {
  const candidates = [];

  if (process.env.OP_BINARY) {
    candidates.push(process.env.OP_BINARY);
  }

  if (process.platform === 'win32') {
    if (process.env.LOCALAPPDATA) {
      candidates.push(path.join(process.env.LOCALAPPDATA, 'Microsoft', 'WinGet', 'Links', 'op.exe'));
      candidates.push(path.join(process.env.LOCALAPPDATA, 'Microsoft', 'WinGet', 'Packages', 'AgileBits.1Password.CLI_Microsoft.Winget.Source_8wekyb3d8bbwe', 'op.exe'));
    }
    candidates.push(path.join(process.env.ProgramFiles || 'C:\\Program Files', '1Password CLI', 'op.exe'));
  } else {
    const windowsHome = process.env.WSL_WIN_HOME ||
      path.posix.join('/mnt/c/Users', process.env.WSL_USER || os.userInfo().username);
    candidates.push('op');
    candidates.push(path.posix.join(windowsHome, 'AppData/Local/Microsoft/WinGet/Links/op.exe'));
    candidates.push(path.posix.join(windowsHome, 'AppData/Local/Microsoft/WinGet/Packages/AgileBits.1Password.CLI_Microsoft.Winget.Source_8wekyb3d8bbwe/op.exe'));
  }

  candidates.push('op');
  return [...new Set(candidates.filter(Boolean))];
}

function canExecuteOp(candidate) {
  try {
    execFileSync(candidate, ['--version'], { stdio: 'ignore' });
    return true;
  } catch (e) {
    return false;
  }
}

function getOpBinary() {
  if (opBinaryCache) {
    return opBinaryCache;
  }

  for (const candidate of getOpCandidates()) {
    if (candidate !== 'op' && !fs.existsSync(candidate)) {
      continue;
    }
    if (canExecuteOp(candidate)) {
      opBinaryCache = candidate;
      return candidate;
    }
  }

  throw new Error('1Password CLI not found. Install op and enable desktop app integration before using op:// references.');
}

function resolveSecretValue(value) {
  if (!isOpReference(value)) {
    return value;
  }

  const reference = value.trim();
  if (opSecretCache.has(reference)) {
    return opSecretCache.get(reference);
  }

  const opBinary = getOpBinary();
  try {
    const secret = execFileSync(opBinary, ['read', reference], { encoding: 'utf8' }).trim();
    if (!secret) {
      throw new Error('reference resolved to an empty value');
    }
    opSecretCache.set(reference, secret);
    return secret;
  } catch (error) {
    const stderr = (error.stderr || '').toString().trim();
    const stdout = (error.stdout || '').toString().trim();
    const detail = stderr || stdout || error.message;
    throw new Error(`Failed to resolve 1Password reference ${reference}: ${detail}`);
  }
}

function loadResolvedConfig() {
  const config = loadConfig();
  return {
    app_id: resolveSecretValue(process.env.FEISHU_APP_ID || config.app_id),
    app_secret: resolveSecretValue(process.env.FEISHU_APP_SECRET || config.app_secret)
  };
}

const TOKEN_CACHE_FILE = process.env.FEISHU_DOC_TOKEN_CACHE_FILE ||
  path.join(os.homedir(), '.feishu-doc', 'tenant_access_token.json');

function setPrivatePermissions(filePath) {
  if (process.platform === 'win32') {
    return;
  }
  try {
    fs.chmodSync(filePath, 0o600);
  } catch (e) {
    // Ignore permission hardening failures on unsupported filesystems.
  }
}

async function getTenantAccessToken(forceRefresh = false) {
  const now = Math.floor(Date.now() / 1000);

  // Try to load from disk first
  if (!forceRefresh && !tokenCache.token && fs.existsSync(TOKEN_CACHE_FILE)) {
    try {
      const saved = JSON.parse(fs.readFileSync(TOKEN_CACHE_FILE, 'utf8'));
      // Handle both 'expire' (standard) and 'expireTime' (legacy)
      const expiry = saved.expire || saved.expireTime;
      if (saved.token && expiry > now) {
        tokenCache.token = saved.token;
        tokenCache.expireTime = expiry; // Keep internal consistency
      }
    } catch (e) {
      // Ignore corrupted cache
    }
  }

  // Force Refresh: Delete memory cache and file cache
  if (forceRefresh) {
    tokenCache.token = null;
    tokenCache.expireTime = 0;
    try { if (fs.existsSync(TOKEN_CACHE_FILE)) fs.unlinkSync(TOKEN_CACHE_FILE); } catch(e) {}
  }

  if (tokenCache.token && tokenCache.expireTime > now) {
    return tokenCache.token;
  }

  const config = loadResolvedConfig();
  if (!config.app_id || !config.app_secret) {
    throw new Error("Missing app_id or app_secret. Please set FEISHU_APP_ID and FEISHU_APP_SECRET environment variables or create a config.json file.");
  }

  let lastError;
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const response = await fetch('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          "app_id": config.app_id,
          "app_secret": config.app_secret
        }),
        timeout: 5000 // 5s timeout
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.code !== 0) {
        throw new Error(`Failed to get tenant_access_token: ${data.msg}`);
      }

      tokenCache.token = data.tenant_access_token;
      tokenCache.expireTime = now + data.expire - 60; // Refresh 1 minute early

      // Persist to disk (Unified Format)
      try {
        const cacheDir = path.dirname(TOKEN_CACHE_FILE);
        if (!fs.existsSync(cacheDir)) {
          fs.mkdirSync(cacheDir, { recursive: true });
        }
        // Save using 'expire' to match other skills
        fs.writeFileSync(TOKEN_CACHE_FILE, JSON.stringify({
             token: tokenCache.token,
             expire: tokenCache.expireTime
        }, null, 2));
        setPrivatePermissions(TOKEN_CACHE_FILE);
      } catch (e) {
        console.error("Failed to save token cache:", e.message);
      }

      return tokenCache.token;

    } catch (error) {
      lastError = error;
      if (attempt < 3) {
        const delay = 1000 * Math.pow(2, attempt - 1);
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }
  }

  throw lastError || new Error("Failed to retrieve access token after retries");
}

module.exports = {
  getTenantAccessToken
};
