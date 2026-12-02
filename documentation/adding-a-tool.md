# Adding a tool by hand

Most tools come from the WhatsApp chats. Tools from anywhere else (for example `data/tool_name_dump.md`) are added
by hand with `scripts/data_pipeline/add_tool.py`.

## The quick way: ask Claude

In Claude Code, in this project:

```
/add-tool Lemlist, tl;dv
```

The `/add-tool` skill (`.claude/skills/add-tool/SKILL.md`) follows the steps below:

1. It searches for each tool and confirms the website.
2. It picks the category and tags, then fetches and saves the pages.
3. It runs the checks, updates the docs (`data-decisions.md`, `NextSteps.md`, the counts) and shows you a summary.

If a tool is doubtful, for example two possible vendors, it asks you first. It doesn't commit.

## What happens, step by step

Some steps need Claude, because only a Claude Code session can search the web and call Tavily. The script does all
the file work.

| Step | Who | What |
|---|---|---|
| 1. Find the URLs | Claude | WebSearch, then a Tavily check on the vendor's domain. Only URLs that appeared in the results are used, never guessed ones. |
| 2. Pick the category | Claude | One main category and some tags, from the fixed lists in `scripts/data_pipeline/categories.py`. |
| 3. `add_tool.py add` | script | Checks that the name isn't already in the list and that the tags are allowed. Creates the UUID and adds the row, in alphabetical order, to the three CSVs. Plans the pages to fetch. |
| 4. `add_tool.py next` | script | Prints the URLs still to fetch. |
| 5. Fetch | Claude | `tavily_extract` on those URLs. |
| 6. `add_tool.py ingest` | script | Saves the pages to `data/websites-markdown/`. If a tool had no known pricing page, it looks for a pricing link on the saved homepage (otherwise it tries `<domain>/pricing`) and asks for one more fetch. |
| 7. `add_tool.py finish` | script | Runs merge, the freemium/trial detection, the categories and the site build, then the safety checks. |
| 8. Docs | Claude | Adds the tool to `documentation/data-decisions.md`, updates the counts in `NextSteps.md`, `README.md`, `data-dictionary.md` and `CLAUDE.md`. |

### Commands

```sh
python3 -I scripts/data_pipeline/add_tool.py add "Example Tool" --company https://example.com --pricing https://example.com/pricing \
        --source "Claude WebSearch; Tavily" --main "Sales engagement" --tags "Sales engagement; LinkedIn automation"
python3 -I scripts/data_pipeline/add_tool.py next
python3 -I scripts/data_pipeline/add_tool.py ingest <result file or request_id>
python3 -I scripts/data_pipeline/add_tool.py finish
node scripts/website/site_test.mjs
```

Run `add` once per tool, then do `next` and `ingest` once for all of them together.

`add` options:

| Option | Required | Meaning |
|---|---|---|
| `--company` | yes | Homepage. Written as `https://domain` (no `www.`, no path) whatever form you give. |
| `--product` | no | Only a dedicated product page. Left out if it's the homepage. |
| `--pricing` | no | The vendor's pricing page, if the search showed it. Otherwise the script looks for it after the fetch. |
| `--source` | yes | `Claude WebSearch`, `Tavily` and/or `Chat`, joined by `; `. |
| `--web-check` | no | `found` (default), `found (retry)`, `needs review` or `not found`. |
| `--main` | yes | Main category, from `MAIN_CATEGORIES`. |
| `--tags` | yes | Tags joined by `; `. The main category is put first if you leave it out. |
| `--chat-url` | no | Only if someone posted a link in a chat. |

## Safety checks

- **`add`** refuses names that are already in the list, ignoring case, spaces and punctuation ("Aura Sell" matches
  "Aurasell"). It also lists similar names to look at.
- **`add`** refuses tags or main categories that aren't in the allowed lists.
- **`finish`** checks that:
  - the three CSVs have the same UUIDs in the same order
  - there are no duplicate UUIDs
  - compared with the last commit, no other tool's row changed and none was removed

  It stops with `PROBLEMS:` if any check fails.
- **`fetch_pages.py`** never reuses a batch number. `plan` and `pricing_plan` only add new batches for pages that
  were never planned, and `ingest` refuses to overwrite a batch that was already saved.

## Undo before committing

All changes are in tracked files plus a few new ones, so git can undo them:

```sh
git restore output/combined_tools_enriched.csv data/combined_tools.csv data/tool_categories.csv scripts/data_pipeline/fetch_state/
git clean -n data/websites-markdown scripts/data_pipeline/fetch_state    # list the new files; repeat with -f to delete them
python3 -I scripts/website/build_site.py
```

## Good to know

- `Category`, `URL (chat)` and `Mentioned by` stay blank for tools added by hand, because nobody mentioned them in
  the chats. On the website, "Said in the chat" shows "—".
- If a pricing page given with `--pricing` fails to fetch, it isn't retried another way. The tool ends up with
  freemium and trial `Unknown`, like other tools with no pricing page.
- To change a category later, edit `data/tool_categories.csv`, then run `python3 -I scripts/data_pipeline/categories.py apply`
  and `python3 -I scripts/website/build_site.py`.
- Aurasell (2026-11-30) was added by hand, before this script existed. Its batches are company 16 and pricing 13.
