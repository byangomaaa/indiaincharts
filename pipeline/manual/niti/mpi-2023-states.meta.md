# NITI Aayog national MPI 2023: state/UT table (source note)

- Publisher: NITI Aayog (Government of India)
- Report: "India: National Multidimensional Poverty Index — A Progress Review 2023" (cover reads "INDIA NATIONAL MULTIDIMENSIONAL POVERTY INDEX, A PROGRESS REVIEW 2023"; second edition, based on NFHS-5)
- Release date as printed: the report prints no separate release date. The prefatory messages and foreword are each dated "17 July, 2023, New Delhi" (PDF pages 4-13). The report's cover and copyright page say 2023.
- Source URL (as supplied by the owner's download): https://www.niti.gov.in/sites/default/files/2023-08/India-National-Multidimentional-Poverty-Index-2023.pdf
- Licence reference: docs/licences/niti-aayog.md (owner decision 2026-12-17: aggregate figures usable with citation of the official report)
- File: pipeline/manual/niti/India-National-Multidimentional-Poverty-Index-2023.pdf (410 PDF pages; PDF page = printed page + 28 in the data-tables section)
- Table used: Table 1 - "State/UT-Wise: Headcount Ratio, Intensity, MPI", PDF page 352 (printed page 324). Index of Tables on PDF page 351.
- Date extracted: 2026-12-18

## Copyright / reproduction terms printed in the report
PDF page 2 (inside cover), exact text:
"Copyright @ NITI Aayog, 2023
NITI Aayog
Government of India
Sansad Marg, New Delhi – 110001
Cover & Report Design by: Think Inc Studio
Source of Maps: Census of India 2011 & Political Map of
India 10th Edition (Survey of India) and DHS Program
Spatial Data Repository (DHS 2020)."
No reproduction or reuse terms are stated anywhere else in the PDF (text search for copyright, reproduc-, all rights, permission found only this page).

## Columns
- h_*: headcount ratio H, % of population multidimensionally poor. a_*: intensity A, % (average deprivation share among the poor). mpi_*: MPI = H x A, printed as a 0-1 index with 3 decimals (not a percentage).
- *_2019_21: NFHS-5 (2019-21). *_2015_16: NFHS-4 (2015-16).
- Values are exactly as printed, with the trailing "%" removed from H and A. The report's own change columns are not copied.
- Rows: 28 states, 8 UTs, then "India" (36 + 1 = 37 rows). Names as printed. Merged units appear as "Dadra & Nagar Haveli & Daman & Diu" (one row) and as separate "Jammu & Kashmir" and "Ladakh" rows. Kerala is printed "Kerala" (report predates the rename to Keralam). Every unit has a figure; none is blank.
- The report prints the all-India row as 24.85 / 47.14 / 0.117 (2015-16) and 14.96 / 44.39 / 0.066 (2019-21).

## How checked
1. Text was extracted from PDF page 352 with macOS PDFKit and parsed by script.
2. The page was rendered to an image and read separately; every row was compared field by field against the image and matched the extracted text.
3. Range check (H, A between 0 and 100; MPI between 0 and 1) and MPI ≈ H x A / 10000 within 0.0011: no row failed.
