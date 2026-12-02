# Deployment

The website is online at **https://gtme-tools.alexandre-3d6.workers.dev**, behind a login. This page covers how it gets there, how it was set up and how to give someone access.

## How a deploy works

```
push to main ──▶ Cloudflare Workers Builds
                   1. python3 scripts/website/build_site.py   (CSV -> site/data.json)
                   2. npx wrangler deploy             (uploads site/ as static assets)
                 ──▶ https://gtme-tools.alexandre-3d6.workers.dev
browser ──▶ Cloudflare Access (login) ──▶ the page and data.json
```

- **Only changes to the site trigger a deploy.** Cloudflare's **Build watch paths** (Worker → Settings → Build) are set to include only:
  - `site/*` (the page)
  - `scripts/website/*` (the build script)
  - `output/combined_tools_enriched.csv` (the only data the build reads)
  - `wrangler.jsonc` (the hosting configuration)

  A push that only changes other files (`NextSteps.md`, `documentation/`, `todo.md`, the data pipeline scripts…) is skipped and shows as skipped under **Deployments**. If the site starts reading another file, add it to the include paths. Set up on 2026-12-02.
- **Only `main` is deployed.** Pushing another branch does nothing online, because per-branch preview URLs are switched off in `wrangler.jsonc` (`"preview_urls": false`).
- `site/data.json` is never committed. Cloudflare builds it from `output/combined_tools_enriched.csv` on every deploy, so a data change goes online by committing the CSV and pushing to `main`.
- There is no server code. `wrangler.jsonc` (at the project root) only tells Cloudflare to serve the `site/` folder.
- It's a Worker and not a Cloudflare Pages site because Cloudflare now sends new static sites to Workers. The result is the same: free static hosting.

### Before pushing to `main`

```sh
python3 -I scripts/website/build_site.py     # stops with a message if the data has a problem
node scripts/website/site_test.mjs           # browser test, see testing-the-site.md
```

If `build_site.py` fails, the Cloudflare build fails in the same way and the previous version stays online.

### After pushing

- Follow the build in the Cloudflare dashboard: **Compute → Workers & Pages → gtme-tools → Deployments**. A build takes about a minute.
- Open the site and check the footer: it shows the tool count and when the data was built.
- If a deploy breaks the site, the previous version can be restored from the same **Deployments** page, or by reverting the commit and pushing again.

## Setup (done once, 2026-11-20)

1. Go to **Compute → Workers & Pages → Create application → Import a repository** and pick `GTME_tools`. Settings:
   - Project name: `gtme-tools` (must match `name` in `wrangler.jsonc`)
   - Build command: `python3 scripts/website/build_site.py` (was `python3 scripts/build_site.py` until the scripts moved into subfolders on 2026-12-02; change it under the Worker → **Settings → Build → Build command**)
   - Deploy command: `npx wrangler deploy`

   Every push to `main` then rebuilds and redeploys the site at `https://gtme-tools.<subdomain>.workers.dev`.
2. In Zero Trust, choose the **Free** plan (up to 50 users; it may ask for a card even at $0). The team name is `alex-gtm-tools`.
3. Gate the site: open the Worker → **Access** tab → **Protect this Worker behind Access**.
   - Scope: **All traffic**. The default, "Previews only", leaves the live site public.
   - Authentication policy: one of the two preconfigured policies, either of which lets in only the owner today:
     - **Email domain** (`bingo-films.com`, with a one-time code sent by email)
     - **Cloudflare account** (members of this Cloudflare account only)
   - Click **Apply Access**.
4. Check the gate. In a private browser window:
   - `https://gtme-tools.alexandre-3d6.workers.dev` and `/data.json` should both show the Cloudflare login page.
   - After you log in, the site loads.

## Giving someone access

Go to Zero Trust → **Access → Policies** and create an Allow policy that includes **Emails**. Attach it to the `gtme-tools` application, and make sure **One-time PIN** is enabled as a login method. No redeploy is needed.

Nobody else is invited yet.

## Why this setup

- **Free**, and works with a private GitHub repo. GitHub Pages can't publish a private repo on the free plan.
- **A real gate.** Cloudflare Access blocks requests at the server, so nothing, including `data.json`, is sent before login. A login screen inside the page (like a Supabase login) would hide the page but leave the data file downloadable by anyone with the URL.
- **What is published** is limited to the columns in `COLUMNS` in `scripts/website/build_site.py`. `Mentioned by` (names of people in the WhatsApp groups) and the transcripts must never go online, even behind the login. See [data-dictionary.md](data-dictionary.md).

## Later

Comments and a "date reviewed" per tool (in `todo.md`) need storage, which a static site doesn't have. On the same free stack this could be a Worker with a D1 database, taking the user from the `Cf-Access-Authenticated-User-Email` header that Access adds to each request.
