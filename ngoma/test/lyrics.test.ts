import { describe, expect, test } from 'vitest'
import { activeLine, blocksOf } from '../src/lib/lyrics'
import type { SungLine } from '../src/lib/types'
import { hymn } from './timeline.test'

const line = (s: 'v' | 'c', p: 0 | 1, ...w: [number, string, 0 | 1][]): SungLine => ({ s, p, w })
const h = hymn({
  chorus: 96,
  lyr: [line('v', 0, [0, 'Te', 1], [24, 'nzi', 0]), line('v', 1, [0, 'Ba', 1], [24, 'ba', 0]), line('c', 0, [96, 'Mwa', 1], [120, 'ri', 0])],
  verses: [{ n: 2, lines: ['one', 'two'] }],
})

describe('blocksOf', () => {
  test('puts the chorus straight after verse 1, then the other verses', () => {
    expect(blocksOf(h).map(b => b.kind + b.verse)).toEqual(['verse1', 'chorus1', 'verse2'])
  })
  test('joins syllables into words', () => {
    expect(blocksOf(h)[0].lines[0].text).toBe('Tenzi')
  })
})

describe('activeLine', () => {
  test('follows the sung syllable in verse 1', () => {
    expect(activeLine(h, { verse: 0, pass: 0, lin: 30 })).toEqual({ block: 0, line: 0, syl: 1 })
  })
  test('moves to the second-time words on the repeat', () => {
    expect(activeLine(h, { verse: 0, pass: 1, lin: 5 })).toEqual({ block: 0, line: 1, syl: 0 })
  })
  test('later verses follow line by line', () => {
    expect(activeLine(h, { verse: 1, pass: 1, lin: 5 })).toMatchObject({ block: 2, line: 1 })
  })
  test('every verse returns to the one chorus', () => {
    expect(activeLine(h, { verse: 1, pass: 0, lin: 100 })).toMatchObject({ block: 1, line: 0 })
  })
  test('a repeat with no second-time words highlights the first-time words again', () => {
    const one = hymn({ lyr: [line('v', 0, [0, 'A', 0])] })
    expect(activeLine(one, { verse: 0, pass: 1, lin: 5 })).toMatchObject({ block: 0, line: 0 })
  })
  test('is null when there are no words', () => {
    expect(activeLine(hymn(), { verse: 0, pass: 0, lin: 0 })).toBeNull()
  })
})
