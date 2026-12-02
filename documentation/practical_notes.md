# Practical notes

Things learned while working on the project: tool limits and what worked. Moved from `NextSteps.md` on 2026-12-02. How each step works is in [data-pipeline.md](data-pipeline.md).

- `WebSearch` has a per-session cap. `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION=500` is now set in `~/.claude/settings.json` (it refills about 100 calls per hour). The default is 200.
- Subagents share that cap, and several stopped partway when it ran out. Their unfinished rows were left unsearched, not recorded as failures.
- Tavily search results are small when `include_domains` is used, so a batch of 12-14 parallel calls fits comfortably in one turn.
- Scripts are in `scripts/data_pipeline/` and `scripts/website/` (see `scripts/README.md`). The URL enrichment and the duplicate merge were one-off steps and are not saved as scripts; the rules in [conventions.md](conventions.md) are enough to recreate them.
