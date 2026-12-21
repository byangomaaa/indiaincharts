# NITI Aayog: licence record

- **Publisher:** NITI Aayog (Government of India), niti.gov.in
- **Data we plan to use:** aggregate state figures from published reports only, starting with the National Multidimensional Poverty Index (MPI) for the "poorest state in India" ranking page (Cluster 1, wave 1). No microdata.
- **Owner decision (2026-12-17):** aggregate numbers may be used, citing the official report. This applies the credit-only rule of 2026-10-07 and 2026-12-16 (`docs/decisions.md`).
- **Terms wording:** not yet recorded. On 2026-12-17 niti.gov.in returned HTTP 403 to automated requests (copyright-policy, terms-conditions and website-policies pages), so the terms were not read. When the owner downloads the report (into `pipeline/manual/niti/`), copy the site's copyright or terms text into this file. Per the owner's rule this is a record, not a launch gate, unless the terms ban reuse outright.
- **Conditions we apply:**
  - Cite the report on every surface: name, edition, year and page or table. Print the URL as text.
  - Reproduce the figures exactly.
  - Label MPI as a different measure from per capita income.
  - Imply no endorsement, and use no NITI Aayog logo or emblem.
- **Ingestion:** manual upload (the site blocks automated fetches; we do not get around that). PDF tables are checked against the original before publishing.

## Report received and checked (2026-12-18)
- File: `pipeline/manual/niti/India-National-Multidimentional-Poverty-Index-2023.pdf` (owner download; PDF git-ignored). "India: National Multidimensional Poverty Index — A Progress Review 2023"; foreword dated 17 July 2023.
- Copyright statement (PDF p. 2): "Copyright @ NITI Aayog, 2023 ... Source of Maps: Census of India 2011 & Political Map of India 10th Edition (Survey of India) and DHS Program Spatial Data Repository (DHS 2020)." No reproduction terms are stated anywhere in the report.
- Use: aggregate state figures only (Table 1, headcount ratio, intensity, MPI for NFHS-4 2015-16 and NFHS-5 2019-21), with citation of the report, per the owner decision of 2026-12-17. The report's maps and design are not reused.
- Extracted to `pipeline/manual/niti/mpi-2023-states.csv` (37 rows, PDF p. 352); every value compared with the PDF text layer by script (37/37) and with the rendered page.
