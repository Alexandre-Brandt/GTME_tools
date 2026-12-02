# Data decisions

Decisions about individual tools, and why, so they aren't undone or redone by mistake. How the steps work is in
[data-pipeline.md](data-pipeline.md); the general rules are in [conventions.md](conventions.md). Open follow-ups
are tracked as tasks in [NextSteps.md](../NextSteps.md).

## Unresolved websites

Kept in the list and flagged for manual review on purpose (`UNRESOLVED` in `pricing_flags.py`), so the owner can
check the chat context.

| Tool | What was found | Status |
|---|---|---|
| Calltime | Only `calltime.ai`, which is political fundraising software. Probably the wrong tool. | `needs review`. Ask in the chat or drop. |
| Cost | The chat link is `lcobuilder.com` ("LCO - AI VP of Sales"). The name "Cost" is probably a transcription slip. | Company URL set, still `needs review`. |
| Growblocks | `growblocks.com` is a domain-for-sale page; the company may be gone. | `not found` |
| Sectorlens | `sectorlens.de` exists (a Berlin AI development agency), but couldn't be confirmed as the "tech / backend data from job ads" tool. | `needs review` |

## Website differs from the chat description

Marked `found`, but the site doesn't quite match what people said in the chat. Worth a human look.

| Tool | Note |
|---|---|
| Freckle | Now "GTM workflows from your terminal". |
| Needle | Now autonomous revenue agents. |
| XLR8 | Site branded UpPost.ai. |
| Oxygen | `oxygen-agent.com`, found through a guide written by the vendor. |
| Clay API (unofficial) | `claygenius.io`, a Clay consultancy. |
| Cacheflow | Acquired by HubSpot in October 2024; the site may redirect. |
| AgentGPT | Reworkd has since pivoted. |
| Re2.ai | The brand is Resquared. |

## URL changes and confirmations

Changed by the Tavily pass (2026-11-13):

- Teamfluence: `teamfluence.com` (was `myteamfluence.com`)
- Cacheflow: `getcacheflow.com`
- Claude / Anthropic: `anthropic.com`, product page `claude.com`
- Facebook Ads: `facebook.com`, product page `facebook.com/business/tools/ads-manager`

Clean-ups (2026-11-13):

- SAP Integration Suite: product page is the English international page
  `www.sap.com/products/technology-platform/integration-suite.html`, seen in a Tavily result. Other regional product
  pages fixed: Confluence, Salesforce AppExchange, Salesforce Revenue Cloud.
- Confirmed with Tavily: Closely (`closelyhq.com`), Demodesk (`demodesk.com`), MillionVerifier
  (`millionverifier.com`), ChatGPT / OpenAI (`openai.com`).
- Salesforce and Salesforce (SFDC): `salesforce.com`, product page `www.salesforce.com/crm`.
- Weflow: `getweflow.com` (confirmed by the owner), not `weflow.ai`.

## Merged duplicates

On 2026-11-13, 10 near-duplicate pairs were merged in both `output/combined_tools_enriched.csv` and
`data/combined_tools.csv` (306 → 296 rows). The first name was kept, `Category` and `Mentioned by` were combined, and
the second UUID was dropped:

| Kept | Merged into it |
|---|---|
| Apollo.io | Apollo |
| Claude / Anthropic | Claude (Anthropic) |
| Claude Code | the "CloudCode" row |
| Claygent | Claygent (Clay Agent) |
| Google Gemini | "incl. Gemini Canvas" |
| ChatGPT / OpenAI | the GPT-4o variant row |
| Intercom | "incl. Fin" |
| WhatsApp | "incl. WhatsApp Business API" |
| Zero | zero.inc |
| Microsoft Dynamics | Microsoft Dynamics CRM |

Sub-products stay separate tools: Salesforce CPQ, HubSpot Breeze, Zapier Central and so on. The per-group files and
`data/stats/` were not changed, so they still use the original names and counts.

## Pages that couldn't be fetched

- **Homepages that failed (6):** `g2.com`, `openregister.de`, `phantombuster.com`, `sweep.io` (blocked even at
  advanced depth), `deepseek.com` (empty page, JavaScript app) and `tome.app` (404, the product looks dead).
- **Dead product pages** recorded by the URL search, now 404 or empty: Attention
  (`/ads/conversation-intelligence-software/`), Default (`/product/routing`), Lucidchart
  (`/pages/landing/process-mapping`), Valuecase (`/digital-sales-room`), AgentGPT (`agentgpt.reworkd.ai` is an empty
  app shell). These `Product URL` cells should be corrected or blanked.

## Freemium and trial

- **Teamfluence:** "free forever" on its pricing page is a quoted example, not their plan. Ignored with `OVERRIDE`.
- **Otter.ai:** "Free forever" was split over two lines on its pricing page and was missed at first. The pattern now
  allows a line break; a before/after report showed Otter.ai was the only tool that changed (2026-12-02).
- **Aurasell:** both `Unknown`. The pricing page mentions neither (Startup plan $15,000 a year, the others custom).

## Category judgment calls

Worth a second look: Alfa, Twain, Drift, Delphi.ai, Monaco, FindyMail, Airtop, axiom.ai, Salesforce Agentforce.
Calltime, Cost, Growblocks and Sectorlens are categorised from the chat description only.

## Tools added by hand

From `data/tool_name_dump.md`, the owner's own list of tool names (separate from the chats). These tools aren't in
either transcript, so `Category`, `URL (chat)` and `Mentioned by` are blank. Names follow the vendor's spelling, not
the list's.

| Tool | Added | UUID | Notes |
|---|---|---|---|
| Aurasell | 2026-11-30 | `9aa7334f-a894-479a-a8ab-c53b089e94e4` | "Aura Sell" in the list. `aurasell.ai`, CRM (can also run on top of Salesforce or HubSpot). Added with a one-off script, as company batch 16 and pricing batch 13, before `add_tool.py` existed. |
| Waalaxy | 2026-12-02 | `75029499-d118-470a-8682-818f9d4253c1` | `waalaxy.com`, Sales engagement (LinkedIn automation, AI SDR, …). Trial Yes (14 days). The official site only showed up in Tavily (WebSearch returned review sites), so `URL source` is `Tavily`. `AI SDR` added after reading the homepage ("AI LinkedIn outreach"). |
| Fellow | 2026-12-02 | `983e8c27-9b93-4456-9aaa-7856021d810a` | "FellowAI" in the list. `fellow.ai` (the older `fellow.app` still hosts the sign-up), Conversation intelligence. Freemium Yes. |
| Otter.ai | 2026-12-02 | `79a95a2f-1087-4076-b80a-cac8f28e97c8` | "OtterAI" in the list. `otter.ai`, Conversation intelligence. Its pricing page wasn't in the search results, so the script took the link from the homepage. Freemium Yes. |

All 8 names in `data/tool_name_dump.md` are in the dataset; HeyReach, Kickscale, Lightfield, Gainsight and Gong
were already there from the chats.
