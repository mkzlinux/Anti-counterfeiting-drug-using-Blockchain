# Ngoma

A Shona hymn book app (Android first, iOS later) that plays the printed notes.

**Status: work in progress.** The PDF extraction works. The app screens and sound
engine are not written yet, so `npm test` and `npm run build` fail: the tests in
`test/` specify modules still to come.

The hymn book is copyright The United Methodist Church, Zimbabwe. Its text and
scores are not in this repository. Build them from your own copy:

    python3 tools/extract/run.py <hymnbook.pdf> <bravura.woff2>
