# Data dictionary

What each column and value means. The counts are from 2026-12-02 (300 tools). How the values were found is in [data-pipeline.md](data-pipeline.md), and the decisions about individual tools in [data-decisions.md](data-decisions.md).

## Files

| File | What it is |
|---|---|
| `output/combined_tools_enriched.csv` | **The working file.** One row per tool with every column below. |
| `data/combined_tools.csv` | The clean baseline: same rows and UUIDs, with the chat data but no web results. |
| `data/tool_categories.csv` | Where `Main category` and `Tags` are edited (UUID, Tool Name, Main category, Tags). |
| `data/clayclub_tools.csv`, `data/revopschat_tools.csv` | The original per-group lists from the chat analysis. Never changed. |
| `data/websites-markdown/` | Saved web pages: `<UUID>.md` (homepage), `<UUID>_product.md`, `<UUID>_pricing.md`. |
| `data/tool_name_dump.md` | The owner's own list of tool names, outside the chats. Aurasell, Waalaxy, Fellow and Otter.ai were added from it. |
| `site/data.json` | What the website publishes (generated, see [website.md](website.md)). |

**`UUID` is the join key** across all of these: the CSVs, the saved pages and `data.json`.

## Columns in the working CSV

"Published" means the column is in `site/data.json` (under the JSON name shown) and on the website.

| Column | Published as | Meaning |
|---|---|---|
| `UUID` | `id` | Fixed ID of the tool. Never changes, never reused. |
| `Tool Name` | `name` | Name as used in the chats (or by the vendor for tools added by hand). |
| `Category` | `chat_category` | Free text: what people in the chat said the tool is for. Kept as written. Blank for tools added by hand. Shown as "Said in the chat" on the site. |
| `Main category` | `main` | One value from the fixed list (see [Categories](#categories-and-tags)). |
| `Tags` | `tags` | Several values from the fixed tag list, joined by `; `. The first tag is always the main category. In `data.json` it's a list. |
| `URL (chat)` | no | The link exactly as people posted it, untouched. Often blank. |
| `Company URL` | `company_url` | The vendor's root domain, written as `https://domain` (no `www.`). Sub-products use the parent's domain (Claude Code → anthropic.com). |
| `Product URL` | `product_url` | A dedicated product page. **Blank means there's no separate product page** (the homepage is the product), not that it wasn't searched. |
| `Pricing URL` | `pricing_url` | The vendor's own pricing page, if one was found and saved. |
| `URL source` | no | Where the URLs came from: `Chat`, `Claude WebSearch`, `Tavily`, joined by `; ` when several agree. |
| `Web check` | no | How sure the URL search is. See below. |
| `Fetch check` | no | Whether the homepage was saved. See below. |
| `Fetch check date` | no | Date of the fetch (YYYY-MM-DD). |
| `Has freemium` | `freemium` | Whether there's a free plan. See [Flag values](#flag-values-yes--no--unknown). |
| `Has trial` | `trial` | Whether there's a free trial. Same values. |
| `Mentioned by` | **never** | Names of the people who mentioned the tool in the WhatsApp groups. **Private: must never be published**, not even behind the login. |
| `For manual review` | `review` | Why the row needs a human look. Blank means nothing flagged. Several reasons are joined by `; `. Shown as ⚑ on the site. |

Only `COLUMNS` in `scripts/website/build_site.py` decides what is published.

### Completeness score (website only)

`build_site.py` also adds two fields to `data.json`, computed from the row (they're not CSV columns):

| JSON field | Meaning |
|---|---|
| `score` | How many of the datapoints the tool has, scaled to 5 and rounded to the nearest half (0, 0.5 … 5). Shown as five circles. |
| `missing` | The labels of the datapoints it doesn't have. |

The datapoints are listed in `DATAPOINTS` in `build_site.py`:

| Datapoint | Counts as present when | Tools that have it (2026-12-02) |
|---|---|---|
| Website | `Company URL` is filled | 298 |
| Pricing page | `Pricing URL` is filled | 205 |
| Freemium known | `Has freemium` is `Yes` or `No` | 86 |
| Trial known | `Has trial` is `Yes` or `No` | 86 |
| Chat description | `Category` is filled | 280 |

`Product URL` doesn't count, because a blank one usually means the homepage is the product. With 5 datapoints every score is a whole number (29 tools at 5/5, 104 at 4, 69 at 3, 90 at 2, 7 at 1, 1 at 0). Half circles appear once the number of datapoints isn't 5, for example when G2 ratings or LinkedIn URLs are added.

### Generated columns: don't edit by hand

These are rewritten every time their script runs, so a manual edit in the working CSV is lost:

| Columns | Written by | Where to make a lasting change |
|---|---|---|
| `Has freemium`, `Has trial`, `For manual review` | `python3 -I scripts/data_pipeline/pricing_flags.py apply` | `OVERRIDE` or `UNRESOLVED` in `scripts/data_pipeline/pricing_flags.py` |
| `Main category`, `Tags` | `python3 -I scripts/data_pipeline/categories.py apply` | `data/tool_categories.csv` |
| `Fetch check`, `Fetch check date`, `Pricing URL` | `python3 -I scripts/data_pipeline/fetch_pages.py merge` | The fetch state in `scripts/data_pipeline/fetch_state/` |

## Values

### Flag values: Yes / No / Unknown

Used by `Has freemium` and `Has trial`. They come only from the saved pricing page.

| Value | Meaning | Freemium | Trial |
|---|---|---|---|
| `Yes` | The pricing page clearly offers it. | 86 | 81 |
| `No` | The pricing page **explicitly says** there is none. Never used just because nothing was found. | 0 | 5 |
| `Unknown` | The page doesn't say, or there's no saved pricing page (95 tools). | 214 | 214 |

Filter on `Unknown` to find tools to check by hand. "Free for 14 days" counts as a trial, not a free plan.

### `For manual review`

Shown as ⚑ next to the tool name on the website. 21 tools are flagged. The reasons start with what needs checking:

| Starts with | Meaning | Tools |
|---|---|---|
| `URL:` | The company website couldn't be confirmed (Calltime, Cost, Growblocks, Sectorlens). | 4 |
| `Freemium/trial:` … `only says "Start for free"` (or similar) | The page has a vague "free" button but no clear free plan or trial. | 11 |
| … `only asks "free trial?" (check the FAQ answer)` | An FAQ question mentions it, but the answer wasn't clear. | 5 |
| `Freemium: "free forever" … is a quoted example` | A manual correction (`OVERRIDE`): the words are on the page but aren't the vendor's plan. | 1 |

### `Web check`

| Value | Meaning | Tools |
|---|---|---|
| `found` | A link on the vendor's own domain appeared in the search results and matches the tool. | 282 |
| `found (retry)` | Same, but only after a second, reworded search. Slightly weaker evidence. | 14 |
| `needs review` | A candidate that couldn't be confirmed. | 3 |
| `not found` | Nothing plausible after a retry (Growblocks). | 1 |

### `Fetch check`

| Value | Meaning | Tools |
|---|---|---|
| `fetched` | The homepage was saved in `data/websites-markdown/`. | 292 |
| `fetch failed` | The site blocked the fetch, returned an empty page or a 404. | 6 |
| blank | No Company URL to fetch. | 2 |
| `verified` | Reserved for pages a human has read. Not used yet. | 0 |

### Categories and tags

- The allowed values are the two lists at the top of `scripts/data_pipeline/categories.py`: `MAIN_CATEGORIES` (26) and `TAGS` (about 150). A new tag must be added there before it's used.
- Very broad categories such as "Revenue operations" or "Marketing" are **not allowed**. They were split into narrower ones (Lead routing & scheduling, Forecasting & pipeline, Email marketing & automation, Advertising and so on).
- A feature of a bigger product takes the parent's main category plus the `AI agents` tag (HubSpot Breeze → CRM, Claygent → Lead generation).
- `python3 -I scripts/data_pipeline/categories.py check` validates `data/tool_categories.csv`.

## Saved web pages

Each file in `data/websites-markdown/` starts with a header:

```
---
uuid: 9aa7334f-a894-479a-a8ab-c53b089e94e4
tool: Aurasell
source_url: https://www.aurasell.ai/pricing
title: Aurasell | Pricing
fetched: 2026-11-30
fetched_with: tavily_extract (basic)
---
```

Pages over 200,000 characters are cut, and the header then says `truncated: true`. There are 551 pages: 292 homepages, 54 product pages and 205 pricing pages.

## CSV format

UTF-8 without BOM, `\n` line endings, columns in the order above. Scripts write with `csv.DictWriter(..., lineterminator='\n')`.
