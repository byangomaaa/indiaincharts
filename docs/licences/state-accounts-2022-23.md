# Licence record: state governments' own GSDP on the 2022-23 base

| Field | Value |
|---|---|
| Scope | Aggregate GSDP and per capita income figures that a state's statistics office has published on the 2022-23 base, shown in a separate section of that state's GDP page. Never ranked, charted or used for growth together with the 2011-12 base. |
| Date checked | 2026-12-28 |
| Status | ✅ Usable with credit (credit-only rule, owner decisions 2026-10-07 and 2026-12-16, `docs/decisions.md`). |

| State | Document | Terms on the publisher's site |
|---|---|---|
| Maharashtra | Commissionerate of Economics and Statistics, press note of 30 November 2026. https://mahaces.maharashtra.gov.in/files/DES_MenuLinkPDF/PressNote_MH_30.11.2026.pdf | The site's disclaimer page (https://mahaces.maharashtra.gov.in/disclaimer.do?type=D) has no wording on reuse. The state's finance site asks for permission by email (`state-budgets.md`); the owner's credit-only rule applies. |
| Tripura | Directorate of Economics and Statistics, letter of 16 October 2026. https://ecostat.tripura.gov.in/sites/default/files/publications/gsdp_nsdp_tripura_2026.pdf | Free reuse with credit: "Material featured on this website may be reproduced free of charge in any format on media without requiring specific permission. This is subject to the material being reproduced accurately and not being used in a derogatory manner or in a misleading context. Where the material is being published or issued to others, the source must be prominently acknowledged." (https://ecostat.tripura.gov.in/copyright-policy) |

## Conditions we apply

- The publisher and the document's date are printed under the figures.
- Figures are copied exactly. The loader recomputes real growth and compares it with the growth printed in the document.
- The status the document gives a year (final, revised, provisional, advance) is shown with the year.
- No emblem or logo, and no wording that implies endorsement.

## Adding a state

Only from the state's own published document, never from news. Put the PDF and a CSV of its figures in `pipeline/manual/states/` with a `.csv.meta.yml` note, add its rows to `data/sources.csv` and `data/datasets.csv`, add a row above, then run `load-manual states`. Set its status to `published` in `data/state_base_year.csv` in the same change; the build stops when the two disagree.
