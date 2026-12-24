import { describe, expect, test } from 'vitest'
import { beatOf, flatten, locate, pitchName, startingNotes, systemRange, toLinear } from '../src/lib/timeline'
import type { Hymn } from '../src/lib/types'

export const hymn = (over: Partial<Hymn> = {}): Hymn => ({
  n: 1, old: null, title: 'T', tune: '', cat: 'C', key: 'C', doh: 0, ts: [4, 4], len: 192,
  notes: [[0, 0, 24, 60], [3, 0, 96, 48], [0, 24, 24, 62], [0, 96, 96, 64]],
  bars: [0, 96], order: [[0, 96, 0], [0, 96, 1], [96, 192, 0]],
  cur: [[0, 0, 100], [24, 0, 200], [96, 1, 100]], score: [], lyr: [], echo: [], verses: [], chorus: null, ...over,
})

describe('flatten', () => {
  test('plays a repeated section twice and then moves on', () => {
    const f = flatten(hymn(), { verses: 1 })
    expect(f.length).toBe(288)
    expect(f.notes.filter(n => n.p === 60).map(n => n.t)).toEqual([0, 96])
    expect(f.notes.find(n => n.p === 64)!.t).toBe(192)
  })

  test('leaves one beat of breath between verses', () => {
    const f = flatten(hymn(), { verses: 2 })
    expect(f.pieces[3]).toMatchObject({ verse: 1, at: 288 + 24 })
    expect(f.length).toBe(288 * 2 + 24)
  })

  test('a loop plays only the chosen range, clipping notes that ring past it', () => {
    const f = flatten(hymn(), { verses: 3, loop: [0, 48] })
    expect(f.length).toBe(48)
    expect(f.notes.find(n => n.v === 3)!.d).toBe(48)
  })

  test('returns notes in time order', () => {
    const t = flatten(hymn(), { verses: 2 }).notes.map(n => n.t)
    expect(t).toEqual([...t].sort((a, b) => a - b))
  })
})

describe('locate', () => {
  test('maps performance time back to verse, pass and printed position', () => {
    const f = flatten(hymn(), { verses: 2 })
    expect(locate(f, 100)).toMatchObject({ verse: 0, pass: 1, lin: 4 })
    expect(locate(f, 312 + 200)).toMatchObject({ verse: 1, pass: 0, lin: 104 })
  })

  test('holds the last printed position during the breath between verses', () => {
    expect(locate(flatten(hymn(), { verses: 2 }), 300)).toMatchObject({ verse: 0, lin: 191 })
  })

  test('clamps positions outside the piece', () => {
    const f = flatten(hymn(), { verses: 1 })
    expect(locate(f, -5).lin).toBe(0)
    expect(locate(f, 9999).lin).toBe(191)
  })
})

test('toLinear finds the performance time of a tapped note in the current verse', () => {
  const f = flatten(hymn(), { verses: 2 })
  expect(toLinear(f, 100, 1)).toBe(312 + 196)
  expect(toLinear(f, 10, 0)).toBe(10)
})

test('beatOf counts compound time in dotted crotchets and cut time in minims', () => {
  expect(beatOf([6, 8]).ticks).toBe(36)
  expect(beatOf([3, 4]).ticks).toBe(24)
  expect(beatOf([3, 2]).ticks).toBe(48)
  expect(beatOf([3, 8]).ticks).toBe(12)
})

test('systemRange covers the ticks of one printed line', () => {
  expect(systemRange(hymn(), 0)).toEqual([0, 96])
  expect(systemRange(hymn(), 1)).toEqual([96, 192])
})

test('startingNotes gives each part its first pitch', () => {
  expect(startingNotes(hymn())).toEqual([60, null, null, 48])
})

test('pitchName spells flats the way the book does', () => {
  expect(pitchName(63)).toBe('Eb')
  expect(pitchName(60)).toBe('C')
})
