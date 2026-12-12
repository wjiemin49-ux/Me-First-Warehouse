const test = require('node:test')
const assert = require('node:assert/strict')
const { spawnSync } = require('node:child_process')
const summarize = require('./summary.cjs')
const path = require('node:path')
const fs = require('node:fs')
const run = (...args) => spawnSync(process.execPath, [path.join(__dirname, 'summary.cjs'), ...args], { encoding: 'utf8' })

test('counts a file by logical length', () => {
  assert.equal(summarize(__filename).bytes, String(fs.statSync(__filename).size))
})
test('nested directory totals', () => {
  const result = summarize(path.join(__dirname, 'fixture'))
  assert.deepEqual(result, { bytes: '3', files: 1, directories: 2, skipped: 0, errors: 0 })
})
test('missing input produces partial status without leaking names', () => {
  const result = run(__filename, path.join(__dirname, 'missing-private-name'))
  assert.equal(result.status, 1)
  assert.deepEqual(result.stdout.trim().split('\n').map(s => JSON.parse(s).errors), [0, 1])
  assert.ok(!result.stdout.includes('missing-private-name'))
  assert.ok(!result.stdout.includes(__filename))
  assert.equal(result.stderr, '')
})
test('no implicit root', () => assert.equal(run().status, 2))
