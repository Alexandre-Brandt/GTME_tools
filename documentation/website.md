# Website

A single page that shows the tool list with search, filters and charts. It's online at https://gtme-tools.alexandre-3d6.workers.dev, behind a login ([deployment.md](deployment.md)). To preview and test it locally, see [testing-the-site.md](testing-the-site.md).

## Files

| File | What it is |
|---|---|
| `scripts/website/build_site.py` | Turns `output/combined_tools_enriched.csv` into `site/data.json`. Stops with a message if a column is missing, a flag isn't `Yes` / `No` / `Unknown`, or a tool has no main category. |
| `site/data.json` | The data the page loads: `{built_at, count, tools: [...]}`. Generated, gitignored, never edited by hand. |
| `site/index.html` | The page layout. A small inline script in `<head>` sets the theme and text size before the page is drawn, so nothing flashes. |
| `site/app.js` | Loads `data.json` and runs everything: filters, URL hash, tabs, table, charts, theme and text size. |
| `site/style.css` | All styling, including the light and dark colours (CSS variables at the top). |
| `site/assets/` | Icons. `computer_1.png` (yellow) is the header icon and the browser tab icon. `computer_2.png` (beige) isn't used yet. |
| `wrangler.jsonc` | Tells Cloudflare to serve `site/`. See [deployment.md](deployment.md). |
| `scripts/website/site_test.mjs` | Browser test. See [testing-the-site.md](testing-the-site.md). |

There is no bundler and no npm install. Two libraries are loaded from CDNs at **pinned versions**, so a new release can't change the site without us choosing to:

- **Tabulator 6.3.1** for the table
- **Chart.js 4.4.7** for the charts

To upgrade one, change the version number in the URLs in `index.html`, then run the browser test.

## What is published

Only the columns listed in `COLUMNS` in `build_site.py` reach the page. That list is the allow-list: anything not in it is never published.

- **Never add `Mentioned by`** (names of people in the WhatsApp groups) and never publish the transcripts, even though the site is behind a login.
- The internal pipeline columns (`URL source`, `Web check`, `Fetch check`, `Fetch check date`) aren't published either.

The published columns and their JSON names are in [data-dictionary.md](data-dictionary.md). The browser test fails if `data.json` contains any other key.

## Layout

- **Header**: icon and title on the left; text size (S / M / L) and the theme button on the right. There's room for a tagline under the title (`<p class="muted">…</p>` after the `<h1>` in `index.html`).
- **Toolbar**, shared by both tabs:
  - filters: search, main category, tags, freemium, trial, "Needs manual review", Reset
  - chips showing the active filters (click × to remove one)
  - the two tabs and the tool count ("18 of 297 tools")

  The toolbar stays at the top while scrolling, except on screens 860px wide or less, where it would take too much room.
- **Tools tab** (first, opens by default): the table.
- **Analytics tab**: the charts.
- **Footer**, bottom right: tool count and when `data.json` was built.

## Features

### Filters

- **Search** looks in the tool name, main category, tags and chat description. Every word must match, and it matches parts of words ("clay" finds Clay and Claygent). Spaces count, so "aurasell" finds Aurasell but "aura sell" doesn't.
- **Main category**: one category.
- **Tags**: pick several in the tag panel (it has its own search box). A tool matches if it has **any** of the picked tags. The numbers next to each tag follow the other filters.
- **Freemium** and **Trial**: `Yes`, `No` or `Unknown`.
- **Needs manual review**: only the tools with a ⚑ flag.
- **Reset** clears all filters but keeps the open tab.

The filters apply to both tabs.

### Shareable links (URL hash)

The filters and the open tab are written to the address bar, so a filtered view can be bookmarked or sent to someone who has access. For example:

```
#main=CRM&freemium=Yes
#view=analytics&tags=AI agents|Contact data
```

Keys: `view` (left out for Tools, the default), `q`, `main`, `tags` (separated by `|`), `freemium`, `trial`, `review=1`. Values the page doesn't know are ignored, so an old link never breaks the page.

### Table (Tools tab)

- Columns: Tool (links to the company website), Main category, Tags, Freemium, Trial, Completeness, Pricing link. Sorted by name; click a column header to sort by it.
- **Completeness**: five circles showing how many datapoints we have for the tool (full, half or empty; see [data-dictionary.md](data-dictionary.md#completeness-score-website-only)). Hover for the score and what's missing. Clicking the header sorts the most complete first.
- **⚑** next to a name means the tool needs a manual review. Hover over it to see why. The reasons are explained in [data-dictionary.md](data-dictionary.md).
- **Click a row** to open its details: what was said in the chat, the website, product and pricing pages, all tags, the completeness score with what's missing, and the review note. Click again to close.
- On narrow screens, less important columns are hidden (Pricing first, then Tags and Completeness).

### Charts (Analytics tab)

- Three bar charts: tools per main category, per freemium value and per trial value.
- Each chart counts with every **other** filter applied. For example, with "Freemium: Yes" picked, the freemium chart still shows how many tools are Yes, No and Unknown, so you can see the alternatives.
- **Click a bar** to filter by it; click it again to clear. The picked bar stays dark and the others fade.
- The order of the bars is fixed (by total count), so bars don't jump around when filtering.

### Theme (light / dark)

- Follows the computer's setting until the button is clicked. After that, the choice is saved in the browser (`localStorage.theme`) and wins.
- The dark colours are in `:root[data-theme=dark]` in `style.css`. The charts are drawn on a canvas, so `app.js` redraws them with the new colours when the theme changes.

### Text size (S / M / L)

- Sets the base text size to 90%, 100% or 118%. M is the default. The choice is saved in `localStorage.size`.
- **Use `rem` for font sizes in `style.css`, not `px`**, or they won't follow the text size.
- The charts read the size through `textScale()` in `app.js`.

## Rules when changing the page

- **Hidden tabs can't be measured.** The table and the charts are drawn in a hidden panel when the other tab is open, so `render()` in `app.js` resizes them when their tab opens. Keep this if you add a tab or a chart.
- **Add a tab** by adding its name to `VIEWS` in `app.js` and a matching `tab-<name>` button and `panel-<name>` section in `index.html`.
- **Add a published column** in `COLUMNS` in `build_site.py`, then use it in `app.js`. Never `Mentioned by`. If it's a datapoint worth counting, add it to `DATAPOINTS` too.
- **Add a colour** as a CSS variable in both the light (`:root`) and dark (`:root[data-theme=dark]`) blocks.
- Run `node scripts/website/site_test.mjs` after a change, and look at the screenshots after a visual change.
