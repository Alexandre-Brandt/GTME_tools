# GTM tools

A list of 300 GTM and sales tools: 296 mentioned in two Berlin WhatsApp groups (BerlinRevOpsChapter and
ClayClubBerlin), plus 4 added by hand. Each tool is enriched with its website, product and pricing pages, saved
copies of those pages, freemium and trial flags, and a category with tags.

The list is published as a searchable website, behind a login:
**https://gtme-tools.alexandre-3d6.workers.dev**

## Where things are

| Path | What it is |
|---|---|
| `output/combined_tools_enriched.csv` | **The working file.** One row per tool with every column. |
| `data/combined_tools.csv` | The baseline: same rows and UUIDs, with the chat data but no web results. |
| `data/tool_categories.csv` | Where main categories and tags are edited. |
| `data/clayclub_tools.csv`, `data/revopschat_tools.csv`, `data/stats/` | The original per-group lists and stats from the chat analysis. Never changed. |
| `data/transcripts/` | The two WhatsApp exports (source data, not in git). |
| `data/websites-markdown/` | Saved pages: `<UUID>.md` (homepage), `<UUID>_product.md`, `<UUID>_pricing.md`. |
| `data/tool_name_dump.md` | The owner's own list of tool names, outside the chats. |
| `scripts/data_pipeline/` | Scripts that build the data: chat analysis, page fetch, freemium/trial, categories, adding tools. |
| `scripts/website/` | Building (`build_site.py`) and testing (`site_test.mjs`) the website. |
| `scripts/markserv/` | Styling for reading these docs in a browser with markserv. |
| `site/` | The website: one static page. `site/data.json` is generated, not committed. |
| `documentation/` | Reference pages, see below. |
| `NextSteps.md` | Status, open tasks and a short log of the steps done. |
| `todo.md` | The roadmap. |
| `website-features-ideas.md` | Ideas for new website features (Synergies, bundle discounts). |
| `request/Request.md` | The original brief. |
| `CLAUDE.md` | Instructions for Claude Code in this project. |

`UUID` (the left-most column) is the join key across the CSVs, the saved pages and the website data.

## Documentation

| Page | What it covers |
|---|---|
| [data-dictionary.md](documentation/data-dictionary.md) | Every column and value, what's published on the site, the completeness score. |
| [data-pipeline.md](documentation/data-pipeline.md) | How the data was built, step by step: chat analysis, URL search, page fetch, freemium/trial, categories. |
| [data-decisions.md](documentation/data-decisions.md) | Decisions about individual tools: unresolved websites, URL fixes, merged duplicates, tools added by hand. |
| [conventions.md](documentation/conventions.md) | Rules for search, names, categories and flags. |
| [adding-a-tool.md](documentation/adding-a-tool.md) | Adding a tool by hand with `/add-tool` or `add_tool.py`. |
| [website.md](documentation/website.md) | How the website works and the rules for changing it. |
| [testing-the-site.md](documentation/testing-the-site.md) | Local preview and the browser test. |
| [deployment.md](documentation/deployment.md) | Cloudflare hosting, login and deploys. |
| [practical_notes.md](documentation/practical_notes.md) | Tool limits and tips learned along the way. |
| [scripts/README.md](scripts/README.md) | The commands of every script. |

## Common commands

```sh
python3 -I scripts/website/build_site.py          # build site/data.json from the working CSV
python3 -m http.server -d site 1500               # preview at http://localhost:1500
node scripts/website/site_test.mjs                # browser test of the site
python3 -I scripts/data_pipeline/categories.py check
markserv .                                        # read the docs in a browser
```

In Claude Code, `/add-tool <names>` adds tools to the list.

Plain Python 3 (standard library only) and Node 22; no packages to install.
