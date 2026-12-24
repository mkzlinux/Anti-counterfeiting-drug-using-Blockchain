import { expect, test } from 'vitest'
import { fold, search } from '../src/lib/search'
import type { HymnMeta } from '../src/lib/types'

const m = (n: number, t: string, u = ''): HymnMeta => ({ n, t, u, o: null, c: '', k: 'C', f: '', v: 1, ch: 0 })
const idx = [m(1, "M'tsvene, M'tsvene", 'Nicaea'), m(12, 'Baba Zvino Tinokudza', 'Austria'), m(112, 'Inzwa Mweya Wangu')]
const text = ['mwari samasimba', 'baba zvino', 'mweya wangu mwari']

test('a number finds that hymn first, then numbers starting with it', () => {
  expect(search(idx, text, '1').map(r => r.n)).toEqual([1, 12, 112])
  expect(search(idx, text, '12').map(r => r.n)).toEqual([12])
})
test('ignores apostrophes, case and punctuation', () => {
  expect(fold("M'tsvene, TENZI!")).toBe('mtsvene tenzi')
  expect(search(idx, text, 'mtsvene')[0].n).toBe(1)
})
test('finds English tune names', () => {
  expect(search(idx, text, 'nicaea')[0].n).toBe(1)
})
test('title matches rank above words found inside verses', () => {
  expect(search(idx, text, 'mweya').map(r => r.n)).toEqual([112])
  expect(search(idx, text, 'mwari').map(r => r.n)).toEqual([1, 112])
})
test('an empty query returns the whole book', () => {
  expect(search(idx, text, ' ')).toHaveLength(3)
})
