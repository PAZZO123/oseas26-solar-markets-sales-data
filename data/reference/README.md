# Reference tables (committed)

Small lookup tables that the pipeline needs and that contain no survey microdata.

| File | Content | Source |
| --- | --- | --- |
| `rwa_sectors.csv` | 416 sector codes with sector, district and province names | Value labels of variables `ml01`, `ml02`, `ml03` in the PHC5 2022 codebook (DDI), [NISR catalogue 109](https://microdata.statistics.gov.rw/index.php/catalog/109) |
| `gogla_rwa_sales.csv` | Solar energy kits sold in Rwanda by GOGLA affiliates, H1 2016 to 2024; `status` says whether each figure is published or derived from GOGLA's rounded % changes | GOGLA Rwanda Country Brief (2022), GOGLA Sales and Impact Reports H2 2022 and H2 2024; report and page per row |
| `boundary_name_fixes.csv` | Sector names spelled differently in the geoBoundaries ADM3 file and in the census | Found by matching (district, sector) names; 415 of 416 matched without a fix |

Sector codes have four digits: the first two are the district code, the first one is the
province code (e.g. `1101` = Gitega sector, district 11 Nyarugenge, province 1 City of Kigali).
