# Runbook

Steps the owner does by hand. Claude walks through each one in chat. Never paste the API token into chat or into a file.

## Cloudflare and GitHub set-up (Phase 1 Foundation, 2026-12-19)

1. **Two-factor login.**
   - Cloudflare: profile (top right) → Authentication → Two-factor authentication.
   - GitHub: Settings → Password and authentication.
   - Save the backup codes somewhere outside this Mac.
2. **Zero Trust (free).** Cloudflare dashboard → Zero Trust → choose a team name (e.g. `indicharts`) → Free plan. If it asks for a card, stop and decide. The fallback is a password check in our own Worker (Foundation spec).
3. **Access applications.** Zero Trust → Access → Applications → Add an application → Self-hosted. Do it twice:
   - `staging.indicharts.com`;
   - `indicharts.com`.

   For each:
   - policy "Allow", Include → Emails → the owner's address;
   - session duration 24 hours;
   - login method One-time PIN.
4. **`www` record and redirect.**
   - DNS → Records → Add record: type `AAAA`, name `www`, IPv6 `100::`, Proxied (orange cloud).
   - Rules → Redirect Rules → Create rule:
     - when "Hostname equals `www.indicharts.com`";
     - then Dynamic, expression `concat("https://indicharts.com", http.request.uri.path)`;
     - status 301;
     - preserve query string on.
5. **Zone settings for indicharts.com.**
   - SSL/TLS → Edge Certificates → Always Use HTTPS on.
   - DNS → Settings → DNSSEC on.
   - Security → Bots: Bot Fight Mode off, "Block AI bots" off, managed robots.txt off.
6. **API token.** Profile → API Tokens → Create Token → Create Custom Token:
   - Permissions: Account › Workers Scripts › Edit; Zone › Workers Routes › Edit.
   - Account Resources: Include › this account.
   - Zone Resources: Include › Specific zone › indicharts.com.
   - No IP filter, no expiry.

   Copy the token once. It is shown only one time.
7. **GitHub secrets, in two environments, never at repo level.** Claude first creates the environments `staging` (usable only from the `staging` branch) and `production` (only from `main`). Then, in github.com/byangomaaa/indiaincharts → Settings → Environments, open each environment → Add environment secret, and add the same two secrets to both:
   - `CLOUDFLARE_API_TOKEN`: the token;
   - `CLOUDFLARE_ACCOUNT_ID`: Cloudflare → Account home → the Account ID.

   With the secrets inside the environments, a workflow pushed to any other branch can't read them.
8. **Workers subdomain.** Cloudflare → Workers & Pages → the right-hand panel shows the account's `*.workers.dev` subdomain. Tell Claude the part before `.workers.dev`. It isn't a secret.

## Deploy order

A production deploy sends the media host first, then the site. If the site deploy fails, media files are already live. That is harmless, because media names are versioned and nothing points to the new ones yet. Re-run the workflow.

## Rolling back a deploy

GitHub → Actions → rollback → Run workflow → pick the Worker and give a reason. This puts the previous version back on Cloudflare. Then fix the problem with a normal pull request, so git matches what is live.

**Production: roll back `indicharts` (the pages) only, never `indicharts-media` alone.** The pages point at media files by versioned name. An older media version lacks the files the current pages use, so their cards and CSVs return 404, and it puts an older `manifest.json` live, which the next deploy reads to decide which old files to keep. A rolled-back page version still finds its media, because every deploy keeps the files of the last 90 days. The workflow refuses `indicharts-media` unless `confirm_media` is typed as `indicharts-media`; use that only when the media Worker itself is broken (for example a bad `_headers`), and run a normal production deploy straight after.

## Site build

Order, locally and in CI (`.github/workflows/ci.yml`):

1. **Facts.** `cd pipeline && uv run indicharts-pipeline facts --out ../site/.facts`. Computes every number and sentence from `/data`, checks each page against the quality gate and writes one JSON file per page. Nothing is written if a check fails.
2. **Build.** `cd site && INDICHARTS_ENV=staging npm run build` (or `production`). Writes `site/dist` and the media files (cards, CSVs, embed SVGs) to `site/.media`.
3. **Finalize.** `node infra/scripts/finalize.mjs site/dist staging` (or `production`). Writes `_headers` and `robots.txt`; staging gets the media under `/media/`, production loses `/admin/`.
4. **Checks.** `env_guard.mjs build site/dist <env>`, `budget.mjs site/dist`, `page_checks.mjs site/dist site/.media <env>`. Then the Node tests that read the build: `INDICHARTS_ENV=<env> node --test site/tests/ infra/tests/` (without the variable, 58 of them skip).
5. **Browser checks.** `cd site && npm run check:browser` (needs `npx playwright install chromium` once). Checks for sideways scroll, the red state above the anchor ad band, the live security policy, and Lighthouse on six pages. The `pages` CI job runs this and keeps the screenshots as the `browser-report` artifact.

**A facts-gate failure** prints `facts: FAIL: N problem(s)` and then one line per problem, each starting with the page id (for example `gsdp-assam: ...`). Typical causes: a number in a sentence that does not match the data, a missing source line for a dataset, a note without a full stop, or a link to a page that does not exist. Fix the data or the text code in `pipeline/src/indicharts_pipeline/pages/`, then re-run. Do not edit the JSON files.

**A page_checks problem** prints `page_checks: <page>: <problem>`. Read the page path first, then the problem: `missing <section>` (a required section is absent), `banned word "x": "...context..."` (text standard), `inline style=" attribute` or `inline <script>` (all styles and scripts are files), `Dataset needs <field>` (structured data), or a link or media address that does not resolve. Fix the template or the facts text, rebuild, re-run.

**Adding a correction.** Append one row to `data/corrections.csv` (header: `date,page,what_changed,reason`), for example `2026-12-30,/economy/gsdp/assam/,Corrected the 2023-24 growth figure,MoSPI revised the series`. The file is only appended to; never edit or delete an earlier row. The facts step reads it and the `/corrections/` page lists every row, so the next build shows it. Do this through a pull request.

**Media retention.** Media files (cards, CSVs, embed SVGs) have versioned names. A production deploy (`infra/scripts/media_assemble.mjs`) sends the fresh build plus every file of the live manifest (`https://media.indicharts.com/manifest.json`) that was served in the last 90 days, so an old share link or embed keeps working. Each manifest entry has `first_served` and `last_served`; fresh files also carry `current: true`. A file marked current in the live manifest that the new build replaces counts as served until that deploy (last served = deploy day), so a gap of more than 90 days between deploys drops nothing that pages used until then. After that its `last_served` is never touched again, so a replaced file expires 90 days after the deploy that replaced it. A live manifest from before `current` (no entry has it) is read by the old rule: the entries with the newest `last_served` are the current ones. Each file fetched from the live site is checked against the hash in its name. If the live manifest is missing, the deploy refuses with "live manifest missing: refusing to drop old media files" rather than drop old files.

**First production deploy.** The first media deploy has no live manifest, so the owner allows it once:

1. GitHub → Settings → Secrets and variables → Actions → Variables → New repository variable `MEDIA_FIRST_DEPLOY` = `1`.
2. Merge the release PR into `main`.
3. Delete the variable right after `deploy-production` is green. Any later deploy with the variable set exits 1 on purpose, because a live manifest then exists.

**Manual media deploy.** Assemble first: `node infra/scripts/media_assemble.mjs site/.media infra/media/public infra/media/out`. Then `cd site && npx wrangler deploy -c ../infra/wrangler.media.json`. Without `infra/media/out` the deploy has nothing to send.

## Data robot

- **Daily:** `data-refresh` runs at 06:30 India time from `staging`. No change → nothing. Change → snapshot Release, PR `data/refresh-…` into `staging`: **pass** merges itself; **hold** is labelled `needs-review` and assigned to the owner. While any robot refresh PR is open, no new one is opened (merge or close it to let updates flow again). **Fail** → red run, GitHub emails the owner.
- **Promotion:** after the staging deploy's `live-check` passes, `data-promote` copies `/data` to `main` through `data/promote-…` (merges itself; `data-only` guards it). Only the robot's own updates, and only when the staging deploy of that commit succeeded (`promote_gate.mjs`). Data loaded or merged by hand waits for the owner's staging → main merge; the robot opens a `reminder` issue saying so.
- **Reminders:** issues labelled `reminder` (download due, or overdue > 14 days). Close the issue once the file is loaded.
- **New base year:** the same step asks MoSPI daily for state GDP on the 2022-23 base and opens one `reminder` issue when figures appear. Keep it open until the site has moved; a closed one is opened again the next day. Each month, check the states' own websites and update `data/state_base_year.csv` (the base-year page reads it: status, note and the date checked) and `docs/state-base-year.md`; add a state with `load-manual states` (`docs/licences/state-accounts-2022-23.md`).
- **Hand-loaded sources:** drop the PDF and its `.meta.yml` in `pipeline/manual/<source>/`, then ask Claude to run `load-manual <source>`.
- **Revoke the robot:** GitHub → Settings → Developer settings → GitHub Apps → indicharts-data-robot → Revoke all user tokens / Uninstall; delete the `data-robot` environment secret.

## IndexNow

`infra/scripts/indexnow.mjs` tells Bing and the other participating search engines which pages changed. Google does not take part; it reads the sitemap.

- **By itself:** deploy-production saves the live sitemaps before the deploy and announces the pages whose `lastmod` ("Last updated") changed after it, plus new and removed pages. A design-only release announces nothing.
- **A failure never stops a release:** the two steps carry on and leave a warning on the run.
- **Key:** public by design, served at `https://indicharts.com/{KEY}.txt` (production only, written by `finalize.mjs`, checked by `env_guard.mjs`). To change it, change `KEY` and release.
- **By hand:** `node infra/scripts/indexnow.mjs all` announces every page of the live sitemaps. Use it once after set-up, not routinely.
