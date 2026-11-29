# Handing the layers to Energy Access Explorer (EAE)

The jury asked us to engage with the EAE maintainers and check that the layers load in EAE as
delivered. We cannot load data into EAE ourselves, so this page holds what the maintainers need
and a draft issue for a team member to post under their own GitHub account
(<https://github.com/energyaccessexplorer>; pick the repository the maintainers point to, or
ask on the OSEAS Discord first).

## What we deliver

| | Penetration | Underserved market |
| --- | --- | --- |
| Open file (**recommended**, CC BY 4.0) | `outputs/open/rwa_ogs_penetration_2022_1km_open.tif` | `outputs/open/rwa_ogs_underserved_2022_1km_open.tif` |
| File with the Meta wealth index (CC BY-NC 4.0) | `outputs/rwa_ogs_penetration_2022_1km.tif` | `outputs/rwa_ogs_underserved_2022_1km.tif` |
| Values | 0-1, float32 | 0-1, float32 |
| 1 means | highest predicted share of households using off-grid solar | most households with neither grid nor solar per pixel |
| Nodata | -9999 (outside Rwanda; pixels with < 5 people) | -9999 (outside Rwanda) |
| Grid | 30 arc-seconds (~1 km), EPSG:4326, 258 x 228 pixels | same |
| Format | Cloud-Optimised GeoTIFF, deflate | same |
| Metadata | `.yml` next to each file: source, year, method, validation, calibration, direction, licence | same |

The open and non-commercial files are practically the same map (pixel rank correlation 1.00
and 0.99), so EAE only needs the open pair.

## Our own checks before handing over

Run by `pytest` on every push (`tests/test_outputs.py`):

- [x] CRS is EPSG:4326, values are inside 0-1, nodata is set
- [x] a `.yml` metadata file exists with direction, year, method, labels, features, limitations
- [x] the licence in the metadata matches the inputs (BY-NC only when the wealth index is used)

Still to confirm with the maintainers (we could not find these written down):

- [ ] Does EAE take our 0-1 values as they are, or re-normalise each layer itself?
- [ ] Preferred CRS and resolution (EPSG:4326 at ~1 km, or EPSG:3857, or their own grid)?
- [ ] Is -9999 nodata fine, and should "nobody lives here" be nodata or 0?
- [ ] Which metadata fields and format they want (we have YAML; is there a template?)
- [ ] Does a "higher is better / worse" direction need to be set per layer, and how?
- [ ] Is Rwanda an active EAE country, and who reviews new datasets?
- [ ] Load test: the two open files appear in an EAE test instance and the colour scale reads the
      right way round.

## Draft issue

> **Title:** Proposed market-reality layers for Rwanda: off-grid solar penetration and
> underserved solar market (OSEAS 2026)
>
> Hello EAE team,
>
> We are Team Pillar from the OSEAS Hackathon 2026 ("Identifying solar markets based on sales
> data"). We built two 1 km layers for Rwanda that we would like to offer to EAE, and we would
> like to check they load correctly before anything else.
>
> - **Off-grid solar penetration (0-1)**: estimated share of households whose main light is
>   solar, trained on 2022 census labels (416 sectors), calibrated to the national total implied
>   by GOGLA solar kit sales, and checked against the Rwanda DHS 2025 survey by district
>   (r = 0.84).
> - **Underserved solar market (0-1)**: households with neither grid electricity nor solar per
>   pixel.
>
> Both are Cloud-Optimised GeoTIFFs in EPSG:4326 (30 arc-seconds), nodata -9999, licensed
> CC BY 4.0, with a YAML metadata file each (method, validation, limitations, direction).
> Code, data sources and a limitations statement:
> https://github.com/PAZZO123/oseas26-solar-markets-sales-data
> (files in `outputs/open/`, limitations in `LIMITATIONS.md`).
>
> Questions:
> 1. Which CRS, resolution and nodata convention should we deliver in?
> 2. Does EAE re-normalise layers, or use our 0-1 values directly?
> 3. Is there a metadata template we should follow?
> 4. Could someone help us load the two files into a test instance to check they display
>    the right way round?
>
> Thank you! Team Pillar: @PAZZO123, @irumvag, @Raissa12best, @Theogene120

Before posting: re-read it, make sure the repository link works and the files are on `main`,
and post it from your own account.
