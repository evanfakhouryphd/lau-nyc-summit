# LAU SUMMIT New York: Team Hub

One page for the SUMMIT teams, hosted on Vercel from the `public/` folder: the program board, the guest list, the Global Bridge pipeline and the reference documents.

- `public/index.html` is the page. `public/lists.enc.json` and `public/docs.enc.json` hold the data, encrypted with the team passcode (AES-256-GCM). The passcode is not stored in this repository.
- `public/meta.json` records what the data was built from, so a refresh can tell whether anything changed.
- `tools/` holds the build scripts: `xlsx2lists.py` (Excel master to list data), `convert.py` (Claude doc to HTML), `encrypt.mjs` and `build.sh`.

The master files are the Excel workbook in OneDrive and the two program documents. A daily scheduled task rebuilds the data from them and pushes to `main`, and Vercel redeploys on each push. Do not edit the data files by hand.
