const fs = require('node:fs')
const path = require('node:path')

function summarize(root) {
  const totals = { bytes: 0n, files: 0, directories: 0, skipped: 0, errors: 0 }
  const pending = [root]
  while (pending.length) {
    const item = pending.pop()
    try {
      const stat = fs.lstatSync(item, { bigint: true })
      if (stat.isDirectory()) {
        const names = fs.readdirSync(item)
        totals.directories++
        for (const name of names) pending.push(path.join(item, name))
      } else if (stat.isFile()) {
        totals.bytes += stat.size
        totals.files++
      } else {
        totals.skipped++
      }
    } catch {
      totals.errors++
    }
  }
  return { ...totals, bytes: totals.bytes.toString() }
}

if (require.main === module) {
  const roots = process.argv.slice(2)
  if (!roots.length) {
    console.error('Usage: node summary.cjs <folder-or-file> [...]')
    process.exitCode = 2
  }
  roots.forEach((root, i) => {
    const totals = summarize(root)
    console.log(JSON.stringify({ input: i + 1, ...totals }))
    if (totals.errors) process.exitCode = 1
  })
}
module.exports = summarize
