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
7. **GitHub secrets.** github.com/byangomaaa/indiaincharts → Settings → Secrets and variables → Actions → New repository secret:
   - `CLOUDFLARE_API_TOKEN`: the token;
   - `CLOUDFLARE_ACCOUNT_ID`: Cloudflare → Account home → the Account ID.
8. **Workers subdomain.** Cloudflare → Workers & Pages → the right-hand panel shows the account's `*.workers.dev` subdomain. Tell Claude the part before `.workers.dev`. It isn't a secret.

## Rolling back a deploy

GitHub → Actions → rollback → Run workflow → pick the Worker and give a reason. This puts the previous version back on Cloudflare. Then fix the problem with a normal pull request, so git matches what is live.
