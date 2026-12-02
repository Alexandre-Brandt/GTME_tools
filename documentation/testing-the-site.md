# Testing the site

There are two ways to check the website before pushing: look at it yourself in a local preview, and run the automatic browser test.

## Local preview

```sh
python3 -I scripts/website/build_site.py              # writes site/data.json from the working CSV
python3 -m http.server -d site 1500           # then open http://localhost:1500
```

- Rebuild `data.json` whenever the CSV changes. Changes to `index.html`, `app.js` or `style.css` only need a browser refresh.
- If a change doesn't show up, the browser is probably using a cached `app.js` or `style.css`. Do a hard refresh (Cmd+Shift+R).
- Stop the server with Ctrl+C.

## Automatic browser test

```sh
python3 -I scripts/website/build_site.py
node scripts/website/site_test.mjs
```

Needs **Node 22 or newer** and **Google Chrome**. There are no npm packages to install. The script:

- serves `site/` itself on a free port, so the preview server doesn't need to be running, and the browser cache can't hide a change
- opens the page in headless Chrome (an invisible browser window)
- prints `PASS` or `FAIL` for each check, then a summary, and exits with code 1 if anything failed
- saves screenshots to a temporary folder and prints its path at the end. Open them to see the page as the test saw it.

The expected numbers (how many CRM tools, how many with freemium Unknown and so on) are worked out from `site/data.json`, so the test doesn't need updating when tools are added.

If Chrome is not in `/Applications`, give its path: `CHROME="/path/to/Google Chrome" node scripts/website/site_test.mjs`.

### What it checks

| Area | Checks |
|---|---|
| Data | `data.json` holds only the published columns (no `Mentioned by`), its count is right, and every tool has a completeness score from 0 to 5. |
| First load | Opens on the Tools tab, shows every tool, the footer has the count and build date, the header and tab icons load, the ⚑ flag is on every tool that needs manual review. |
| Filters | Search, main category, tags, freemium, "Needs manual review", Reset. Filters are written to the URL hash and restored from it. Invalid hash values are ignored. A search with no match shows "0 of N" and the empty message. |
| Completeness | Every row shows five circles, the filled circles match the scores, and sorting by the column puts the complete tools first. |
| Row details | Clicking a row opens and closes its details. |
| Tabs | The Analytics tab opens, is kept in the hash and survives a reload. Filters apply to both tabs. Reset keeps the open tab. Clicking a chart bar sets that filter. Arrow keys move between tabs. |
| Theme | Follows the system setting, the button switches and saves the choice, the saved choice wins after a reload, a broken saved value falls back to the system. |
| Text size | Starts at M, L is bigger and S smaller, the choice is saved, a broken saved value falls back to M. |
| Narrow screens | No sideways scrolling at 390px (phone) and 1000px, for S, M and L, on both tabs. |
| Console | No JavaScript errors. |

### When a check fails

- The failing line shows what was found in brackets, e.g. `FAIL  main category CRM -> 18  (17 of 297 tools)`.
- Look at the screenshots, and open the local preview to try it by hand.
- If you changed the page on purpose (for example renamed a button), update the check in `scripts/website/site_test.mjs`. Each check is one `check('what it tests', condition)` line, grouped by area as in the table above.

### Not covered

- How the page looks. The test checks behaviour and layout overflow, not colours or spacing, so look at the screenshots after a visual change.
- The live site and the Cloudflare login. Check those by hand after a deploy (see [deployment.md](deployment.md)).
- Other browsers (Safari, Firefox). The test only uses Chrome.
