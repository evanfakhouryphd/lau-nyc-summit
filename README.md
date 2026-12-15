# LAU SUMMIT New York: Team Board

LAU SUMMIT New York is a Lebanese American University program, run by LAU Engine in collaboration with the Debbane Enterprise Hub in New York. This is one page for the SUMMIT teams, hosted on Vercel from the `public/` folder: the program board, the guest list and the Global Bridge pipeline.

- `public/index.html` is the page. `public/lists.enc.json` holds the list data, encrypted with the team passcode (AES-256-GCM). The passcode is not stored in this repository.
- `public/meta.json` records what the data was built from, so a refresh can tell whether anything changed.
- `tools/` holds the build scripts: `xlsx2lists.py` (Excel master to list data), `encrypt.mjs` and `build.sh`.

The master file is the Excel workbook in OneDrive. The program board content lives in `public/index.html`. A daily scheduled task rebuilds the data from it and pushes to `main`, and Vercel redeploys on each push. Do not edit the data files by hand.

## Adding people from the site

The Guest list and Global Bridge pipeline tabs have an add form. An entry is sent to two database functions
(`summit_add`, `summit_pending`) in the "Engine" Supabase project, which accept it only with the team passcode
(checked against a one-way hash; the passcode is not stored anywhere in this repository or in the database).
Entries wait in the private `summit.entries` table and show on the site marked "New". The daily refresh writes
them into the master workbook with `tools/append_rows.py` (append only), marks them merged, and rebuilds the lists.

## Outreach decks

`public/decks/<audience>.html` are public, full-screen pitch decks (no passcode), one per audience, listed on the Decks tab.
They are generated: edit the text in `tools/build_decks.py` (layout in `tools/deck_template.html`), run
`python3 tools/build_decks.py`, and commit `public/decks/`. They contain no guest or pipeline data.
