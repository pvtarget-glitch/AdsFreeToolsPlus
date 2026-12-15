import { test } from 'node:test'
import assert from 'node:assert/strict'
import { normalizeDelimiter, firstBlob } from '../src/utils/conversion.js'

test('both tab forms use a single tab for splitting and joining', () => {
  for (const form of ['\\t', '\t']) {
    assert.equal(['id', 'name'].join(normalizeDelimiter(form)), 'id\tname')
    assert.deepEqual('id\tname'.split(normalizeDelimiter(form)), ['id', 'name'])
  }
})
test('other separators are unchanged', () => {
  for (const sep of [',', ';', '|']) assert.equal(normalizeDelimiter(sep), sep)
})
test('single and multi-frame output preserve first frame identity', () => {
  const first = new Blob(['front'])
  assert.equal(firstBlob(first), first)
  assert.equal(firstBlob([first, new Blob(['back'])]), first)
})
test('empty arrays are rejected before object URL creation', () => {
  assert.throws(() => firstBlob([]), TypeError)
})
