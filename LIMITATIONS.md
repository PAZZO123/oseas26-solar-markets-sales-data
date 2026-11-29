# What this model cannot see

This page covers the two Rwanda layers in `outputs/` (off-grid solar penetration and underserved
solar market, version 0.2, after the OSEAS 2026 jury feedback) and their open variant in
`outputs/open/` (the same without the wealth index). The file each number comes from is given in
brackets.

## 1. What it measures, and what it doesn't

- It estimates the share of households whose **main** lighting source is solar (census 2022).
  Households that own a solar lantern but mainly use something else are not counted.
- **The solar labels are themselves partly estimated.** The published sector tables report grid
  and solar together as "electricity". We measure the electrified and unserved shares per
  sector exactly, but split "electrified" into solar and grid with a proxy (electrified minus
  grid-connected, scaled to the published province solar shares). The underserved layer depends
  only on the measured part; the penetration layer depends on the proxy. The census microdata,
  which separates solar per household, removes this step once we have access.
- It says nothing about system size, quality or whether systems still work. A broken solar
  home system still counts as "served" if the household reported it as its main light.
- It covers households only. Productive use (pumps, mills, shops, clinics) is not measured.
- "Underserved" means households with neither grid nor solar as their main light. It does not
  measure ability or willingness to pay.

**Independent check.** The Rwanda DHS 2025 survey (14,427 households, solar asked separately)
agrees with our district pattern: correlation 0.79 for the census solar labels and 0.84 for the
model [`reports/dhs_validation.json`]. Our levels are about 6 points lower, which is three years
of solar growth since the 2022 census (DHS 2025: solar 19.6% nationally).

## 2. Where it will be wrong

- **Inside a sector.** Labels are sector averages (416 sectors). The model never sees a single
  village, so a poor village inside a better-off sector is averaged away, and the 1 km
  pixels can be smoother or more extreme than reality. Pixel predictions re-aggregated to
  sectors differ from the labels by 7.3 pp (solar) and 10.3 pp (grid) on average
  [`reports/reaggregation.csv`].
- **In districts it has not seen.** With whole districts held out, the solar-share error is
  7.9 pp on average (R² 0.23, linear model), against 7.7 pp with random splits; for grid share
  11.3 pp (R² 0.63, LightGBM) [`reports/cv_results.csv`]. Solar use is only weakly predictable
  from what satellites see, and LightGBM does not beat a linear model on it, so the linear
  model makes the solar map [`reports/model_choice.json`]. The model pulls unusual districts
  towards the national pattern.
- **In districts where the labels are off.** Twelve districts are 8 points or more off the
  census or DHS 2025 [`reports/outlier_districts.csv`]. In seven (e.g. **Nyaruguru**, −12.7 pp
  against the census but −2.8 pp against DHS; **Bugesera**, +17.3 vs +3.0), the model agrees with
  DHS and the census label is the odd one out, which points at the estimated solar/grid split.
  In four (Rulindo, Gakenke, Kamonyi, Muhanga) the model agrees with the census and DHS finds
  9-15 points more solar: change since 2022 the model cannot see. Only Ngororero is off against
  both. Treat all twelve with care.
- **Where nobody lives** the penetration layer is nodata (fewer than 5 people per pixel:
  national parks, lakes).
- **Places unlike any sector:** national parks, wetlands, refugee camps, new settlements built
  after 2022.
- **Places that changed since 2022:** grid extensions and solar campaigns after the census are
  not in the labels.

## 3. Blind spots in the inputs

- Night lights cannot see dim indoor solar lighting. That is why this layer exists, but it also
  means the model leans on proxies (wealth, remoteness, grid distance) rather than direct evidence.
- Inputs come from different years: census 2022, VIIRS 2022, WorldPop 2020, Meta RWI ~2021,
  Gridfinder 2020, travel time 2015.
- The Relative Wealth Index is itself a model estimate, with its own error, and we use the
  nearest point (~2.4 km apart).
- Gridfinder predicts where lines are from night lights and roads. It can miss new or
  low-voltage lines, or include lines that were never built.
- Population grids can misplace rural people, which shifts household counts in the
  underserved layer.
- **The national level comes from solar sales, with assumptions.** The map is calibrated to
  GOGLA's reported Rwanda kit sales still in use on census night: 18.4% of households
  [`reports/gogla_control_total.json`]. This is independent of the census labels, but rests on
  three things nobody measures: how long kits keep working (3 years assumed; 2-4 tested), how
  much of the market GOGLA affiliates report (all of it assumed; 80% tested), and how many kits
  one household owns (1 assumed; 1.25 tested). Across these 12 scenarios the share runs from
  11.5% to 28.7%. Three of the 16 sales figures are derived from GOGLA's rounded percentage
  changes, not published as numbers (H2 2021, H1 2022, 2023). Sales say nothing about where
  kits went: GOGLA keeps company and regional data private.
- The calibrated map counts any working kit, while the census label counts the *main* light;
  so the map sits about 4 points above census district shares by design.

## 4. Who it might misallocate capital toward or away from

- **Away from** the poorest households in sectors that look served on average.
- **Toward** areas where solar was sold but systems have since failed or been repossessed:
  they look served, so money may skip them when it should not, or flow to the wrong
  neighbours.
- **Away from or toward** areas the grid is about to reach. The model cannot see grid plans,
  so it may prioritise solar where the grid arrives next year, or the reverse.
- **Toward dense and large areas.** The underserved layer counts households, so populous
  pixels and large sectors (e.g. Rwimiyaga and Karangazi in Nyagatare) rank above remote ones
  with a higher unserved *share* but fewer people.
- **Toward or away from districts where the census solar estimate is off** (the seven "labels"
  outliers above). In Nyaruguru the census estimate is high and the map is lower; in Bugesera,
  Rutsiro and Burera the census estimate is low and the map is higher. Where they disagree, the
  map has DHS 2025 on its side, but neither is a field visit.
- **Away from** groups the census or population grids undercount: informal settlements,
  mobile and refugee populations.
- **Through the "who should serve them" routes.** The map calls a sector a grid job when at least
  half its homes use the grid or people live within 1 km of a line on average; otherwise its
  solar market counts as working when solar reaches the national share (13.9%). These are rules
  of thumb on sector averages. They rest on the estimated solar/grid split and on Gridfinder lines,
  which can be missing or wrong. They also ignore the National Electrification Plan, so a sector
  marked "solar not yet arrived" may already be due for the grid. Poor villages inside a "grid"
  sector can still be off the grid.

## 5. How to use it responsibly

- Use it to **shortlist** sectors for field verification (`reports/top_underserved_sectors.csv`),
  not to make final funding decisions.
- Combine it with local knowledge: REG/EDCL grid plans, company coverage, district officials.
- Prefer areas where the model and the census agree. Each sector card's "How sure are we"
  section flags the sectors where they don't, or where the district is off. Check each priority
  zone's drivers in the web map's details card before acting on it.
- Commercial use: the main layers are CC BY-NC 4.0 because the wealth index input is. The
  open layers in `outputs/open/` leave it out, are CC BY 4.0 and are just as accurate; use
  them for anything commercial, and for EAE.
- Re-run with newer survey data when available (EICV7, the next DHS, MTF, the census
  microdata), and add each new GOGLA sales round to `data/reference/gogla_rwa_sales.csv`.
