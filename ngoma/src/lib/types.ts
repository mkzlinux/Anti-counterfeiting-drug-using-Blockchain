/** Musical time is counted in ticks, 24 to a crotchet. */
export const CROTCHET = 24

/** Part index: 0 soprano, 1 alto, 2 tenor, 3 bass. */
export type Part = 0 | 1 | 2 | 3
export const PARTS: readonly Part[] = [0, 1, 2, 3]

/** [part, start tick, length, MIDI pitch] */
export type Note = [Part, number, number, number]
/** [tick, text, 1 when it joins the next syllable] */
export type Syllable = [number, string, 0 | 1]

export interface SungLine {
  s: 'v' | 'c'
  /** which time through a repeated section this line belongs to */
  p: 0 | 1
  w: Syllable[]
}

export interface Verse {
  n: number
  lines: string[]
}

/** One line of engraved music. Coordinates are tenths of a point. */
export interface ScoreSystem {
  h: number
  a?: string
  b?: string
  c?: string
  f?: string
  /** [glyph, x, y, size?] */
  g: number[][]
  /** [x, y, size, bold, text, part + 1 when it is a sol-fa row] */
  t: [number, number, number, number, string, number?][]
}

export interface Hymn {
  n: number
  old: string | null
  title: string
  tune: string
  cat: string
  key: string
  doh: number
  ts: [number, number]
  len: number
  notes: Note[]
  bars: number[]
  /** performance order: [from tick, to tick, pass] */
  order: [number, number, 0 | 1][]
  /** playhead stops: [tick, system index, x] */
  cur: [number, number, number][]
  score: ScoreSystem[]
  lyr: SungLine[]
  echo: string[]
  verses: Verse[]
  chorus: number | null
}

export interface HymnMeta {
  n: number
  t: string
  u: string
  o: string | null
  c: string
  k: string
  f: string
  v: number
  ch: 0 | 1
}

export interface LiturgyBlock {
  k: 'p' | 'h' | 'fn'
  s: [string, string][]
  in?: 1
  g?: 1
}
export interface LiturgyItem {
  t: string
  p?: number
  c: LiturgyBlock[]
}
export interface Liturgy {
  lit: { g: string; items: LiturgyItem[] }[]
  ps: LiturgyItem[]
}
