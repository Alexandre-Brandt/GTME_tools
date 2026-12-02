# Website feature ideas

Ideas for possible new features on the website. Nothing here is planned or built yet.

## Synergies

An area of the website where users see which tools pair well together to cover different areas of the GTM stack.

Examples of pairings:

- CRM & Sales engagement platform
- Lead generation & Sales engagement platform
- CRM & CPQ solution
- CPQ solution & Billing solution

### Views (modes)

1. **Feature pairing:** which tools complement each other in what they do.
2. **Integration:** how the tools connect to each other: native integration, custom integration, MCP, etc., and the drawbacks of each.
3. **Bundle discounts (later):** bundles that several tools could offer together to a startup that would buy licences for each tool. See [Bundle discounts](#bundle-discounts).

### Notes

- Synergies would have to be very visual to work well.
- It needs to show how the areas of the stack are connected.
- There is still a lot to think about.

### Data model (draft)

Kept in files for now: CSVs in `data/`, edited by hand or by a script, and turned into the website's JSON by
`build_site.py`. The tables are designed so they can later move to a database (Cloudflare D1) as they are.

#### Two levels

1. **Category pairings:** which *areas* of the GTM stack work together, e.g. CRM ↔ CPQ. Few rows (the 26 main
   categories give at most 325 pairs, realistically 30-60). This is the map the visual view is built on.
2. **Tool pairings:** which *tools* work well together, e.g. a given CRM with a given CPQ tool. Each one belongs
   to a category pairing. With 300 tools there are about 45,000 possible pairs, so these are curated, never complete.

Integrations hang off tool pairings: one pair can connect in several ways (native, Zapier, MCP, …).

```
category_pairings 1 ──── n tool_pairings 1 ──── n integrations
        │                      │
   main categories          tools (UUID)
```

#### `data/category_pairings.csv`

| Column | Example | Meaning |
|---|---|---|
| `pairing_id` | `crm--cpq-billing` | Fixed ID, built from the two categories. |
| `category_a`, `category_b` | `CRM`, `CPQ & billing` | Two values from `MAIN_CATEGORIES`, in alphabetical order so each pair exists once. |
| `data_flow` | `a_to_b` | Which way data mostly moves: `a_to_b`, `b_to_a` or `both`. Draws the arrows in the visual view. |
| `why` | Quotes are built from the deal and the products in the CRM | One or two sentences: what the pairing gives you. |
| `strength` | `core` | `core` (almost every stack has it), `common` or `niche`. Line thickness in the view. |

#### `data/tool_pairings.csv`

| Column | Example | Meaning |
|---|---|---|
| `pairing_id` | `tp-0001` | Fixed ID. |
| `tool_a_uuid`, `tool_b_uuid` | UUIDs | The two tools. Ordered by tool name so each pair exists once. |
| `tool_a_name`, `tool_b_name` | | Only for reading the file; a check script compares them to the UUIDs. |
| `category_pairing_id` | `crm--cpq-billing` | Which category pairing it belongs to. Must exist, and must match the tools' main categories (or say why not). |
| `fit` | | What each tool covers and why they complement each other (the **feature pairing** view). |
| `overlap` | | Features both tools have, which you'd pay for twice. |
| `source` | URL, `Chat`, `Own experience` | Where the claim comes from. Same rule as for URLs: no guessing. |
| `last_checked` | `2026-12-02` | Integrations and features change often. |

#### `data/integrations.csv`

One row per way of connecting a tool pairing (the **integration** view).

| Column | Example values | Meaning |
|---|---|---|
| `integration_id` | `int-0001` | Fixed ID. |
| `pairing_id` | `tp-0001` | The tool pairing. |
| `type` | `native`, `marketplace app`, `connector` (Zapier, Make, n8n), `API / custom`, `MCP`, `file import` | How they connect. |
| `built_by` | `tool_a`, `tool_b`, `third party`, `you` | Who builds and maintains it. Says who to blame when it breaks. |
| `direction` | `a_to_b`, `b_to_a`, `two_way` | Which way the data syncs. |
| `what_syncs` | `contacts; companies; deals` | The objects that move, joined by `; `. |
| `timing` | `real-time`, `scheduled`, `manual` | How fresh the data is on the other side. |
| `cost` | `included`, `paid add-on`, `higher plan needed` | What it costs on top of the licences. |
| `setup_effort` | `low`, `medium`, `high` | Rough effort: click to connect vs. a developer project. |
| `drawbacks` | Only syncs every 15 minutes; custom fields not supported | Known limits. |
| `doc_url` | | The vendor's page describing the integration. |
| `last_checked` | `2026-12-02` | |

#### Bundles (later, see [Bundle discounts](#bundle-discounts))

| File | Columns |
|---|---|
| `bundles.csv` | `bundle_id`, `name`, `discount`, `conditions` (e.g. startups under 50 people), `valid_from`, `valid_to`, `partner_contact` |
| `bundle_tools.csv` | `bundle_id`, `tool_uuid` (a bundle can have 2 or more tools) |

Partner terms may be confidential. Everything in the website's JSON is visible to every logged-in visitor, so
bundles are the point where a database with access checks (D1 + a Worker) is probably needed.

#### What the website would get

`build_site.py` would write the tools as today, plus the relations, referring to each other by ID:

```json
{
  "tools": [{ "id": "…", "name": "…", "main": "CRM", "…": "…" }],
  "category_pairings": [{ "id": "crm--cpq-billing", "a": "CRM", "b": "CPQ & billing", "flow": "a_to_b", "strength": "core", "why": "…" }],
  "tool_pairings": [{ "id": "tp-0001", "a": "<uuid>", "b": "<uuid>", "category_pairing": "crm--cpq-billing", "fit": "…",
                      "integrations": [{ "type": "native", "direction": "two_way", "cost": "included", "…": "…" }] }]
}
```

- **Feature view:** the categories as nodes and the category pairings as lines. Clicking a line lists its tool
  pairings with `fit` and `overlap`.
- **Integration view:** the same map, but the tool pairings show their integrations (type, direction, cost, effort,
  drawbacks).
- The existing filters (category, tags, freemium…) could filter which tools and pairings are shown.

#### Rules to keep it consistent

- IDs never change and are never reused, like the tool UUIDs.
- Each pair is stored once, in alphabetical order (no A↔B and B↔A duplicates).
- A check script (like `categories.py check`) validates the files: the UUIDs exist, the categories are in
  `MAIN_CATEGORIES`, the values come from the allowed lists, there are no duplicate pairs, and every integration
  has a pairing.
- Claims need a `source`. Integration details come from the vendor's docs or marketplace page.

#### Open questions

- **Pairs or stacks?** Is a pair enough, or do we also need *stacks* (3+ tools that cover a whole flow, e.g. lead
  generation → sales engagement → CRM)? A stack could be a later table: `stacks.csv` + `stack_tools.csv`.
- **Same-category pairs:** two tools from the same main category (e.g. a CRM and a CRM add-on). Allowed, or always
  through tags?
- **Who curates, and how?** By hand, with Claude doing the research (like `/add-tool`), or suggested by users
  later, which would need a database.
- **Rating a pairing:** is `strength` on the category level enough, or should each tool pairing get a score?
- **Sub-products:** HubSpot Breeze or Claygent already pair with their parent product. Do those count as pairings?
- **Where to start:** a first version could be only the category map (`category_pairings.csv`, about 30 rows)
  with the existing tools listed under each category. No tool pairings needed yet.

## Bundle discounts

This feature will require business partnerships.

How it works: tools partner and propose a bundle. A buyer company gets a discount when it buys the bundle, i.e. several products that have synergies.
