# Tool enrichment: status and next steps

Last updated: 2026-12-02 (reference material moved to `README.md` and `documentation/`; this file now tracks status and tasks)

Ticked boxes are done (greyed out in markserv). Open tasks are unticked boxes inside each step. How things work and
the decisions behind them are in the [README](README.md) and `documentation/`.

**Contents**

- [x] [1. Tavily pass on the unconfirmed rows](#1-tavily-pass-on-the-unconfirmed-rows) (2026-11-13)
- [x] [2. Small clean-ups](#2-small-clean-ups) (2026-11-13)
- [x] [3. Fetch step](#3-fetch-step) (2026-11-13)
- [x] [4. Freemium and trial](#4-freemium-and-trial) (2026-11-20)
- [x] [4b. Categorization](#4b-categorization) (2026-11-20)
- [x] [4c. Website](#4c-website) (2026-11-20, new design live 2026-12-02)
- [x] [4d. Tools added by hand](#4d-tools-added-by-hand) (2026-11-30, 2026-12-02)
- [x] [4e. Documentation](#4e-documentation) (2026-12-02)
- [x] [4f. Simpler way to add tools by hand](#4f-simpler-way-to-add-tools-by-hand) (2026-12-02)
- [x] [4g. Completeness score](#4g-completeness-score) (2026-12-02)
- [x] [4h. Scripts in two folders](#4h-scripts-in-two-folders) (2026-12-02)
- [ ] [5. Optional](#5-optional)

## Current status

- 300 tools. Freemium Yes 86 / Unknown 214; trial Yes 81 / No 5 / Unknown 214; 21 flagged for manual review.
  Details: [data-dictionary.md](documentation/data-dictionary.md).
- The new website design (tabs, dark mode, text size, completeness score) is live. The analytics charts themselves
  haven't changed yet (4c).
- Pushing to `main` redeploys only when the site, its build script or the working CSV changed (build watch paths,
  see [deployment.md](documentation/deployment.md)).
- Next: the manual review of the flagged rows and of the categories (the open tasks below), then step 5 or the rest
  of `todo.md` (G2 ratings, LinkedIn URLs, locations).

## Next steps (in order)

### 1. Tavily pass on the unconfirmed rows
- 2026-11-13: about 123 Tavily searches re-checked 106 rows; 82 moved to `found`.
  How: [data-pipeline.md](documentation/data-pipeline.md#2-url-search). URL changes:
  [data-decisions.md](documentation/data-decisions.md#url-changes-and-confirmations).
- Resolve the 4 unresolved websites ([details](documentation/data-decisions.md#unresolved-websites)). Ask in the
  chat or drop.
  - [ ] Calltime
  - [ ] Cost
  - [ ] Growblocks
  - [ ] Sectorlens
- [ ] Look at the 8 tools whose website differs from the chat description
  ([list](documentation/data-decisions.md#website-differs-from-the-chat-description)).

### 2. Small clean-ups
- 2026-11-13: regional product pages replaced, several URLs confirmed, 10 near-duplicate pairs merged (306 → 296
  rows). Details: [data-decisions.md](documentation/data-decisions.md#merged-duplicates).

### 3. Fetch step
- 2026-11-13: 288 of 294 homepages, 53 product pages and 201 pricing pages saved with `tavily_extract`.
  How: [data-pipeline.md](documentation/data-pipeline.md#3-page-fetch).
- [ ] 6 homepages still `fetch failed` ([list](documentation/data-decisions.md#pages-that-couldnt-be-fetched)): try
  WebFetch or a browser, or leave blank.
- [ ] Correct or blank the 5 dead product URLs ([list](documentation/data-decisions.md#pages-that-couldnt-be-fetched)).
- [ ] Read a sample of 10-20 saved pages by hand (`Fetch check` = `verified`), because some sites changed (Freckle,
  Needle, XLR8, Tome).

### 4. Freemium and trial
- 2026-11-20: `pricing_flags.py` fills the flags from the saved pricing pages.
  How and matching rules: [data-pipeline.md](documentation/data-pipeline.md#4-freemium-and-trial-detection).
- [ ] Review the 21 rows flagged for manual review (on the site: "Needs manual review"; reasons in
  [data-dictionary.md](documentation/data-dictionary.md#for-manual-review)).
- [ ] Decide: the 117 tools that have a pricing page but no free-plan wording are `Unknown`, not `No`. Turn them
  into `No`?
- [ ] Search the saved homepages for the 95 tools with no pricing page; they could fill some flags.

### 4b. Categorization
- 2026-11-20: main category and tags for every tool, from fixed lists.
  How: [data-pipeline.md](documentation/data-pipeline.md#5-categories); rules:
  [conventions.md](documentation/conventions.md#categories).
- [ ] Check the judgment calls ([list](documentation/data-decisions.md#category-judgment-calls)).

### 4c. Website
- Live at https://gtme-tools.alexandre-3d6.workers.dev (behind a login) since 2026-11-20. How it works:
  [website.md](documentation/website.md); hosting: [deployment.md](documentation/deployment.md).
- UI rework (2026-11-29 to 2026-12-02), live on 2026-12-02:
  - [x] Tabs, light/dark mode, text size, icon, footer.
  - [x] Completeness score (step 4g).
  - [ ] Rework the analytics charts themselves.
  - [ ] Write a new tagline under the title (the old subtitle naming the WhatsApp groups was removed).
- [ ] Later: comments and a "date reviewed" per tool. Needs storage: a Worker with a D1 database, with the user taken
  from the `Cf-Access-Authenticated-User-Email` header.
- Feature ideas (Synergies, bundle discounts): [website-features-ideas.md](website-features-ideas.md).

### 4d. Tools added by hand
- Aurasell (2026-11-30), Waalaxy, Fellow and Otter.ai (2026-12-02), from `data/tool_name_dump.md`. All names in that
  list are now in the dataset. Details: [data-decisions.md](documentation/data-decisions.md#tools-added-by-hand).

### 4e. Documentation
- 2026-12-02: `documentation/` created, `NextSteps.md` moved to the project root, browser test added
  (`scripts/website/site_test.mjs`), local preview on port 1500. Later the same day: `README.md`, and the reference
  parts of this file moved to `data-pipeline.md`, `data-decisions.md`, `conventions.md` and `practical_notes.md`.

### 4f. Simpler way to add tools by hand
- 2026-12-02: `fetch_pages.py` made safe to rerun, new `scripts/data_pipeline/add_tool.py` and the `/add-tool` skill.
  First used for Waalaxy, Fellow and Otter.ai; all checks passed.
  How: [adding-a-tool.md](documentation/adding-a-tool.md).

### 4g. Completeness score
- 2026-12-02: five circles per tool in the table (score out of 5, what's missing on hover and in the details).
  Built on branch `completeness-score`, merged and live the same day. Datapoints:
  [data-dictionary.md](documentation/data-dictionary.md#completeness-score-website-only).

### 4h. Scripts in two folders
- 2026-12-02: `scripts/data_pipeline/` and `scripts/website/` ([scripts/README.md](scripts/README.md)). Checked: the
  chat analysis reproduces its CSVs byte for byte, the plans and the pricing report are unchanged, the browser test
  passes.
- [x] Cloudflare build command changed to `python3 scripts/website/build_site.py` (owner, before the push).
- [x] Cloudflare build watch paths set (owner): only `site/*`, `scripts/website/*`,
  `output/combined_tools_enriched.csv` and `wrangler.jsonc` trigger a deploy.

### 5. Optional
- [ ] Rows with no Product URL are mostly "homepage is the product". Take real product pages from the saved
  homepages rather than searching.
- [ ] Re-check the 14 `found (retry)` rows with Tavily (about 14 searches).
- [ ] Replace regional product URLs where they remain (fixed so far: Confluence, Salesforce AppExchange, Salesforce
  Revenue Cloud, SAP).
