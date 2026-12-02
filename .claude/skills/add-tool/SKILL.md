---
name: add-tool
description: Add one or more GTM tools to the tools list by hand (tools not taken from the WhatsApp chats), e.g. "/add-tool Waalaxy, FellowAI". Finds and confirms the vendor URLs, picks the category and tags, fetches the pages, runs scripts/data_pipeline/add_tool.py and checks the result. Use whenever the user asks to add a tool to the dataset.
---

# Add tools to the list

The user gives one or more tool names (as arguments, or in their message). Add each one with the procedure below.
The full background is in `documentation/adding-a-tool.md`. Follow the project rules in `CLAUDE.md` and the search rules in `documentation/conventions.md`.

## 1. Check the names

- Run `python3 -I scripts/data_pipeline/add_tool.py add` only after the steps below, but first look for each name in
  `output/combined_tools_enriched.csv` (ignore case, spaces and punctuation). If a tool is already there, tell the
  user and skip it.
- A name the user wrote with a space may be one word at the vendor ("Aura Sell" is Aurasell). Use the vendor's
  spelling once you've seen it in the results.

## 2. Find the URLs (search, never guess)

For each tool:

1. WebSearch `"<Tool>" <what it does> official website`. If nothing plausible comes up, retry once with a reworded
   query. Send the searches for several tools in the same turn.
2. Confirm the candidate domain with `tavily_search` using `include_domains: ["<domain>"]`. A result from that domain
   whose content matches the tool confirms it.
3. Record only URLs that **appeared in the search results**:
   - Company URL: the vendor's root domain. A sub-product uses the parent's domain.
   - Product URL: only a dedicated product page. Leave it out if the homepage is the product.
   - Pricing URL: only if the vendor's own pricing page appeared in the results. Otherwise leave it out: the script
     finds the pricing link on the homepage after the fetch.
4. If you can't confirm a tool, or there are two plausible vendors, **ask the user** before adding it. Don't add a
   doubtful tool silently.

Source for `--source`: `Claude WebSearch`, `Tavily`, or both joined by `; `. `--web-check` is `found`, or
`found (retry)` if it only showed up after the reworded search.

## 3. Pick the category

- `--main`: one value from `MAIN_CATEGORIES` in `scripts/data_pipeline/categories.py`. Read the list, don't invent one.
- `--tags`: values from `TAGS` in the same file, joined by `; `, starting with the main category. Usually 3-8 tags.
- Never "Revenue operations" or "Marketing". A feature of a bigger product takes the parent's main category plus
  `AI agents`.
- If a tag that's clearly needed isn't in `TAGS`, ask the user before adding it to the list.

## 4. Add, fetch, ingest

```sh
python3 -I scripts/data_pipeline/add_tool.py add "<Name>" --company <url> [--product <url>] [--pricing <url>] \
        --source "Claude WebSearch; Tavily" --main "<Main category>" --tags "<Main category>; <tag>; ..."
```

Run `add` once per tool, then:

```sh
python3 -I scripts/data_pipeline/add_tool.py next
```

It prints a JSON list of URLs. Call `tavily_extract` with exactly those URLs, `format: "markdown"`,
`extract_depth: "basic"`, in one call. Then ingest the result:

- If Claude Code saved the result to a file (large results), pass the file path.
- If the result was shown inline, pass its `request_id`. The script reads the exact result from this session's log,
  so nothing has to be copied by hand.

```sh
python3 -I scripts/data_pipeline/add_tool.py ingest <file or request_id>
```

`ingest` says what's next. If it prints more URLs (pricing pages found on the homepages), fetch and ingest those
too. Repeat until it says everything is fetched.

Before finishing, read each new homepage (`data/websites-markdown/<UUID>.md`). If the tags don't fit what the tool
actually does, edit the row in `data/tool_categories.csv` (the source of truth for categories).

## 5. Finish and check

```sh
python3 -I scripts/data_pipeline/add_tool.py finish
node scripts/website/site_test.mjs
```

`finish` runs merge, the freemium/trial detection, the categories and the site build, then checks that the three
CSVs still have the same UUIDs and that no other tool's row changed. If it reports a problem, stop and tell the user.

## 6. Update the docs

- `documentation/data-decisions.md`, "Tools added by hand": add a row per tool (name, date, UUID, domain, main
  category, freemium/trial, anything unusual such as the source or a name change).
- `NextSteps.md`: update the counts in "Current status", the line in step 4d and the "Last updated" line.
- `documentation/data-dictionary.md` and `README.md`: the tool count and the counts that changed.
- `CLAUDE.md`: the tool count and the list of tools added by hand.
- If a tool came from `data/tool_name_dump.md`, say which names from that file are still not added.

## 7. Report

Show the user a short table of the new tools (name, website, main category, freemium, trial, ⚑ if flagged) and
what you couldn't confirm. Don't commit or push unless the user asks.
