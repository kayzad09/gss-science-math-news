# GSS Science & Math News — Archive (GitHub Pages starter)

Free, transferable archive site for Kayzad's school newsletter.
Search by title, author, keyword, issue number, year and month.

## Files
- `index.html` — the site
- `styles.css` — design
- `script.js` — search and filters
- `data.json` — ALL content lives here. Add a new issue by copying the December 2026 block.
- `issues/december-2026-issue-1-4.pdf` — December 2026, Issue 1.4 (sample)

## Publish on GitHub Pages (free, 5 minutes)
1. Create a free GitHub account at github.com (Kayzad, 17, can use his Gmail).
2. Create a new public repository, e.g. `gss-science-math-news`. Do NOT add a README from GitHub, we already have one.
3. Upload all files in this folder (drag and drop on github.com, or with Git).
4. Go to Settings > Pages > Build and deployment > Source: Deploy from a branch, Branch: main, Folder: / (root). Save.
5. Wait about 1 minute. Your address will be:
   `https://YOUR-USERNAME.github.io/gss-science-math-news/`

## Limits of the free plan
- Address is free: `username.github.io/repo-name`. A custom domain like `gssnews.ca` costs about $10-15/year, optional.
- Site size up to 1 GB, bandwidth 100 GB/month — plenty for PDFs of a monthly school newsletter.
- One file max 100 MB. Keep each PDF under that.
- No backend / database needed: search runs in the browser from `data.json`.

## Handing it over
- Settings > Collaborators: add a teacher or another student, they can edit.
- Settings > General > Transfer ownership: move the whole repo to the school or another student. The Pages address changes to the new owner's username, the content stays.
- Anyone can also Fork it and keep their own copy.

## Adding a new issue
1. Put the PDF in `issues/`.
2. In `data.json`, copy the December block, change id, title, year, month, date (YYYY-MM), pdf filename, and articles.
3. Commit. Pages updates automatically.


## New in this version
- Hero banner is half as tall (210px), order is now: banner > search > latest 4 issues > article results.
- Ms. Yuk caption is now only "Math teacher, Greenwood Secondary School", no grade claim.
- Header badge uses the real Greenwood Wolves logo (assets/greenwood-wolves-logo.webp).
- Articles open by themselves: click any article in the search results to read its full text on the page. The full-issue PDF is still linked below the article.
- Adding an issue: run `python3 add_issue.py <pdf> --issue 1.5 --title "January 2027"`. It makes the cover from page 1, extracts the text so it becomes searchable, and detects author names. Check the draft in data.json, fix titles/authors/keywords, then push. The search box, author/issue/month filters and latest-4 grid are all built automatically from data.json.
