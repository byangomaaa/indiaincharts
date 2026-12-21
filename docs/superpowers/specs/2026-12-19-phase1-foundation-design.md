# Phase 1, part 1: Foundation (environments, deploys, CI)

Date: 2026-12-19 · Status: for owner review · First of four Phase 1 parts for the first release (`docs/decisions.md`, 2026-12-19)

## Purpose

The first release is the 35 content pages built from the four approved designs. To get there, Phase 1 has four parts, each with its own spec and plan, built in this order:

1. **Foundation** (this spec): environments, deploys, CI, security settings.
2. **Data pipeline**: MoSPI, the RBI Handbook, NITI MPI and CPI.
3. **Site**: the Astro templates, site pages and SEO.
4. **Launch**: AdSense, Search Console and Bing, and unlocking production.

Foundation builds no content. It proves that code goes from GitHub to Cloudflare to `indicharts.com` safely:
- every check runs before anything is deployed;
- staging and production stay locked;
- nothing deploys except through a reviewed pull request (or a data-only robot pull request, from part 2 on).

## Owner decisions this spec rests on (2026-12-19)

- Domain **indicharts.com** on Cloudflare Registrar; brand **IndiCharts**.
- Host on **Cloudflare Workers with static assets**, not Pages. This replaces "Cloudflare Pages" in CLAUDE.md §4 and §11.
- Lock staging with **Cloudflare Access** (one-time email code). If the Zero Trust sign-up asks for a card, the owner decides at that point. The fallback is a password check in a small Worker of our own.
- **Production stays locked with Access until Launch** (part 4). The lock is removed as a reviewed step.
- **New figures for existing pages go live automatically** once every check passes. **New pages wait for the owner's weekly review.**
- Old values are kept: revisions add rows and never overwrite. Snapshots are stored only when the source has changed, never as identical copies. Everything stays on free tiers.

## Cloudflare facts relied on

All read on 2026-12-19 from developers.cloudflare.com: Workers limits, static-assets billing, headers, and workers.dev routing.

| Fact | Value |
|---|---|
| Requests to static assets | free and unlimited (a Worker script is billed only where one runs) |
| Free plan Worker requests | 100,000 a day |
| Files per Worker version (Free) | 20,000 |
| Largest asset file | 25 MiB |
| `_headers` rules | 100 rules; 2,000 characters per line |
| `_redirects` | 2,000 static + 100 dynamic |
| Turning off `workers.dev` | `workers_dev = false` in the Wrangler config; turning it off in the dashboard alone is undone by the next deploy |
| Preview URLs | turning off `workers.dev` does **not** turn off Version or Preview URLs |
| `_headers` | not applied to responses produced by Worker code |

Consequences for this design:
- **No project runs Worker code.** The three projects are pure static assets, so `_headers` always applies and no request counts against the daily limit.
- **We never create preview or version uploads.** Deploys use `wrangler deploy` only. The plan confirms the exact Wrangler setting that turns preview URLs off. The live check (below) proves that no `workers.dev` or preview address answers.

## 1. Environments

| | Staging | Production | Media |
|---|---|---|---|
| Address | `staging.indicharts.com` | `indicharts.com` (`www` redirects to it) | `media.indicharts.com` |
| Worker project | `indicharts-staging` | `indicharts` | `indicharts-media` |
| Lock | Access (email code) | Access until Launch | none (public files only) |
| Search engines | `X-Robots-Tag: noindex` on every response + robots.txt `Disallow: /` | allowed once unlocked; never noindex | `X-Robots-Tag: noindex` on CSV/JSON; images indexable |
| Deployed from | merge into `staging` | merge into `main` | merge into `main` (production media only) |

- **www redirect:** `www.indicharts.com` → `https://indicharts.com/` with a 301, done by a Cloudflare Single Redirect rule (free plan). `_redirects` can't do it, because it matches paths, not hostnames.
- **Media:**
  - staging's media are served by the staging project itself under `staging.indicharts.com/media/`, behind the same lock, so unreleased images never appear on the public media host;
  - files have versioned, immutable names and `Cache-Control: public, max-age=31536000, immutable`;
  - every media address is built from one setting, `MEDIA_BASE`, as decided on 2026-12-17;
  - move to R2 at about 15,000 files, as decided on 2026-12-17.
- **Spare addresses:** `workers_dev = false` on all three projects; preview URLs off; no other routes.

## 2. Code flow and branch protection

- `feature/*` → pull request into `staging` → pull request from `staging` into `main`.
- **On `staging` and `main`:**
  - direct pushes are refused, for admins too;
  - merging needs a pull request with every required check green;
  - force-pushes and deletion are blocked.
- **Data robot** (it arrives in part 2; Foundation sets up the rule):
  - it opens pull requests from `data/*` branches and may merge its own pull request automatically;
  - it may do so only when the `data-only` check passes, meaning every changed file is under `/data`;
  - any other change needs the owner's approval.
- **Deploys run only from GitHub Actions** after the checks pass. Cloudflare's own Git builds are not connected.
- **Rollback:** `wrangler rollback` to the previous version. Foundation tries a rollback once.

## 3. Repository layout and tools

```
/pipeline        Python package (part 2 fills it): uv, pyproject.toml + uv.lock, pytest, ruff
/site            Astro + TypeScript: npm + package-lock.json; one placeholder home page in Foundation
/site/prototype  approved prototype pages: the reference for part 3; their tests stay in CI
/data            processed data (part 2); never hand-edited
/infra           Wrangler configs for the three Worker projects, `_headers` sources
/.github         workflows, Dependabot settings, pull request template
```

- **Exact versions everywhere.**
  - Python is pinned in `.python-version`.
  - Node is pinned to the current LTS in `.nvmrc`.
  - Wrangler is pinned in `package.json`, at a version with 20,000-file support or newer.
  - Lockfiles are committed. CI and the Mac use the same versions.
- **Foundation placeholders:**
  - `/site` builds one page;
  - `/pipeline` has one passing test;
  - the media project serves `/healthcheck.txt`.

## 4. CI checks

**On every pull request (required for merging):**

| Check | Fails when |
|---|---|
| `tests` | any pipeline, prototype (83 Python + 6 node to start) or site test fails |
| `build` | the site does not build for the target environment |
| `budget` | any built page is over 100 KB of HTML+CSS, or over 50 KB of scripts |
| `env-guard` | the staging build lacks noindex headers or the `Disallow: /` robots.txt; the production build contains `noindex` or any `staging.indicharts.com` address (including staging media); any Wrangler config has `workers_dev` on |
| `data-only` | on a robot pull request, any changed file is outside `/data` (a human pull request passes this check) |
| `secrets` | GitHub secret scanning with push protection (repository setting) |

**After every deploy** (`live-check` workflow; it emails the owner on failure):
- Staging and production answer with the Cloudflare Access login, not the page. Once Launch removes the production lock, production must instead answer 200 with no noindex.
- `indicharts.workers.dev`, `indicharts-staging.workers.dev` and `indicharts-media.workers.dev` do not serve our content.
- `www.indicharts.com` answers 301 to `https://indicharts.com/`.
- `media.indicharts.com/healthcheck.txt` answers 200 with the immutable cache header.

**Every check is shown to fail once**, by a deliberately broken commit or input, before Foundation is called done.

**Added in later parts, not here:** Lighthouse/CWV budget, link checker, structured-data validation, summary number-match test, data validation.

## 5. Security

**Headers, from `_headers` on staging and production:**
- `Content-Security-Policy: default-src 'self'; img-src 'self' https://media.indicharts.com data:; style-src 'self'; script-src 'self'; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'`.
  - Part 3 adjusts it for the embed pages, which other sites may frame.
  - Part 4 adds exactly the domains AdSense and its consent message need.
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`. No preload until after launch.
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()`

**Domain settings on Cloudflare:**
- Always Use HTTPS on; DNSSEC on.
- "Block AI bots" off; Cloudflare's managed robots.txt off.
- Bot Fight Mode off, so search and AI crawlers are not challenged. Access keeps everyone out until Launch.

**Secrets:** `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, stored in GitHub Actions secrets only.
- The token can edit Workers scripts in this one account and nothing else: no DNS, no billing.
- The owner creates it and pastes it into GitHub, so it never passes through Claude.

**GitHub, all free for public repositories:** Dependabot alerts and version updates (weekly, grouped), secret scanning, push protection.

## 6. Alerts and cost

- **Alerts:** GitHub's own email on a failed workflow, covering checks, deploys and `live-check`. No new service.
- **Cost:** ₹0 beyond the domain ($11.17 a year). `docs/costs.md` is updated with the limits above and the date they were checked.

## 7. Owner steps

Claude gives a step-by-step guide for each.

1. Two-factor login on Cloudflare and GitHub.
2. Activate Cloudflare Zero Trust, free plan, for Access. If a card is asked for, decide then.
3. Create the API token with the listed permissions, and add both secrets in GitHub.
4. Approve the Foundation pull requests.

Claude does the rest, through `gh` and Wrangler:
- branch protection;
- the Worker projects and custom domains;
- the Access applications;
- the redirect rule.

## 8. Done when

- A merge into `staging` appears at `staging.indicharts.com`, behind the email code.
- A merge into `main` appears at `indicharts.com`, locked.
- `media.indicharts.com/healthcheck.txt` serves the file with the immutable header.
- `www` redirects, and the `workers.dev` addresses don't serve our content.
- Every check in §4 runs, and each one has been shown to fail once.
- Direct pushes to `main` and `staging` are refused.
- A rollback has been done once.
- CLAUDE.md (§4, §11, current status) and `docs/decisions.md` record the Workers, Access and production-lock decisions. `docs/costs.md` lists the limits relied on.

## Out of scope

The data pipeline, real pages, Lighthouse, AdSense, Search Console and Bing, and unlocking production. Those are parts 2–4.
