# Conventions

Rules for finding and recording data, so later sessions stay consistent. How each step works is in
[data-pipeline.md](data-pipeline.md); decisions about individual tools are in [data-decisions.md](data-decisions.md).
The rules for the CSV files themselves (generated columns, flag values, CSV format) are in `CLAUDE.md` and
[data-dictionary.md](data-dictionary.md).

## URL search

- Search query for unsearched rows: `"<Tool>" <first category> official website` (drop notes in brackets). For rows
  with a chat URL: `"<Tool>" <chat domain> <first category> product features`.
- Retry once with a reworded query when no plausible vendor site appears.
- Only record URLs that actually appeared in the results, never guessed ones.
- Sub-products use the parent company's domain (Claude Code → anthropic.com, Eloqua → oracle.com).
- `Company URL` is the root domain, written `https://domain` without `www.`. `Product URL` is only a dedicated
  product page; leave it blank when the homepage is the product.

## Source files

- `data/clayclub_tools.csv`, `data/revopschat_tools.csv` and `data/stats/` are the original outputs of the chat
  analysis. Never change them, even when tools are merged or renamed later: they keep the original names and counts.
- `data/combined_tools.csv`, `output/combined_tools_enriched.csv` and `data/tool_categories.csv` always have the
  same UUIDs in the same order. A UUID is never changed or reused.

## Tool names

- Chat tools keep the name used in the chat.
- Tools added by hand use the vendor's own spelling ("Aura Sell" → Aurasell, "OtterAI" → Otter.ai).
- Near-duplicates (the same tool under two names) are merged into one row; sub-products of a bigger product
  (Salesforce CPQ, HubSpot Breeze) stay separate tools.

## Categories

- Main categories and tags come from the fixed lists in `scripts/data_pipeline/categories.py` (`MAIN_CATEGORIES`,
  `TAGS`). A new tag is added to the list first, then used.
- Tags are joined by `; ` and the first tag is always the main category.
- No very broad categories. "Revenue operations" and "Marketing" were rejected as too wide and split into Lead routing
  & scheduling, Forecasting & pipeline, Email marketing & automation, Advertising, Websites & e-commerce, and
  Content & social media.
- A feature of a bigger product takes the parent's main category plus the `AI agents` tag (HubSpot Breeze → CRM,
  Claygent → Lead generation).
- Edit categories in `data/tool_categories.csv`, never in the working CSV.

## Freemium and trial

- `No` only when the pricing page explicitly says there is none. Otherwise `Unknown`.
- Lasting corrections go in `OVERRIDE` or `UNRESOLVED` in `scripts/data_pipeline/pricing_flags.py`, never in the CSV.
