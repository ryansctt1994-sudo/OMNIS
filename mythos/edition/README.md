# OMNIS Mythos, standalone edition

- `OMNIS_Mythos/`: the standalone site. Open `index.html` through any static file server (the library is fetched from `library.json`).
- `OMNIS_Mythos.zip`: the same folder, zipped.
- `OMNIS_Mythos.md`: the front page and the Consolidated Edition as one Markdown file.
- `CONSOLIDATED_EDITION.md`: the edition, seventh printing (10 Dec 2026, night). It adds *The Nine Movements*
  (`../canon/THE_NINE_MOVEMENTS.md`), which the library shelves under "Start here".
- `CONSOLIDATED_EDITION_sixth_printing.md` to `CONSOLIDATED_EDITION_first_printing.md`: the six earlier printings of
  the same day, unchanged.

Built from the steward's uploaded site of 10 Dec. Changes: `kb.js` from `observatory/` (rebuild it with
`tools/build_observatory.py`, then copy it here); `museum.html` shows each contradiction's dated updates;
`library.json` adds seven documents and refreshes the edition, Consolidation 004 and the README.
