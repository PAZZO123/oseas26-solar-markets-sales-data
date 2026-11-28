# Live demo and key message (5 minutes)

For the pitch. Open the published map before you start
(<https://pazzo123.github.io/oseas26-solar-markets-sales-data/map.html>) and keep a second tab
on `LIMITATIONS.md`. Practise once with a timer; if the internet fails, open `docs/map.html`
from the laptop.

## The key message (say it first and last)

> Satellites cannot tell a village lit by solar from a dark one. We use **solar sales** to set
> *how much* solar Rwanda has, and the **census plus satellite clues** to estimate *where* it
> is. The map shortlists sectors for a field check; it does not make funding decisions.

## Timing

| Time | Show | Say |
| --- | --- | --- |
| 0:00-0:30 | Map opens on *Underserved market* | The key message above. |
| 0:30-1:15 | About this map | GOGLA's reported kits still working on census day = 18.4% of homes. That sets the level; the census sets the pattern. Against the independent DHS 2025 survey: same district pattern (r = 0.84), level gap down from −6.7 to −2.1 points. |
| 1:15-2:15 | *Who should serve them* layer, then the priority list ranked by share, route "solar not yet arrived" | Each sector goes to the grid company, to solar companies already selling there, or to funders where the market has not arrived. Download the list as CSV for field teams. |
| 2:15-3:15 | Click Nyaruguru, then Bugesera | Honest weak spots: the model is 13-17 points off the census here, but only 3 off DHS 2025. The census solar/grid split is estimated, and here it is wrong. That is why our next step is the census microdata. |
| 3:15-4:00 | Downloads section | Two EAE-ready GeoTIFF layers with metadata. The open version drops the Meta wealth index: CC BY 4.0, just as accurate. |
| 4:00-4:40 | `LIMITATIONS.md` | What it cannot see: inside a sector, broken systems, grid plans. Who it could misallocate toward: large dense sectors, districts with bad labels. |
| 4:40-5:00 | Back to the map | Repeat the key message. |

## What the model can and cannot support

**Can:** rank sectors for field verification; show where solar is likely below or above the
national level; give EAE two 0-1 layers with documented method and accuracy.

**Cannot:** say how many systems a company sold in a sector (sales are national only); see
broken or repossessed systems; replace a field visit; predict where the grid goes next.

## Likely questions

- *Why not use sales data per region?* GOGLA keeps company and regional data private
  (three-data-point rule). We use what is public and list the sub-national records we are
  asking for in `docs/jury-feedback.md`.
- *Why linear, not LightGBM?* In districts the model has not seen (blocked CV), LightGBM is not
  better for solar share (R² 0.21 vs 0.23), so we keep the simpler, more transparent model.
- *How sure is the 18.4%?* Range 11.5-28.7% depending on product lifetime and market coverage;
  it sits between the census (13.9%) and REG's off-grid access (19.7%).
- *Why not train on DHS 2025?* It is our only independent check; using it for training would
  leave us nothing to validate against.
