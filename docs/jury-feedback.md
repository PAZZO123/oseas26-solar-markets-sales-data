# Response to the OSEAS 2026 jury feedback

The jury's feedback to Team Pillar, and what we did about each point. Status: **done** (in
the repository now), **started** (code ready, waiting on data or people), **to do**.

| # | Feedback | Status | Where |
| --- | --- | --- | --- |
| 1 | Upgrade the labels to DHS/MICS/MTF geo-clusters or census microdata; keep DHS 2025 for validation only | started | [below](#1-labels) |
| 2 | Bring in the GOGLA control total for an independent calibration | **done** | `python -m solar_markets.sales`, [README](../README.md#results-rwanda-2022-version-02) |
| 3 | Engage with the EAE maintainers; check the layers load in EAE | started | [`eae-handoff.md`](eae-handoff.md) |
| 4 | Resolve the licence question (CC BY-NC 4.0 because of the Meta RWI) | **done** | `outputs/open/`, CC BY 4.0 |
| 5 | Add a LICENSE file, list the team in the README, run the tests in CI | **done** | [`LICENSE`](../LICENSE), README, `.github/workflows/tests.yml` |
| 6 | Investigate outlier districts such as Nyaruguru; consider a simpler default model | **done** | `reports/outlier_districts.csv`, `reports/model_choice.json` |
| 7 | Prepare a short live demo and the key message | **done** (rehearsal to do) | [`demo-script.md`](demo-script.md) |
| J1 | "Data is a main risk. How to leverage data on solar sales or proxies" | **done** for national sales | [below](#jury-comments-solar-sales-data) |
| J2 | "Deviated from the main challenge: the idea was to use solar sales data" | **done** | [below](#jury-comments-solar-sales-data) |

## 1. Labels

**Why we have not switched yet.** We have both Rwanda DHS rounds with GPS clusters on our
machines (under `data/raw`, never committed):

- **DHS 2019-20** (500 clusters: 388 rural, 112 urban) only asks whether the household "has
  electricity" (`hv206`, 45% yes). It does not ask about solar, and the question does not say
  whether a solar home system counts. It cannot label solar penetration.
- **DHS 2025** (560 clusters) asks the main type of light with solar separate (`hv262`). It is
  the best label we have, and for exactly that reason we keep it **only for validation**, as
  the jury asked: nothing in the pipeline trains or calibrates on it.

**Plan, in order:**

1. **Census microdata (NISR PHC5 2022, catalogue 109).** Reports solar per household, so the
   estimated solar/grid split disappears. The code is ready (`labels.source: census`); we need
   a NISR microdata account. Owner: Patrick applies. The outlier analysis shows this is the
   step that matters most: in 7 of 12 outlier districts the census split, not the model, is
   what disagrees with DHS 2025.
2. **DHS cluster labels** (`labels.source: dhs`, not implemented yet): one label per cluster,
   features averaged over a 2 km (urban) / 5 km (rural) buffer to match DHS displacement, and
   blocked CV by district as now. For Rwanda this only becomes useful for solar with a round
   that asks solar separately and that we do not need for validation (the next DHS after
   2025), or with an MTF survey with locations (see 3). For other countries whose latest DHS
   asks `hv262`, it works directly.
3. **ESMAP Multi-Tier Framework, Rwanda.** Gives Tier 0-5 access. We will ask ESMAP whether
   cluster locations can be shared under a data agreement.
4. **DHS 2019-20 as a second check** of the measured part (electrified vs unserved), at
   cluster level, once step 2 exists.

## Jury comments: solar sales data

The challenge asks to integrate sales data. Sales (GOGLA) are national, semi-annual and
affiliate-reported, with company detail private, so they cannot say *where* solar is, only *how
much*. That is how we now use them:

- **`data/reference/gogla_rwa_sales.csv`**: every Rwanda sales figure we found in GOGLA's
  public reports, H1 2016 to 2024 (13 published, 3 derived from GOGLA's rounded % changes),
  each with its report and page.
- **`python -m solar_markets.sales`**: units sold in the product lifetime before census night
  = kits still working = **18.4% of households** (range 11.5-28.7% over 12 scenarios). This is
  the national control total the map is now calibrated to, so the level no longer comes from
  the census that also gives the labels.
- **Result**: the level gap against DHS 2025 drops from −6.7 to −2.1 points, with the district
  pattern unchanged (r = 0.84).

**Proxies and what is still missing.** Below the national level, the sales-like records we
could find are:

- **REG off-grid access** (Rwanda Energy Group): national share of households with off-grid
  electricity (19.7% in January 2022, used as a comparison). REG's website publishes total
  access per district (July 2025), but we did not find the off-grid share per district.
  Asking REG/EDCL for it per district (or per sector) is the best sub-national sales proxy
  in Rwanda.
- **RBF Window 5 (pro-poor solar subsidy, BRD/REF):** close to 235,000 solar home systems sold
  by December 2022 (GOGLA H2 2022 report). Subsidised units by district would show where the
  programme reached; we will ask BRD/EDCL whether a district table can be shared.
- **Company footprints** (PAYGo customer locations) are private. A company partner sharing
  aggregated sales by sector would be a direct sub-national validation.

Each of these would slot in as a check next to DHS 2025 (district level) without changing the
pipeline.

## What we cannot do ourselves

- Open an issue or pull request on the EAE repositories: the draft is ready in
  [`eae-handoff.md`](eae-handoff.md); a team member should post it under their own account.
- Load the layers in EAE: needs EAE's data tools or the maintainers' help.
- Rehearse the pitch: the script and timing are in [`demo-script.md`](demo-script.md).
