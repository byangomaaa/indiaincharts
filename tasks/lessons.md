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
