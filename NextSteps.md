# Tool enrichment: status and next steps

Last updated: 2026-12-02 (added Waalaxy, Fellow, Otter.ai with `/add-tool`, now 300 tools, step 4d; docs step 4e; `add_tool.py` step 4f)

## Where things stand

| File | What it is |
|---|---|
| `output/combined_tools_enriched.csv` | **Working file.** 300 tools: 296 merged from the two WhatsApp groups plus 4 added by hand (Aurasell, Waalaxy, Fellow, Otter.ai, step 4d), with URLs found by search. The 296 chat rows were all searched once with WebSearch; the 83 unconfirmed rows and 23 chat-only rows were then re-checked with Tavily (2026-11-13). |
| `NextSteps.md` | This file: the running log of steps, decisions and open issues. |
| `documentation/` | Reference pages: `data-dictionary.md` (columns and values), `website.md`, `testing-the-site.md`, `deployment.md`. |
| `data/combined_tools.csv` | Clean baseline: same 300 rows and UUIDs, but no web results. |
| `data/clayclub_tools.csv`, `data/revopschat_tools.csv` | Original per-group tool lists. Untouched. |
| `data/stats/` | The per-group 3-KPI files (`clayclub_stats.md`, `revopschat_stats.md`). |
| `data/transcripts/` | The two WhatsApp exports (source data). |
| `scripts/` | Python scripts for the chat analysis and the page fetch, plus the fetch run state. See `scripts/README.md`. |
| `site/` | Static website over the working CSV (search, filters, charts). `site/data.json` is built by `scripts/website/build_site.py` and not committed. See step 4c. |
| `data/websites-markdown/` | 551 fetched pages (about 7 MB): `<UUID>.md` = company homepage (292), `<UUID>_product.md` = product page (54), `<UUID>_pricing.md` = pricing page (205). Each file starts with a front-matter block (uuid, tool, source_url, title, fetched date). |

Both combined files share the same `UUID` per tool (left-most column). Use it as the join key for fetched markdown.

### Columns in `combined_tools_enriched.csv`

`UUID`, `Tool Name`, `Category`, `Main category`, `Tags`, `URL (chat)`, `Company URL`, `Product URL`, `Pricing URL`, `URL source`, `Web check`, `Fetch check`, `Fetch check date`, `Has freemium`, `Has trial`, `Mentioned by`, `For manual review`

- `URL (chat)`: untouched, exactly what people posted.
- `Company URL`: root domain (`https://domain`, no `www.`).
- `Product URL`: only a dedicated product page. **Blank means no distinct product page** (the homepage is the product), not "not searched".
- `Pricing URL`: vendor's own pricing page, if one showed up.
- `URL source`: `Chat`, `Claude WebSearch`, `Tavily`, joined by `; ` when several sources agree.
- `Fetch check`: `fetched` (page saved) or `fetch failed`; blank where there is no Company URL. `verified` is reserved for pages a human has read. `Fetch check date`: ISO date of the fetch.
- `Has freemium`, `Has trial`: `Yes`, `No` or `Unknown` (step 4). `No` only where the page says so; `Unknown` = the page does not say, or there is no pricing page. Filter on `Unknown` to check by hand.
- `For manual review`: why a row needs a human look (unresolved URL, vague "start for free", unclear FAQ). Blank = nothing flagged. Several reasons are joined by `; `.
- `Category`: free text from the chat analysis (what people said), kept as is.
- `Main category`, `Tags`: fixed lists (step 4b). Copied from `data/tool_categories.csv`; edit that file, not these columns.

### `Web check` values

| Value | Meaning | Rows |
|---|---|---|
| `found` | A link on the vendor's own domain appeared in the results and matches the tool. | 279 |
| `found (retry)` | Same, but only after a second, reworded search. | 14 |
| `needs review` | Candidate or partial match that could not be confirmed. | 3 (Calltime, Cost, Sectorlens) |
| `not found` | Nothing plausible after a retry. Only `Growblocks` (domain is now for sale). | 1 |

Totals (2026-12-02): 298 rows have a Company URL, 60 a Product URL, 205 a Pricing URL. The 3 tools added on 2026-12-02 are `found`, so `found` is now 282.

## Next steps (in order)

### 1. Tavily pass on the unconfirmed rows: DONE (2026-11-13)
- Ran about 123 `tavily_search` calls. 83 unconfirmed rows plus 23 chat-only `found` rows were re-checked; 82 moved to `found`, the rest only gained `Tavily` in `URL source`.
- Method that worked best: `tavily_search` with `include_domains` set to the candidate domain. A hit from that domain with matching content confirms it, and the output is short. Where there was no candidate, a plain search with the tool name and category.
- Still open (4 rows):
  - `Calltime`: only `calltime.ai` turned up, which is political fundraising software. Probably the wrong tool. Ask in the chat or drop.
  - `Cost`: chat URL is `lcobuilder.com` (site: "LCO - AI VP of Sales"). The tool is called "Cost" in the chat, so likely a transcription slip. Company URL is set but the row stays `needs review`.
  - `Growblocks`: `growblocks.com` is now a domain-for-sale page; the company may be gone. Marked `not found`.
  - `Sectorlens`: `sectorlens.de` exists (Berlin AI development agency) but I could not confirm it is the "tech / backend data from job ads" tool.
- Marked `found` but worth a human glance (the site differs from the chat description): `Freckle` (now "GTM workflows from your terminal"), `Needle` (autonomous revenue agents), `XLR8` (site branded UpPost.ai), `Oxygen` (`oxygen-agent.com`, found via a vendor-written guide), `Clay API (unofficial)` (`claygenius.io`, a Clay consultancy), `Cacheflow` (acquired by HubSpot in Oct 2024, site may redirect), `AgentGPT` (Reworkd has since pivoted), `Re2.ai` (brand is Resquared).
- Changed by Tavily: `Teamfluence` now `teamfluence.com` (was `myteamfluence.com`), `Cacheflow` now `getcacheflow.com`, `Claude / Anthropic` now `anthropic.com` plus Product `claude.com`, `Facebook Ads` now `facebook.com` plus Product `facebook.com/business/tools/ads-manager`.
- Not re-checked: the 14 `found (retry)` rows (weaker evidence) and the 173 `found` rows that WebSearch confirmed.

### 2. Small clean-ups: DONE (2026-11-13)
- `SAP Integration Suite` Product URL is now the English international page `www.sap.com/products/technology-platform/integration-suite.html`, seen in a Tavily result.
- Closely (`closelyhq.com`), Demodesk (`demodesk.com`), MillionVerifier (`millionverifier.com`), ChatGPT / OpenAI (`openai.com`) were all confirmed with Tavily.
- `Salesforce` and `Salesforce (SFDC)` confirmed on `salesforce.com`, Product URL `www.salesforce.com/crm`.
- **10 near-duplicate pairs merged** in both `output/combined_tools_enriched.csv` and `data/combined_tools.csv` (306 -> 296 rows, UUIDs still identical in both files). Kept the first name, combined Category and Mentioned by, dropped the second UUID:
  Apollo.io (+ Apollo), Claude / Anthropic (+ Claude (Anthropic)), Claude Code (+ the "CloudCode" row), Claygent (+ Claygent (Clay Agent)), Google Gemini (+ "incl. Gemini Canvas"), ChatGPT / OpenAI (+ the GPT-4o variant row), Intercom (+ "incl. Fin"), WhatsApp (+ "incl. WhatsApp Business API"), Zero (+ zero.inc), Microsoft Dynamics (+ Microsoft Dynamics CRM).
  Sub-products stay separate (Salesforce CPQ, HubSpot Breeze, Zapier Central and so on).
- The per-group files (`data/clayclub_tools.csv`, `data/revopschat_tools.csv`) and `data/stats/` were **not** changed, so they still use the original names and counts.
- The 4 unresolved rows (Calltime, Cost, Growblocks, Sectorlens) were kept and flagged on purpose; you can check the chat context yourself later.

### 3. Fetch step: DONE (2026-11-13)
- Tool: `tavily_extract` (markdown, `basic` depth; `advanced` for the retry), 20 URLs per call, run by subagents. WebFetch was not used (it returns a model summary, not the page, and got a 403 on sap.com).
- Company homepages: 288 of 294 fetched. Product pages: 53 saved.
- Pricing pages: 201 saved. 93 came from a pricing link found on the company page, the rest from trying `<domain>/pricing`. Fetched guesses were kept only if the page had real pricing content (15 low-signal pages such as Telegram's were dropped).
- Pricing pages that failed (about 70, mostly 404 or blocked) have a blank `Pricing URL`; for these `Has freemium` / `Has trial` stay blank unless found another way.
- Size cap: pages over 200,000 characters are cut (Attention's homepage was 4.2M characters); the file header says `truncated: true`.
- Credits: roughly 480 URLs requested, about 100 credits at 1 credit per 5 pages (basic), a few more for the 14 advanced retries. Failed fetches should not be charged.
- **6 company pages still `fetch failed`:** `g2.com`, `openregister.de`, `phantombuster.com`, `sweep.io` (blocked even at advanced depth), `deepseek.com` (empty page, JavaScript app) and `tome.app` (404, the product looks dead). Options: try WebFetch or a browser, or leave blank.
- **Dead product URLs** (recorded by the earlier search, now 404 or empty): Attention (`/ads/conversation-intelligence-software/`), Default (`/product/routing`), Lucidchart (`/pages/landing/process-mapping`), Valuecase (`/digital-sales-room`), AgentGPT (`agentgpt.reworkd.ai` is an empty app shell). These Product URL cells should be corrected or blanked.
- Not done: a human read of the pages (`verified`). A sample check of 10-20 pages would be worthwhile, because some sites changed (Freckle, Needle, XLR8, Tome).
- The fetch script is saved in the project as `scripts/data_pipeline/fetch_pages.py` (plan, ingest, merge), with the run state in `scripts/data_pipeline/fetch_state/`. See `scripts/README.md`.

### 4. Freemium and trial: DONE (2026-11-20)
- Script: `scripts/data_pipeline/pricing_flags.py` (`report` = dry run to a TSV with the matched phrase per tool, `apply` = write to the CSV). Reads only the saved pricing pages (`data/websites-markdown/<UUID>_pricing.md`), no new fetches.
- Result: freemium Yes 84 / Unknown 212; trial Yes 80 / No 5 / Unknown 211. 95 tools have no pricing page, so they are `Unknown` for both.
- Matching rules learned from spot checks (kept in the script):
  - `$0` only counts with a billing period (`/mo`, `per user`, `forever`) or right after "Free"; a bare `$0` appeared in sliders, add-ons and usage tables.
  - "free for 14 days" is a trial, not a free plan. "always free" was dropped (it described free failed lookups, free sending, etc.).
  - Negations are removed before matching ("we don’t offer a free trial", curly apostrophes included).
  - FAQ questions ("Is there a free trial?") count only with a clear "Yes"/"No" answer to a question about whether the plan exists.
  - Per-tool exceptions go in `OVERRIDE` (so far: Teamfluence, where "free forever" is a quoted example).
- 21 rows have a `For manual review` note: the 4 unresolved URL rows, 11 with only "start/try for free", 6 with an unclear FAQ or both yes and no.
- Not done: the 117 tools that have a pricing page but no free-plan wording are `Unknown`, not `No`. Turning them into `No` is a possible later decision. Homepages (`<UUID>.md`) were not searched; they could fill some of the 95 tools with no pricing page.

### 4b. Categorization: DONE (2026-11-20)
- Source of truth: `data/tool_categories.csv` (UUID, Tool Name, Main category, Tags), filled by Claude from the tool name, the chat category and the saved homepage. Edit by hand there.
- `python3 -I scripts/data_pipeline/categories.py check` validates it; `apply` copies the two columns into the working CSV (right after `Category`).
- 26 main categories and about 150 allowed tags, listed in `scripts/data_pipeline/categories.py`. Tags are joined by `; ` and start with the main category.
- Decisions: "Revenue operations" and "Marketing" were rejected as too wide and split (Lead routing & scheduling, Forecasting & pipeline; Email marketing & automation, Advertising, Websites & e-commerce, Content & social media). Features of a parent product take the parent's main category with an `AI agents` tag (HubSpot Breeze -> CRM, Claygent -> Lead generation).
- Judgment calls worth a look: Alfa, Twain, Drift, Delphi.ai, Monaco, FindyMail, Airtop, axiom.ai, Salesforce Agentforce. Calltime, Cost, Growblocks and Sectorlens are based on the chat description only.

### 4c. Website: DONE (2026-11-20), live at https://gtme-tools.alexandre-3d6.workers.dev (behind a login)
- Stack (free):
  - `scripts/website/build_site.py` writes `site/data.json`.
  - `site/` is a single static page: Tabulator 6.3.1 + Chart.js 4.4.7 from CDNs, no bundler.
  - A Cloudflare Worker with static assets (`wrangler.jsonc`) builds and hosts it. This was planned as Cloudflare Pages, but the dashboard now sends new sites to Workers. Cloudflare Access gates it with email one-time codes for an allow-list.
- Why not the colleague's setup (GitHub Pages + Supabase login in the browser):
  - GitHub Pages can't publish a private repo for free.
  - Login in the browser hides the page, but the data file can still be downloaded directly. Cloudflare Access blocks it at the server.
- Published columns: name, main category, tags, chat description, URLs, freemium, trial, review note. **`Mentioned by` is not published** (people's names). Neither are the pipeline columns.
- Features:
  - Search across name, tags and description.
  - Filters: main category, tags (any of), freemium, trial, "needs manual review".
  - Charts per main category, freemium and trial. Each chart counts with every *other* filter applied, and clicking a bar filters.
  - Clicking a row opens details.
  - The filter state is kept in the URL hash, so a view can be shared.
- Tested locally in headless Chrome (light and dark mode):
  - Search "clay" → 6 tools.
  - CRM → 17 tools.
  - Freemium Unknown → 212 tools.
  - Tag "AI agents" → 35 tools, including HubSpot Breeze.
  - Invalid hash values are ignored, and there were no console errors.
- Hosting set up on 2026-11-20 (steps in `documentation/deployment.md`):
  - Every push to `main` redeploys.
  - Cloudflare Access (Worker → Access tab, scope **All traffic**) uses one of the two preconfigured policies (the `bingo-films.com` email domain, or the Cloudflare account). Either way only the owner can log in. Checked in a private window: the site and `/data.json` both show the login page.
  - Nobody else is invited yet.
- UI rework, in progress (2026-11-29):
  - Two tabs: **Tools** (the table, first and opens by default) and **Analytics** (the charts). The tool total and data build date are in the page footer, bottom right.
  - The filters, filter chips, tabs and tool count share one toolbar (`.toolbar`) and apply to both tabs. It stays on top while scrolling, except on screens of 860px or less.
  - The open tab is kept in the hash (`view=analytics`; left out for Tools). Reset clears the filters but keeps the tab.
  - Light/dark button (top right). The site follows the system setting until the button is clicked; the choice is then saved in the browser (`localStorage.theme`). An inline script in `index.html` sets `data-theme` on `<html>` before the first paint, and the dark colors are in `:root[data-theme=dark]` in `style.css`.
  - Text size buttons S / M / L, left of the theme button (M is the default; saved in `localStorage.size`). They set `data-size` on `<html>`, which changes the root font size (90% / 100% / 118%). **Use `rem` for font sizes in `style.css`, not `px`**, or they won't scale. The charts read the scale through `textScale()` in `app.js`.
  - Icons are in `site/assets/`: `computer_1.png` (yellow) is in the header and is the browser tab icon; `computer_2.png` (beige) isn't used yet.
  - Charts and the table can't be measured while hidden, so `render()` resizes them when their tab opens. Keep this if you add tabs or charts.
- Later: comments and a "date reviewed" per tool (in `todo.md`) would need storage. On the same free stack: Pages Functions + D1, with the user taken from the `Cf-Access-Authenticated-User-Email` header.

### 4d. Tools added from `data/tool_name_dump.md`: DONE (Aurasell 2026-11-30; Waalaxy, Fellow, Otter.ai 2026-12-02)
- `data/tool_name_dump.md` is the user's own list of tool names, separate from the chats. **Aurasell** ("Aura Sell" in that file; the vendor writes it as one word) was added at the user's request. It is not mentioned in either transcript, so `Category`, `URL (chat)` and `Mentioned by` are blank.
- UUID `9aa7334f-a894-479a-a8ab-c53b089e94e4`, added in alphabetical order to the working CSV, `data/combined_tools.csv` (UUID and name only) and `data/tool_categories.csv`. The per-group files are unchanged.
- URLs confirmed with WebSearch and Tavily. Homepage, product and pricing pages saved.
- Freemium and trial are both `Unknown`: the pricing page mentions neither (Startup plan $15,000/year, the other plans are custom). Counts are now freemium Unknown 213 and trial Unknown 212; the other counts in step 4 haven't changed. CRM now has 18 tools and the "AI agents" tag 36.
- Main category CRM. It can also run on top of Salesforce or HubSpot.
- 2026-12-02, added with `/add-tool` / `scripts/data_pipeline/add_tool.py` (step 4f), the first real run of it. Names follow the vendor's spelling, not the dump's ("FellowAI" is Fellow, "OtterAI" is Otter.ai):
  - **Waalaxy** (`75029499-d118-470a-8682-818f9d4253c1`): `waalaxy.com`, Sales engagement (LinkedIn automation, AI SDR, ...). Trial Yes (14 days), freemium Unknown. The official site only showed up in Tavily, not in WebSearch (review sites only), so `URL source` is `Tavily`.
  - **Fellow** (`983e8c27-9b93-4456-9aaa-7856021d810a`): `fellow.ai` (the older `fellow.app` still hosts the sign-up), Conversation intelligence. Freemium Yes, trial Unknown.
  - **Otter.ai** (`79a95a2f-1087-4076-b80a-cac8f28e97c8`): `otter.ai`, Conversation intelligence. The pricing page didn't appear in the search results, so the script took the link from the homepage. Freemium Yes, trial Unknown.
  - Otter's "Free forever" was split over two lines on its pricing page and was missed at first. `pricing_flags.py` now matches `free\s+forever` / `forever\s+free`; the report before and after differed only on Otter.
- Counts now: 300 tools; freemium Yes 86 / Unknown 214; trial Yes 81 / No 5 / Unknown 214; 21 flagged for manual review; Conversation intelligence 13 tools, Sales engagement 25.
- All 8 names in `data/tool_name_dump.md` are now in the dataset (HeyReach, Kickscale, Lightfield, Gainsight and Gong already were).
- Aurasell was added with a one-off script, appending company batch 16 and pricing batch 13 by hand. Since 2026-12-02, use `/add-tool` or `scripts/data_pipeline/add_tool.py` instead (step 4f, `documentation/adding-a-tool.md`).

### 4e. Documentation: DONE (2026-12-02)
- `output/next_steps.md` moved to the project root as `NextSteps.md`. It stays the running log.
- New reference pages in `documentation/`:
  - `data-dictionary.md`: every column and value, what is published, which columns are generated.
  - `website.md`: how the page works and the rules for changing it.
  - `testing-the-site.md`: local preview and the browser test.
  - `deployment.md`: the Cloudflare hosting section moved out of `scripts/README.md`, plus how a deploy works.
- New `scripts/website/site_test.mjs`: one browser test (headless Chrome, Node 22, no npm packages) replacing the throwaway test scripts used during the UI rework. 48 checks, all passing on 2026-12-02. Expected counts come from `data.json`.
- Local preview port is now 1500 in all docs (was 8000).
- The subtitle under the title (naming the two WhatsApp groups) was removed; the owner will write a new tagline.

### 4f. Simpler way to add tools by hand: DONE (2026-12-02)
- `scripts/data_pipeline/fetch_pages.py` is now safe to rerun: `plan` and `pricing_plan` only append batches for pages never planned (and `plan` still skips rows with a `Fetch check`, because 8 homepages were fetched in the pilot, before the plan files). `pricing_plan` never retries a tool that already had a pricing attempt. `ingest` refuses to overwrite a saved batch unless `FETCH_OVERWRITE=1`. A rerun of both plans on 2026-12-02 added nothing.
- New `scripts/data_pipeline/add_tool.py` (`add`, `next`, `ingest`, `finish`): the row in the three CSVs, the batches, the ingest (from a result file or a `request_id` in the session log), merge/apply/build and the safety checks. Tested end to end with a fake tool, then removed.
- New project skill `/add-tool` (`.claude/skills/add-tool/SKILL.md`) for the parts that need Claude: search, Tavily, categories, docs.
- How-to: `documentation/adding-a-tool.md`.
- First used on 2026-12-02 for Waalaxy, Fellow and Otter.ai (step 4d): the round took one `add` per tool, two fetches (the second for the pricing link found on Otter's homepage) and `finish`; all checks passed.

### 4g. Completeness score: branch `completeness-score` (2026-12-02)
- A score out of 5 per tool, shown as five circles in a new table column (sortable) and in the row details with what's missing. Computed in `build_site.py` (`DATAPOINTS`); published as `score` and `missing` in `data.json`. Datapoints: website, pricing page, freemium known, trial known, chat description (Product URL left out on purpose).
- Branched from `website-interface`, because it builds on the new table design.
- Browser test: 52 checks, all passing.

### 4h. Scripts in two folders (2026-12-02)
- `scripts/data_pipeline/`: chat analysis, `fetch_pages.py` (+ `fetch_state/`), `pricing_flags.py`, `categories.py`, `add_tool.py`.
- `scripts/website/`: `build_site.py`, `site_test.mjs`. `scripts/markserv/` stays where it is (docs viewer, not part of the data or the site).
- Moved with `git mv`. Each script finds the project root from its own location; all paths in the docs, the `/add-tool` skill and `wrangler.jsonc` were updated. Checked: the chat analysis reproduces its CSVs byte for byte, the plans and the pricing report are unchanged, the browser test passes (52).
- **The Cloudflare build command must be changed in the dashboard** to `python3 scripts/website/build_site.py` before the next push to `main`, or the deploy fails (the previous version then stays online).

### 5. Optional
- Rows with no Product URL are mostly "homepage is the product". Take real product pages from the homepage fetch (step 3) rather than searching.
- Optionally re-check the 14 `found (retry)` rows with Tavily (about 14 searches).
- Replace regional product URLs where they remain (the ones fixed so far: Confluence, Salesforce AppExchange, Salesforce Revenue Cloud, SAP).

## Rules used (so a later session stays consistent)

- Search query for unsearched rows: `"<Tool>" <first category> official website` (drop notes in brackets). For rows with a chat URL: `"<Tool>" <chat domain> <first category> product features`.
- Retry once with a reworded query when no plausible vendor site appears.
- Only record URLs that actually appeared in the results, never guessed.
- Sub-products use the parent company's domain (Claude Code -> anthropic.com, Eloqua -> oracle.com).
- Weflow's correct domain is `getweflow.com` (confirmed by you), not `weflow.ai`.

## Practical notes

- `WebSearch` has a per-session cap. `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION=500` is now set in `~/.claude/settings.json` (it refills about 100 calls per hour). The default is 200.
- Subagents share that cap, and several stopped partway when it ran out. Their unfinished rows were left unsearched, not recorded as failures.
- Tavily search results are small when `include_domains` is used, so a batch of 12-14 parallel calls fits comfortably in one turn.
- Scripts are in `scripts/` (see `scripts/README.md`): the chat analysis that builds the per-group CSVs and the page fetch. The URL enrichment and the duplicate merge were one-off steps and are not saved as scripts; the rules above are enough to recreate them.
- Steps 1-4f are done; 4 tools were added by hand in 4d (use `/add-tool` for more). **In progress: rework of the website UI/UX and the analytics charts** (`site/`). The tabs are done (see 4c); the charts themselves haven't changed yet. Preview locally with `python3 -I scripts/website/build_site.py && python3 -m http.server -d site 1500`, test with `node scripts/website/site_test.mjs`. Pushing to `main` redeploys. After that: manual review of the `For manual review` rows and of the categories, then step 5 or the rest of `todo.md` (G2 ratings, LinkedIn URLs, locations).
