# scripts

The scripts are plain Python 3 with no extra packages (the browser test is plain Node). Paths are worked out from each script's location, so run them from anywhere, e.g. `python3 -I scripts/data_pipeline/fetch_pages.py status`.

| Folder | What's in it |
|---|---|
| `data_pipeline/` | Everything that builds the data: the chat analysis, the page fetch (with its run state in `fetch_state/`), freemium/trial flags, categories and adding tools by hand. Writes the CSVs and `data/websites-markdown/`. |
| `website/` | Building and testing the site: `build_site.py` (CSV → `site/data.json`) and `site_test.mjs` (browser test). |
| `markserv/` | Styling for reading the Markdown docs in a browser. Not part of the data or the site. |

# data_pipeline/

## chat_analysis/ (first sessions)

Rebuild the per-group tool lists from the WhatsApp exports in `data/transcripts/`.

| Script | What it does |
|---|---|
| `clay_tools.py` | Reads the ClayClubBerlin export, applies the hand-curated tool list and mention matching, writes `data/clayclub_tools.csv` and prints the 3-KPI stats. |
| `revops_tools.py` | Same for BerlinRevOpsChapter, writes `data/revopschat_tools.csv`. |
| `parse.py <file>`, `parse2.py <file> <group...>` | Small exploration helpers for reading messages and counting authors. |

Both tool-list scripts were re-run on 2026-11-13 and reproduce the CSVs byte for byte. The tool names and categories are curated by hand inside the scripts (they are not auto-detected), so edit the lists there if you change a name.

## fetch_pages.py (page fetch, step 3)

Saves company, product and pricing pages as markdown in `data/websites-markdown/` and records the result in `output/combined_tools_enriched.csv`.

The `tavily_extract` call itself is not in the script (it is an MCP tool). A session or subagent makes the call, and the script handles everything around it:

```
python3 -I scripts/data_pipeline/fetch_pages.py plan                        # company + product pages -> scripts/data_pipeline/fetch_state/plan_company.json
python3 -I scripts/data_pipeline/fetch_pages.py urls company 0              # URLs of batch 0 (<= 20)
#   -> call tavily_extract(urls, format=markdown, extract_depth=basic); a large result is saved by Claude Code to a file
python3 -I scripts/data_pipeline/fetch_pages.py ingest company 0 <result file>   # writes <UUID>.md / _product.md, records status
python3 -I scripts/data_pipeline/fetch_pages.py pricing_plan                # after the company pages: pricing links, else <domain>/pricing
python3 -I scripts/data_pipeline/fetch_pages.py urls pricing 0
python3 -I scripts/data_pipeline/fetch_pages.py ingest pricing 0 <result file>
python3 -I scripts/data_pipeline/fetch_pages.py merge                       # Fetch check, Fetch check date, Pricing URL -> CSV
python3 -I scripts/data_pipeline/fetch_pages.py status
```

- Safe to rerun. `plan` and `pricing_plan` only **add** batches after the existing ones, for pages never planned (`plan` also skips rows whose `Fetch check` is filled). `pricing_plan` never retries a tool that already had a pricing attempt. `ingest` refuses to overwrite a saved batch unless `FETCH_OVERWRITE=1`. `status` lists the batches still to ingest.
- To add a tool by hand, use `add_tool.py` (below), which calls these for you.
- Pages over 200,000 characters are cut, and the header says `truncated: true`.
- Failed pages are recorded with the reason in `scripts/data_pipeline/fetch_state/state_*.json`. `merge` is safe to repeat (it uses the date stored in each record).
- Set `FETCH_DEPTH=advanced` when ingesting advanced-depth results so the file header is right.
- `scripts/data_pipeline/fetch_state/` holds the plans and results of the 2026-11-13 run (642 records). `state_retry_00.json` is the advanced-depth retry; it overrides the earlier failures in `merge`.
- Pricing pages with almost no pricing words were deleted by hand after the run (15 of them) and marked failed in the state files. The script does not do that check yet.

## add_tool.py (adding a tool by hand)

```
python3 -I scripts/data_pipeline/add_tool.py add "<Name>" --company <url> [--product <url>] [--pricing <url>] --source "..." --main "..." --tags "..."
python3 -I scripts/data_pipeline/add_tool.py next               # URLs still to fetch, as one JSON list for tavily_extract
python3 -I scripts/data_pipeline/add_tool.py ingest <file|id>   # result file, or the request_id of an inline result in the session log
python3 -I scripts/data_pipeline/add_tool.py finish             # merge, apply, build_site, then the safety checks
```

Full how-to, options and checks: `documentation/adding-a-tool.md`. In Claude Code, `/add-tool <names>` runs the whole thing.

## pricing_flags.py (freemium and trial, step 4)

Fills `Has freemium`, `Has trial` (`Yes` / `No` / `Unknown`) and `For manual review` in `output/combined_tools_enriched.csv` from the saved pricing pages.

```
python3 -I scripts/data_pipeline/pricing_flags.py report out.tsv   # dry run: one row per tool with the matched phrase
python3 -I scripts/data_pipeline/pricing_flags.py apply            # write the three columns to the CSV
```

- Safe to rerun: `apply` recomputes the three columns from the pages every time, so **manual edits to those columns are overwritten**. Put lasting corrections in `OVERRIDE` (or `UNRESOLVED`) inside the script.
- The matching rules and why they are the way they are: `documentation/data-pipeline.md`, "Freemium and trial detection".

## categories.py (main category and tags)

Copies `Main category` and `Tags` from `data/tool_categories.csv` (the hand-edited source) into `output/combined_tools_enriched.csv`.

```
python3 -I scripts/data_pipeline/categories.py check   # unknown categories/tags, missing or duplicate UUIDs
python3 -I scripts/data_pipeline/categories.py apply   # runs check first, then writes the two columns
```

- The allowed main categories and tags are the two lists at the top of the script. Add a tag there before using it.
- Tags are separated by `; ` and the first tag is always the main category.

# website/

## build_site.py

Writes `site/data.json` from `output/combined_tools_enriched.csv`. The website itself is `site/index.html`, `site/app.js` and `site/style.css`: plain files with no build step. Tabulator 6.3.1 (table) and Chart.js 4.4.7 (charts) are loaded from CDNs at pinned versions.

```
python3 -I scripts/website/build_site.py              # writes site/data.json
python3 -m http.server -d site 1500           # preview at http://localhost:1500
node scripts/website/site_test.mjs                    # browser test (headless Chrome)
```

- Only the columns listed in `COLUMNS` are published. **`Mentioned by` (people's names) and the internal pipeline columns are left out on purpose.** Don't add them.
- `site/data.json` is generated and gitignored. Cloudflare builds it on every deploy.
- Filters are kept in the URL hash, so a filtered view can be bookmarked or shared, e.g. `#main=CRM&freemium=Yes`. The open tab is kept there too: `#view=analytics` (Tools is the default).

Hosting and deploys (Cloudflare Workers + Access): see `documentation/deployment.md`. Testing the page in a browser: `node scripts/website/site_test.mjs`, see `documentation/testing-the-site.md`. How the page works: `documentation/website.md`.

# markserv/ (reading the docs in a browser)

Styling patch for [markserv](https://github.com/markserv/markserv). Run `markserv .` from the project root to read `documentation/` and the other Markdown files as web pages. Install and setup: `scripts/markserv/README.md`.

# Not saved on purpose

- The WebSearch/Tavily URL enrichment, the Tavily clean-ups and the 10-pair duplicate merge were done as one-off steps in the session and are not scripts. How they were done is in `documentation/data-pipeline.md`; the decisions about individual tools in `documentation/data-decisions.md`.
- `tools.py` (an early RevOps list superseded by `revops_tools.py`) and the old pilot helpers `apply.py` and `merge.py` (they point at files that no longer exist).
