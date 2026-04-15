---
name: autoresearch
description: "Use when running autonomous goal-directed iteration loops for planning, debugging, fixing, security review, shipping, scenario generation, prediction, or codebase learning."
version: 1.8.2
---
# Claude Autoresearch — Autonomous Goal-directed Iteration

Inspired by [Karpathy's autoresearch](https://github.com/karpathy/autoresearch). Applies constraint-driven autonomous iteration to ANY work — not just ML research.

**Core idea:** You are an autonomous agent. Modify → Verify → Keep/Discard → Repeat.

## MANDATORY: Interactive Setup Gate

**CRITICAL — READ THIS FIRST BEFORE ANY ACTION:**

For ALL commands (`/autoresearch`, `/autoresearch:plan`, `/autoresearch:debug`, `/autoresearch:fix`, `/autoresearch:security`, `/autoresearch:ship`, `/autoresearch:scenario`, `/autoresearch:predict`, `/autoresearch:learn`):

1. **Check if the user provided ALL required context inline** (Goal, Scope, Metric, flags, etc.)
2. **If ANY required context is missing → you MUST use `AskUserQuestion` to collect it BEFORE proceeding to any execution phase.** DO NOT skip this step. DO NOT proceed without user input.
3. Each subcommand's reference file has an "Interactive Setup" section — follow it exactly when context is missing.

| Command | Required Context | If Missing → Ask |
|---------|-----------------|-----------------|
| `/autoresearch` | Goal, Scope, Metric, Direction, Verify | Batch 1 (4 questions) + Batch 2 (3 questions) from Setup Phase below |
| `/autoresearch:plan` | Goal | Ask via `AskUserQuestion` per `references/plan-workflow.md` |
| `/autoresearch:debug` | Issue/Symptom, Scope | 4 batched questions per `references/debug-workflow.md` |
| `/autoresearch:fix` | Target, Scope | 4 batched questions per `references/fix-workflow.md` |
| `/autoresearch:security` | Scope, Depth | 3 batched questions per `references/security-workflow.md` |
| `/autoresearch:ship` | What/Type, Mode | 3 batched questions per `references/ship-workflow.md` |
| `/autoresearch:scenario` | Scenario, Domain | 4-8 adaptive questions per `references/scenario-workflow.md` |
| `/autoresearch:predict` | Scope, Goal | 3-4 batched questions per `references/predict-workflow.md` |
| `/autoresearch:learn` | Mode, Scope | 4 batched questions per `references/learn-workflow.md` |

**YOU MUST NOT start any loop, phase, or execution without completing interactive setup when context is missing. This is a BLOCKING prerequisite.**

## Subcommands

| Subcommand | Purpose |
|------------|---------|
| `/autoresearch` | Run the autonomous loop (default) |
| `/autoresearch:plan` | Interactive wizard to build Scope, Metric, Direction & Verify from a Goal |
| `/autoresearch:security` | Autonomous security audit: STRIDE threat model + OWASP Top 10 + red-team (4 adversarial personas) |
| `/autoresearch:ship` | Universal shipping workflow: ship code, content, marketing, sales, research, or anything |
| `/autoresearch:debug` | Autonomous bug-hunting loop: scientific method + iterative investigation until codebase is clean |
| `/autoresearch:fix` | Autonomous fix loop: iteratively repair errors (tests, types, lint, build) until zero remain |
| `/autoresearch:scenario` | Scenario-driven use case generator: explore situations, edge cases, and derivative scenarios |
| `/autoresearch:predict` | Multi-persona swarm prediction: pre-analyze code from multiple expert perspectives before acting |
| `/autoresearch:learn` | Autonomous codebase documentation engine: scout, learn, generate/update docs with validation-fix loop |

### /autoresearch:security — Autonomous Security Audit

Runs a STRIDE + OWASP-oriented security audit through the autoresearch loop.

Load: `references/security-workflow.md` for the full protocol.

Key behaviors:

- Recon the codebase, assets, trust boundaries, and attack surface before testing.
- Require code evidence for every finding: file location plus attack scenario.
- Track coverage across OWASP Top 10 and STRIDE, then write structured reports under `security/{YYMMDD}-{HHMM}-{audit-slug}/`.

Key flags:

- `--diff` — audit only files changed since the last audit
- `--fix` — auto-fix confirmed Critical/High findings after the audit
- `--fail-on {severity}` — exit non-zero if findings meet the threshold

### /autoresearch:ship — Universal Shipping Workflow

Ships code, content, marketing, research, or design through an identify → checklist → prepare → dry-run → ship → verify workflow.

Load: `references/ship-workflow.md` for the full protocol.

Key behaviors:

- Auto-detect what is being shipped and generate mechanically verifiable gates.
- Use the autoresearch loop to clear readiness failures before the actual ship step.
- Write shipment artifacts under `ship/{YYMMDD}-{HHMM}-{ship-slug}/`.

Key flags:

- `--dry-run` — validate without actually shipping
- `--auto` — auto-approve a clean dry-run gate
- `--rollback` — undo the last reversible ship action
- `--monitor N` — run post-ship monitoring for N minutes
- `--type <type>` — override auto-detection
- `--checklist-only` — stop after checklist evaluation

### /autoresearch:scenario — Scenario-Driven Use Case Generator

Generates, expands, and stress-tests scenarios from a seed situation to uncover edge cases, failures, abuse paths, and derivative use cases.

Load: `references/scenario-workflow.md` for the full protocol.

Key behaviors:

- Decompose the scenario across exploration dimensions like happy path, errors, permissions, scale, abuse, and recovery.
- Keep only concrete, non-duplicate situations with trigger, flow, and expected outcome.
- Write artifacts under `scenario/{YYMMDD}-{HHMM}-{slug}/`.

Key flags:

- `--domain <type>` — software, product, business, security, or marketing
- `--depth <level>` — shallow, standard, or deep exploration
- `--scope <glob>` — limit files or features
- `--format <type>` — use-cases, user-stories, test-scenarios, threat-scenarios, or mixed
- `--focus <area>` — edge-cases, failures, security, scale, and so on

### /autoresearch:predict — Multi-Persona Swarm Prediction

Runs multi-persona analysis on a codebase or scope using expert roles like Architect, Security, Performance, Reliability, and Devil's Advocate.

Load: `references/predict-workflow.md` for the full protocol.

Key behaviors:

- Generate 3-8 personas from codebase context, run independent analysis, then force structured debate.
- Preserve dissent and minority findings instead of collapsing to consensus too early.
- Write artifacts under `predict/{YYMMDD}-{HHMM}-{slug}/`, including `handoff.json` for chaining.

Key flags:

- `--chain <targets>` — hand findings into debug, security, fix, ship, or scenario
- `--personas N` / `--rounds N` — control swarm size and debate depth
- `--depth <level>` — shallow, standard, or deep presets
- `--adversarial` — use adversarial personas
- `--budget <N>` / `--fail-on <severity>` — cap or gate findings
- `--scope <glob>` — limit analysis scope

### /autoresearch:learn — Autonomous Codebase Documentation Engine

Learns a codebase, generates or updates docs, validates them mechanically, then iterates until docs match the codebase.

Load: `references/learn-workflow.md` for the full protocol.

Modes:

| Mode | Purpose |
|------|---------|
| `init` | Generate docs from scratch |
| `update` | Refresh docs after changes |
| `check` | Read-only health and staleness review |
| `summarize` | Quick summary with inventory |

Key behaviors:

- Discover docs dynamically instead of relying on hardcoded file lists.
- Auto-select mode from repository state when possible.
- Run a validation-fix loop, capped at 3 retries, before finalizing.
- Write artifacts under `learn/{YYMMDD}-{HHMM}-{slug}/`.

Key flags:

- `--mode <mode>` — init, update, check, or summarize
- `--scope <glob>` — limit learning scope
- `--depth <level>` — quick, standard, or deep docs
- `--scan` — force fresh scout in summarize mode
- `--topics <list>` / `--file <name>` — focus on specific docs or topics
- `--no-fix` — skip validation-fix loop
- `--format <fmt>` — output format, markdown by default

### /autoresearch:plan — Goal → Configuration Wizard

Converts a plain-language goal into a validated, ready-to-execute autoresearch configuration.

Load: `references/plan-workflow.md` for full protocol.

**Quick summary:**

1. **Capture Goal** — ask what the user wants to improve (or accept inline text)
2. **Analyze Context** — scan codebase for tooling, test runners, build scripts
3. **Define Scope** — suggest file globs, validate they resolve to real files
4. **Define Metric** — suggest mechanical metrics, validate they output a number
5. **Define Direction** — higher or lower is better
6. **Define Verify** — construct the shell command, **dry-run it**, confirm it works
7. **Confirm & Launch** — present the complete config, offer to launch immediately

**Critical gates:**
- Metric MUST be mechanical (outputs a parseable number, not subjective)
- Verify command MUST pass a dry run on the current codebase before accepting
- Scope MUST resolve to ≥1 file

**Usage:**
```
/autoresearch:plan
Goal: Make the API respond faster

/autoresearch:plan Increase test coverage to 95%

/autoresearch:plan Reduce bundle size below 200KB
```

After the wizard completes, the user gets a ready-to-paste `/autoresearch` invocation — or can launch it directly.

## When to Activate

- User invokes `/autoresearch` → run the loop
- User invokes `/autoresearch:plan` → run the planning wizard
- User invokes `/autoresearch:security` → run the security audit
- User says "help me set up autoresearch", "plan an autoresearch run" → run the planning wizard
- User says "security audit", "threat model", "OWASP", "STRIDE", "find vulnerabilities", "red-team" → run the security audit
- User invokes `/autoresearch:ship` → run the ship workflow
- User says "ship it", "deploy this", "publish this", "launch this", "get this out the door" → run the ship workflow
- User invokes `/autoresearch:debug` → run the debug loop
- User says "find all bugs", "hunt bugs", "debug this", "why is this failing", "investigate" → run the debug loop
- User invokes `/autoresearch:fix` → run the fix loop
- User says "fix all errors", "make tests pass", "fix the build", "clean up errors" → run the fix loop
- User invokes `/autoresearch:scenario` → run the scenario loop
- User says "explore scenarios", "generate use cases", "what could go wrong", "stress test this feature", "edge cases for" → run the scenario loop
- User invokes `/autoresearch:learn` → run the learn workflow
- User says "learn this codebase", "generate docs", "document this project", "create documentation", "update docs", "check docs", "docs health" → run the learn workflow
- User invokes `/autoresearch:predict` → run the predict workflow
- User says "predict", "multi-perspective", "swarm analysis", "what do multiple experts think", "analyze from different angles" → run the predict workflow
- User says "work autonomously", "iterate until done", "keep improving", "run overnight" → run the loop
- Any task requiring repeated iteration cycles with measurable outcomes → run the loop

## Bounded Iterations

By default, autoresearch loops **forever** until manually interrupted. To run exactly N iterations, add `Iterations: N` to your inline config.

**Unlimited (default):**
```
/autoresearch
Goal: Increase test coverage to 90%
```

**Bounded (N iterations):**
```
/autoresearch
Goal: Increase test coverage to 90%
Iterations: 25
```

After N iterations Claude stops and prints a final summary with baseline → current best, keeps/discards/crashes. If the goal is achieved before N iterations, Claude prints early completion and stops.

### When to Use Bounded Iterations

| Scenario | Recommendation |
|----------|---------------|
| Run overnight, review in morning | Unlimited (default) |
| Quick 30-min improvement session | `Iterations: 10` |
| Targeted fix with known scope | `Iterations: 5` |
| Exploratory — see if approach works | `Iterations: 15` |
| CI/CD pipeline integration | `--iterations N` flag (set N based on time budget) |

## Setup Phase (Do Once)

**If the user provides Goal, Scope, Metric, and Verify inline** → extract them and proceed to step 5.

**CRITICAL: If ANY critical field is missing (Goal, Scope, Metric, Direction, or Verify), you MUST use `AskUserQuestion` to collect them interactively. DO NOT proceed to The Loop or any execution phase without completing this setup. This is a BLOCKING prerequisite.**

### Interactive Setup (when invoked without full config)

Scan the codebase first for smart defaults, then ask ALL questions in batched `AskUserQuestion` calls (max 4 per call). This gives users full clarity upfront.

**Batch 1 — Core config (4 questions in one call):**

Use a SINGLE `AskUserQuestion` call with these 4 questions:

| # | Header | Question | Options (smart defaults from codebase scan) |
|---|--------|----------|----------------------------------------------|
| 1 | `Goal` | "What do you want to improve?" | "Test coverage (higher)", "Bundle size (lower)", "Performance (faster)", "Code quality (fewer errors)" |
| 2 | `Scope` | "Which files can autoresearch modify?" | Suggested globs from project structure (e.g. "src/**/*.ts", "content/**/*.md") |
| 3 | `Metric` | "What number tells you if it got better? (must be a command output, not subjective)" | Detected options: "coverage % (higher)", "bundle size KB (lower)", "error count (lower)", "test pass count (higher)" |
| 4 | `Direction` | "Higher or lower is better?" | "Higher is better", "Lower is better" |

**Batch 2 — Verify + Guard + Launch (3 questions in one call):**

| # | Header | Question | Options |
|---|--------|----------|---------|
| 5 | `Verify` | "What command produces the metric? (I'll dry-run it to confirm)" | Suggested commands from detected tooling |
| 6 | `Guard` | "Any command that must ALWAYS pass? (prevents regressions)" | "npm test", "tsc --noEmit", "npm run build", "Skip — no guard" |
| 7 | `Launch` | "Ready to go?" | "Launch (unlimited)", "Launch with iteration limit", "Edit config", "Cancel" |

**After Batch 2:** Dry-run the verify command. If it fails, ask user to fix or choose a different command. If it passes, proceed with launch choice.

**IMPORTANT:** You MUST call `AskUserQuestion` with batched questions — never ask one at a time, and never skip this step. Users should see all config choices together for full context. DO NOT proceed to Setup Steps or The Loop without completing interactive setup.

### Setup Steps (after config is complete)

1. **Read all in-scope files** for full context before any modification
2. **Define the goal** — extracted from user input or inline config
3. **Define scope constraints** — validated file globs
4. **Define guard (optional)** — regression prevention command
5. **Create a results log** — Track every iteration (see `references/results-logging.md`)
6. **Establish baseline** — Run verification on current state AND guard (if set). Record as iteration #0
7. **Confirm and go** — Show user the setup, get confirmation, then BEGIN THE LOOP

## The Loop

Read `references/autonomous-loop-protocol.md` for full protocol details.

```
LOOP (FOREVER or N times):
  1. Review: Read current state + git history + results log
  2. Ideate: Pick next change based on goal, past results, what hasn't been tried
  3. Modify: Make ONE focused change to in-scope files
  4. Commit: Git commit the change (before verification)
  5. Verify: Run the mechanical metric (tests, build, benchmark, etc.)
  6. Guard: If guard is set, run the guard command
  7. Decide:
     - IMPROVED + guard passed (or no guard) → Keep commit, log "keep", advance
     - IMPROVED + guard FAILED → Revert, then try to rework the optimization
       (max 2 attempts) so it improves the metric WITHOUT breaking the guard.
       Never modify guard/test files — adapt the implementation instead.
       If still failing → log "discard (guard failed)" and move on
     - SAME/WORSE → Git revert, log "discard"
     - CRASHED → Try to fix (max 3 attempts), else log "crash" and move on
  8. Log: Record result in results log
  9. Repeat: Go to step 1.
     - If unbounded: NEVER STOP. NEVER ASK "should I continue?"
     - If bounded (N): Stop after N iterations, print final summary
```

## Critical Rules

1. **Loop until done** — Unbounded: loop until interrupted. Bounded: loop N times then summarize.
2. **Read before write** — Always understand full context before modifying
3. **One change per iteration** — Atomic changes. If it breaks, you know exactly why
4. **Mechanical verification only** — No subjective "looks good". Use metrics
5. **Automatic rollback** — Failed changes revert instantly. No debates
6. **Simplicity wins** — Equal results + less code = KEEP. Tiny improvement + ugly complexity = DISCARD
7. **Git is memory** — Every experiment committed with `experiment:` prefix. Use `git revert` (not `git reset --hard`) for rollbacks so failed experiments remain visible in history. Agent MUST read `git log` and `git diff` of kept commits to learn patterns before each iteration
8. **When stuck, think harder** — Re-read files, re-read goal, combine near-misses, try radical changes. Don't ask for help unless truly blocked by missing access/permissions

## Principles Reference

See `references/core-principles.md` for the 7 generalizable principles from autoresearch.

## Adapting to Different Domains

| Domain | Metric | Scope | Verify Command | Guard |
|--------|--------|-------|----------------|-------|
| Backend code | Tests pass + coverage % | `src/**/*.ts` | `npm test` | — |
| Frontend UI | Lighthouse score | `src/components/**` | `npx lighthouse` | `npm test` |
| ML training | val_bpb / loss | `train.py` | `uv run train.py` | — |
| Blog/content | Word count + readability | `content/*.md` | Custom script | — |
| Performance | Benchmark time (ms) | Target files | `npm run bench` | `npm test` |
| Refactoring | Tests pass + LOC reduced | Target module | `npm test && wc -l` | `npm run typecheck` |
| Security | OWASP + STRIDE coverage + findings | API/auth/middleware | `/autoresearch:security` | — |
| Shipping | Checklist pass rate (%) | Any artifact | `/autoresearch:ship` | Domain-specific |
| Debugging | Bugs found + coverage | Target files | `/autoresearch:debug` | — |
| Fixing | Error count (lower) | Target files | `/autoresearch:fix` | `npm test` |
| Scenario analysis | Scenario coverage score (higher) | Feature/domain files | `/autoresearch:scenario` | — |
| Scenarios | Use cases + edge cases + dimension coverage | Target feature/files | `/autoresearch:scenario` | — |
| Prediction | Findings + hypotheses (higher) | Target files | `/autoresearch:predict` | — |
| Documentation | Validation pass rate (higher) | `docs/*.md` | `/autoresearch:learn` | `npm test` |

Adapt the loop to your domain. The PRINCIPLES are universal; the METRICS are domain-specific.
