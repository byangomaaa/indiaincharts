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

## Data robot

- **Daily:** `data-refresh` runs at 06:30 India time from `staging`. No change → nothing. Change → snapshot Release, PR `data/refresh-…` into `staging`: **pass** merges itself; **hold** is labelled `needs-review` and assigned to the owner. While any robot refresh PR is open, no new one is opened (merge or close it to let updates flow again). **Fail** → red run, GitHub emails the owner.
- **Promotion:** after the staging deploy's `live-check` passes, `data-promote` copies `/data` to `main` through `data/promote-…` (merges itself; `data-only` guards it). Only the robot's own updates, and only when the staging deploy of that commit succeeded (`promote_gate.mjs`). Data loaded or merged by hand waits for the owner's staging → main merge; the robot opens a `reminder` issue saying so.
- **Reminders:** issues labelled `reminder` (download due, or overdue > 14 days). Close the issue once the file is loaded.
- **Hand-loaded sources:** drop the PDF and its `.meta.yml` in `pipeline/manual/<source>/`, then ask Claude to run `load-manual <source>`.
- **Revoke the robot:** GitHub → Settings → Developer settings → GitHub Apps → indicharts-data-robot → Revoke all user tokens / Uninstall; delete the `data-robot` environment secret.
