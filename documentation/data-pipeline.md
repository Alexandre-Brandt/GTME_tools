# Data pipeline

How the tool list was built, step by step, and how each step works. The scripts are in `scripts/data_pipeline/`
(commands: `scripts/README.md`). The rules every step follows are in [conventions.md](conventions.md), the decisions
about individual tools in [data-decisions.md](data-decisions.md), and the columns and values in
[data-dictionary.md](data-dictionary.md).

```
WhatsApp exports ──▶ chat analysis ──▶ per-group lists ──▶ merge ──▶ data/combined_tools.csv (baseline)
                                                                         │
                       URL search (WebSearch, Tavily) ◀──────────────────┘
                                   │
                                   ▼
                     output/combined_tools_enriched.csv (working file)
                                   │
         page fetch ──▶ freemium/trial detection ──▶ categories ──▶ scripts/website/build_site.py ──▶ site
```

Tools that weren't in the chats are added by hand with `scripts/data_pipeline/add_tool.py` or `/add-tool`, which
runs the same steps for one tool at a time ([adding-a-tool.md](adding-a-tool.md)).

## 1. Chat analysis

- `scripts/data_pipeline/chat_analysis/clay_tools.py` and `revops_tools.py` read the two WhatsApp exports in
  `data/transcripts/` (gitignored) and write `data/clayclub_tools.csv` and `data/revopschat_tools.csv`, plus the
  3-KPI stats in `data/stats/`.
- The tool names and their chat categories are **curated by hand inside the scripts**, not detected
  automatically. Edit the lists there to change a name.
- Both scripts were rerun on 2026-11-13 and again after the scripts moved (2026-12-02), and reproduce their CSVs
  byte for byte.
- The two lists were merged into `data/combined_tools.csv` (one row per tool, with a `UUID`), and later
  de-duplicated (10 pairs, see [data-decisions.md](data-decisions.md#merged-duplicates)). These were one-off steps,
  not scripts.

## 2. URL search

A one-off step done in Claude Code sessions, not a script. It filled `Company URL`, `Product URL`, `Pricing URL`,
`URL source` and `Web check` in the working file. The query format and the rules are in
[conventions.md](conventions.md#url-search).

1. **WebSearch pass:** all 296 chat tools were searched once with WebSearch.
2. **Tavily pass (2026-11-13):** about 123 `tavily_search` calls re-checked the 83 unconfirmed rows and 23 rows that
   only had a chat URL. 82 moved to `found`; the rest only gained `Tavily` in `URL source`.

What worked best: `tavily_search` with `include_domains` set to the candidate domain. A hit from that domain with
matching content confirms it, and the result is short. Without a candidate, a plain search with the tool name and
category.

Not re-checked: the 14 `found (retry)` rows (weaker evidence) and the 173 `found` rows that WebSearch confirmed.

## 3. Page fetch

`scripts/data_pipeline/fetch_pages.py` saves the homepage, product page and pricing page of each tool as Markdown in
`data/websites-markdown/` (`<UUID>.md`, `<UUID>_product.md`, `<UUID>_pricing.md`), each with a header (uuid, tool,
source_url, title, fetched date).

- **Tool:** `tavily_extract`, Markdown format, `basic` depth (`advanced` for the retry of failed pages), 20 URLs
  per call. Only a Claude Code session can call it (it's an MCP tool), so the script plans the batches, the session
  fetches, and the script saves the results (`plan`, `urls`, `ingest`, `merge`). Run state is kept in
  `scripts/data_pipeline/fetch_state/`.
- **Why not WebFetch:** it returns a model's summary of the page, not the page itself, and was refused (403) by
  sap.com.
- **Pricing pages:** after the homepages, `pricing_plan` takes the pricing link found on the homepage, or else tries
  `<domain>/pricing`. A guessed page was kept only if it had real pricing content: 15 low-signal pages (such as
  Telegram's) were dropped by hand. Failed pricing pages leave `Pricing URL` blank.
- **Size cap:** pages over 200,000 characters are cut, and the header says `truncated: true` (Attention's homepage
  was 4.2 million characters).
- **Results of the first run (2026-11-13):** 288 of 294 homepages, 53 product pages and 201 pricing pages (93 from a
  link on the homepage, the rest from `<domain>/pricing`).
- **Cost:** about 480 URLs, about 100 Tavily credits at 1 credit per 5 pages (basic), a few more for the 14 advanced
  retries. Failed fetches aren't charged.
- **Safe to rerun (since 2026-12-02):** `plan` and `pricing_plan` only add batches for pages that were never
  planned, and never reuse a batch number. `plan` also skips rows with a `Fetch check`, because 8 homepages were
  fetched in an early pilot, before the plan files existed. `pricing_plan` never retries a tool that already had a
  pricing attempt. `ingest` refuses to overwrite a saved batch unless `FETCH_OVERWRITE=1`.

## 4. Freemium and trial detection

`scripts/data_pipeline/pricing_flags.py` fills `Has freemium`, `Has trial` and `For manual review` from the saved
pricing pages only (no new fetches). `report <file>` is a dry run that writes the matched phrase per tool to a TSV;
`apply` writes the CSV. It recomputes everything each time, so lasting corrections go in the script, not the CSV.

Matching rules, learned from spot checks:

- `$0` only counts with a billing period (`/mo`, `per user`, `forever`) or right after "Free". A bare `$0` showed up in
  sliders, add-ons and usage tables.
- "free for 14 days" is a trial, not a free plan. "always free" is not used (it described free failed lookups, free
  sending and so on).
- "free forever" and "forever free" also match across a line break (since 2026-12-02, after Otter.ai's page was missed).
- Negations are removed before matching ("we don't offer a free trial", curly apostrophes included).
- FAQ questions ("Is there a free trial?") count only with a clear "Yes" or "No" answer about whether the plan exists.
  Otherwise the tool is flagged for manual review.
- A vague "Start for free" with nothing clearer is flagged for manual review, not counted.
- `OVERRIDE` in the script ignores a wrong "Yes" for one tool (so far Teamfluence). `UNRESOLVED` adds the manual
  review note for rows whose URL couldn't be confirmed.

`No` is only used when the page says so explicitly. The current counts are in
[data-dictionary.md](data-dictionary.md#flag-values-yes--no--unknown).

## 5. Categories

- The source of truth is `data/tool_categories.csv` (UUID, Tool Name, Main category, Tags). It was filled by Claude
  from the tool name, the chat description and the saved homepage, and is edited by hand.
- `scripts/data_pipeline/categories.py check` validates it against the allowed lists (`MAIN_CATEGORIES`, 26 values,
  and `TAGS`, about 150, at the top of the script). `apply` copies `Main category` and `Tags` into the working file,
  right after `Category`.
- The rules (what's allowed, sub-products) are in [conventions.md](conventions.md#categories).
