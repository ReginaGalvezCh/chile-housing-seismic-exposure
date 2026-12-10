# Chile Housing Seismic Exposure

A reproducible pilot for comparing published housing counts with estimated earthquake shaking in Chile's Metropolitan Region.

## Research question and scope

For a chosen pair of communes, how many homes in the 2024 census inventory would fall in areas where estimated intensity from the 2010 Maule earthquake reaches a stated threshold? How much of each commune's published inventory can be assigned an intensity?

This is a **counterfactual exposure scenario** combining 2010 shaking with a 2024 housing inventory. It does not describe damage observed in 2010, current seismic risk, or the safety of any individual building.

Version 0 makes one complete comparison between two communes. The real pair will be chosen after checking coverage. Maipú, Estación Central, and rural parts of Lampa are candidates, not a final selection. The runnable example uses **fictional** communes and a fixed demonstration threshold of **MMI ≥ 7.0**. There are no filters by construction material, dwelling type, or building height. Three stories is only an example for a possible later simulation, never a limit on the inventory. Separate marginal distributions are not treated as observed combinations.

## Run the synthetic example

Python 3.10 or later is required. There are no third-party dependencies.

```sh
python3 src/compare.py examples/units.csv examples/overlaps.csv examples/cells.csv
python3 -m unittest discover -s tests
```

| Fictional commune | Homes at MMI ≥ 7.0 / homes with assigned MMI | Share among assigned homes | Assigned homes / published homes |
|---|---:|---:|---:|
| Commune A | 100 / 150 | 66.7% | 150 / 170 (88.2%) |
| Commune B | 60 / 100 | 60.0% | 100 / 100 (100.0%) |

These invented values are not estimates for any real commune.

## Method and input contract

`examples/units.csv` holds a unique census unit ID, commune, and non-negative published housing count. `examples/cells.csv` holds a unique grid cell ID and MMI value; blank MMI means unavailable. `examples/overlaps.csv` holds the fraction of each unit's area intersected by each cell. Real fractions must be computed in a suitable equal-area projection. The example fractions are invented.

Each unit receives **one** valid cell: the cell with the largest overlap. Ties use the smallest cell ID. At least 99.9% of the unit's area must be covered by cells with valid MMI; otherwise its intensity remains unknown. This prevents double counting, but assumes homes are represented by the chosen cell and can hide variation across a large rural entity. The 99.9% cutoff is a pilot assumption to revisit with real geometries.

The exposure share uses **homes with assigned MMI** as its denominator. Coverage compares that denominator with **all homes in units with published counts**. Homes without assigned intensity remain in the published denominator. A published zero is distinct from unavailable count or intensity. The prototype rejects missing housing counts; a real-data adapter must follow the INE's disclosure and missing-value rules.

## Layout

```text
examples/       Clearly labeled synthetic inputs
src/compare.py  Validation, one-cell assignment, commune summary
tests/          Checks for multi-cell units and missing data
README.md       Scope, methods, sources, and gaps
```

## Source register

| Source | Intended use | Verification still needed |
|---|---|---|
| [INE, 2024 Census block and rural entity release](https://censo2024.ine.gob.cl/ine-publica-bases-de-datos-a-nivel-de-manzana-y-cartografia-del-censo-de-poblacion-y-vivienda-2024/) | Published housing counts, IDs, and geometry | Exact variable, disclosure codes, denominators, geometry quality, and local coverage |
| [USGS, 2010 Maule ShakeMap](https://earthquake.usgs.gov/earthquakes/eventpage/official20100227063411530_30/shakemap) | Estimated MMI grid | Grid file, product version, release time, resolution, extent, and redistribution terms |
| [MINVU, camp settlement register](https://www.minvu.gob.cl/catastro-campamentos-2022/) | Separate contextual layer | The page now presents a 2026 register and retains 2022 downloads; choose an edition and check coverage and terms |
| [INE, building permits and completion viewer](https://ine-chile.maps.arcgis.com/apps/webappviewer/index.html?id=2c09e6be8f2f49af922fcb7184ea0ecf) | Separate contextual layer | Dates, download access, completeness, and terms; permits are not the full housing stock |
| [RENADIC, Maipú V2 east-west record](https://terremotos.ing.uchile.cl/bajar/registro/1039) | Possible later archetype simulation | Header states 16,701 samples at 0.010 s. One station record cannot represent local shaking across all communes |

Camp settlements and building completions have different coverage from the census inventory. Their counts are not added to census housing counts. A later public map will use aggregated data only.

## Next steps for real data

1. Check the INE dictionary and cartography manual. Select a published housing count and document withheld, missing, and zero values.
2. Join counts and geometry from the same release by published unit ID. Audit duplicates, missing geometry, and commune totals.
3. Pin the USGS ShakeMap product by ID, version, timestamp, and checksum. Extract MMI and confirm spatial extent.
4. Reproject both inputs, calculate overlap fractions, and log units outside the grid or with invalid geometry.
5. Compare coverage for candidate communes, select one pair, and publish counts with explicit denominators and coverage. Check sensitivity to the largest-overlap assignment, especially for large rural entities.

Structural response of documented archetypes, potentially checked against OpenSees, is a separate phase. This repository does not assess individual properties.

## Licenses and attribution

Code is licensed under [MIT](LICENSE). Original documentation and synthetic example data are licensed under [CC BY-SA 4.0](LICENSE-DOCS.md). Copyright 2026 ReginaGalvezCh. No INE, USGS, MINVU, or RENADIC dataset is included.

[INE's general open-data terms](https://www.ine.gob.cl/terminos-de-uso-y-licencia-de-datos-abiertos) state CC BY-SA 4.0, require attribution and an indication of changes, and prohibit attempts to identify published records. Check terms attached to each specific download before including or redistributing real data. Derived analysis must identify its sources and must not imply endorsement by a data provider.
