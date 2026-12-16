# Lessons

## 2026-12-14: Check competition at page level before proposing what to build

**What happened:** I proposed clusters and traffic estimates from search volume plus a quick look at who ranks. The owner asked whether we had really considered competition. We had not looked at the ranking pages themselves, real Google India results, or how strong the competing sites are.

**Rules:**
- Before recommending pages to build, tear down the top-ranking pages: what they show, data freshness, page speed, structured data, and site strength from a measured signal.
- Say up front that the search tool is US-based. Ask the owner for a Google India check on the queries that decide the plan.
- Present traffic figures as a ceiling built on stated assumptions, never as a forecast, and say what a new domain can realistically win in its first 6–12 months.

## 2026-12-15: The scratchpad is not durable

**What happened:** subagent teardown notes and the Tranco list were written to the session scratchpad. A restart wiped it before the results were merged, and one finished report had to be rewritten from the agent's memory.

**Rules:**
- Anything a later step depends on (subagent reports, downloaded reference lists) goes in the repo: notes under `docs/`, downloads under the git-ignored `data/raw/<source>/<date>/`.
- Use the scratchpad only for throwaway files that can be rebuilt in seconds.

## 2026-12-16: Apply standing owner decisions to new sources

**What happened:** the licence checks for state budgets and the Labour Bureau ended with "send permission emails" as a launch gate. The owner had already decided on 2026-10-07 that government data is usable with credit and that written permission does not gate launch. The owner sees the site as not commercial use of the data: it is free, and ads are on the site, not on sold data.

**Rules:**
- Before writing a licence-check conclusion, re-read the owner's licence decisions in `docs/decisions.md` and apply them to the new source.
- Record the terms' exact wording for the record, but treat "ask permission" clauses as covered by the credit-only rule. Don't propose permission emails as a blocker; mention one only if a source forbids reuse outright.
- Still flag hard limits that credit can't satisfy: logins, CAPTCHAs, microdata, or terms that ban reuse.
