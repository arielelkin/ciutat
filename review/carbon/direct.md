**Verdict: NEEDS WORK**

While the rebuild substantially improved provenance, elevation grading, and standalone checks, high-value defects remain across geometry, inter-model registration, LOD packaging, PBR consistency, and validation logic. In its current state, `ciutat.glb` will exhibit severe Z-fighting, visible geometric kinks, alpha-sorting artifacts, and unoptimized draw/triangle budgets in OpenCities or any real-time WebGL viewer.

---

### 1. Certain Defects (Verified in Code, JSON Outputs & Renders)

#### A. Site Grading & Inter-Model Registration (`levels.py`, `site_build.py`, `assemble.py`)
1. **Inverted "Bat-Wing" Cusps on Western Arcade (`levels.py:calibrate`, `site_build.py`, `site_arcade.png`)**:
   - **Evidence**: `Arch` vertices follow `z = 0.25 + 7.05 * sin(πj/14)^0.82`. In `levels.calibrate()`, vertices with `z <= 4.01` receive **zero** vertical shift, whereas `z > 4.01` shifts by `dz * (z - 0.25) / 6.75`. West of `x = -208` (`dz = -2.25 m`), station `j = 2` stays at `z = 3.81 m` while higher station `j = 3` (`5.04 m`) drops to `3.44 m`—**37 cm below `j = 2`**—producing the jagged cusps visible on every arch haunch in `site_arcade.png`.
   - **Fix**: Apply continuous proportional vertical scaling from `z = 0.25` to `8.5` (`dz * (z - 0.25) / 8.25`) across all `z > 0.25` arch/wall vertices, and add diagonal CDT breaklines where `top_level(x, y)` is bilinear (`x ∈ [-208, -160], y ∈ [-134, -125.5]`).
   - **Test**: Assert strict monotonicity of `z(j)` on each half-arch (`j = 0..7` and `14..7`) in `site_check.py`.

2. **Massive Inter-Model Coplanar Z-Fighting & Floating Piers (`assemble.py`, `agora.py`, `umbracle.py`, `assut.py`, `palau.py`)**:
   - **Evidence**:
     - `agora.glb` is placed at `Z = +0.25 m`; its sealed bottom cap (`agora.py` local `z = 0`) sits at exact `World Z = +0.250 m` across ~4,500 m², coplanar with `site.glb`’s uncut `Limestone` (`Z = +0.250 m`).
     - `umbracle.glb` (`Z = +7.25 m`) scales `cut_deck` `low = -8.25` to `-7.00`, placing ~15,000 m² of bottom faces at exact `World Z = +0.250 m` (coplanar with `site.glb` `Limestone`) and vertical perimeter walls at `X = -74.52`, `X = 285.48`, `Y = -125.50` coplanar with `site.glb` `Street` walls.
     - `palau.glb` (`slab(0, 0.80, 62, 34)`) places a 6,600 m² bottom face at `Z = 0.000 m` (coplanar with `Basin` water) while intersecting `site.glb`’s `+0.25 m` island; `museu.glb` (`Z = 0`) buries lower boxes/supports (`Z` down to `-0.913 m` in `bounds.json`) beneath `site.glb`’s `+0.25 m` plaza.
     - `assut.py` (`rod(concrete, pt(6*s, y, .13), ...)`) starts all 10 approach piers at `Z = +0.13 m` and the pylon foot at `+0.08 m`. At `y = 250` over the northern pond (`Basin w1103649044`, `Z = 0.00 m`), both piers **float 13 cm above the water**.
   - **Fix**: Remove unseen bottom caps on `agora`, `umbracle`, `palau`, and `museu`; cut building footprints out of `site.glb` or offset skirts cleanly below `-0.15 m`; extend `assut` piers/footing to `Z = -0.20 m`.
   - **Test**: Run the 2 cm coplanar triangle-overlap sweep on the *assembled* `ciutat.glb` (including vertical/sloped planes across different objects) and assert zero overlaps; raycast downward from every bridge/pier base to confirm solid/basin penetration (`z_min <= z_surface`).

3. **Museu North Terrace 7 m Cliff & Basin Overhang (`museu.py`, `north.png`, `plan.png` vs Aerial)**:
   - **Evidence**: `museu.py` builds a `+7.00 m` northern promenade extending to `World X = 89.94..329.94, Y = 111.72`. In `north.png` and `plan.png`, its notched corners cantilever directly over `site.glb`’s `Z = 0.00 m` U-shaped northern basins (`w143071959`) and terminate in an inaccessible 6.75 m cliff with zero stairs/ramps, whereas the orthoimage shows the U-shaped water channel framing the outside of the terrace without a 7 m drop shadow.
   - **Fix**: Trim the northern terrace (`±120` width / `+58` depth) to stay inside the OSM basin inner coping and reconcile the northern grade/access transition with `site.glb`.
   - **Test**: Assert zero vertical ray hits from `museu` above `site.glb` `Reflecting basins` ways, and verify walkable stair/ramp continuity.

#### B. Landmark Geometry vs Aerial & Photographic References
4. **L’Hemisfèric Gaps, Fork Profile, Dome Base & Roof Material (`hemisferic.py`, `preview.png`, `review/fork.png` vs Ref Photos & Aerial)**:
   - **Evidence**:
     - `Upper glazing` and `Clerestory reveal` span `x ∈ [-36, +36]` (`72 m`) while `Raised shutter` spans `[-40, +40]` (`80 m`), leaving a stark 4 m vertical hole beside every fork (`review/fork.png`).
     - `Fork` drops nearly vertically (`x ≈ 35.1–40.0 m`) with a bulge at `z ≈ 9 m` instead of raking diagonally along the arch toward the tip (`Image 13`, top).
     - `Planetarium` stops at its equator (`z = 0.97 m`, `r = 16.0 m`) atop a wider stepped plinth (`r = 16.65 m`) rather than curving inward into the sunken moat (`Image 13`, middle/bottom).
     - `Roof` uses matte white `Porcelain` (`metallic = 0`), contradicting the brushed metallic grey shell in both ground and aerial imagery.
   - **Fix**: Extend upper glazing/clerestory louvers into the fork cheek; rake the fork leg longitudinally to the tip; extend the sphere below `z = 0.97 m` (`j < 0`) inside an annular recess; assign brushed aluminium PBR (`Base Color ~(0.62, 0.65, 0.68)`, `Metallic ~0.75`, `Roughness ~0.32`) to `Roof`.
   - **Test**: Raycast laterally through `|x| ∈ [36, 39.5]` in the clerestory band to confirm closure.

5. **Palau, Àgora, Assut & Montolivet Plan Discrepancies (`palau.py`, `agora.py`, `assut.py`, `site_build.py` vs Aerials)**:
   - **Evidence**:
     - **Palau**: At `x = 0`, `Ceramic shell` closes to `y = ±22.9 m` over `Garden` (`y ≈ 30 m`), hiding the planted roof crescent clearly visible from nadir in the Palau orthoimage (`plan.png` vs Aerial). The eastern `feather` tip (`x = +88.4 m`) barely clears the shells (`+86.0 m`), understating its eastern cantilever. Two circular pool islands west of Montolivet visible in the aerial are omitted.
     - **Àgora**: `agora.py` stops all exterior ribs and glazed roof bays at `|y| = 40 m` (`abs(j) <= 20`), bridging the remaining 11.7 m to each tip (`±51.72 m`) with unribbed flat facets and exaggerated V-notched ears (`agora-preview.png` vs Aerial). South of Àgora, `site_build.py` (`440<x<500 and -62<y<-45`) wraps plaza trees in `r = 2.52 m` pool discs, causing the SW disc to collide across the basin coping (`plan.png`, `ciutat.png`).
     - **Assut & Montolivet Approaches**: `assut.py` ends at `y = 0` in a blunt 39.2 m wall overhanging `site.glb`’s two narrow Y-prongs (`ciutat.png`), omitting the circular roundabout and flared carriageways seen in the aerial; `assut` also places asphalt to within `0.72 m` of the outer rail instead of outer pedestrian walkways. On Montolivet (`site_west.png`), through-lanes cut straight across the roundabout island instead of circulating over the east–west underpass.
   - **Fix**: Widen Palau’s upper shell opening (`cut(z)`) to expose `Garden` from nadir and recalibrate the `feather` eastern arc; carry Àgora’s structural ribs into the end zones and filter `island` discs strictly `inside()` pool polygons; model proper circular roundabouts at both bridge southern approaches.
   - **Test**: Nadir raycast over Palau `Garden` (`|y| ∈ [25, 32]`) hits `Garden`/`Olive` across `>= 50%` of the crescent; assert 100% of `island` disc vertices lie strictly inside a basin polygon.

#### C. LOD, Performance, Shading & Validation Bugs
6. **Broken `hemisferic-distant.glb` & Skewed Triangle Budget (`hemisferic.py`, `umbracle.py`, `museu.py`, `bounds.json`)**:
   - **Evidence**: `hemisferic-distant.glb` exports *before* material merging (`join()`) and without simplifying `Planetarium`/`Roof`/`Raised shutter` or applying `Dome footing`’s `(16.65, 16.65, 1)` scale—yielding ~24 separate nodes (3× *more* draw calls than detailed `hemisferic.glb`!) and non-unit node scales, while `umbracle-check.py` never tests it. Meanwhile, `ciutat.glb` has **657,280 triangles**, 56.5% in `umbracle` (233.7k) and `hemisferic` (137.9k), bloated by thousands of unseen internal cylinder end-caps (`tube`/`beam`/`rod`/`bar`).
   - **Fix**: Decimate curved grids/spheres in `hemisferic-distant`, apply transforms, merge by material before export, strip internal end-caps on segmented tubes, and add `museu-distant.glb` / `palau-distant.glb` so full-campus distant views stay under ~120k triangles.
   - **Test**: Assert `hemisferic-distant.glb` has `<= 8` meshes, unit node scales, and `< 25%` of `hemisferic.glb` triangles in `umbracle-check.py`.

7. **Normal/Shading Artifacts, Glass Inconsistency & Low-Sample Renders**:
   - **Evidence**: `palau.py` applies `SOLIDIFY` to `use_smooth=True` grids without sharp edges, averaging normals across 90° shell/apron rims (`palau-preview.png`); `hemisferic.py` joins 96 smooth triangles at a single dome pole (`preview.png` blotches); `agora.py`, `assut.py`, and `museu.py` export curved glazing/pylons completely flat-shaded (`agora-preview.png`). `palau` and `agora` glass are 100% opaque (`alpha = 1.0`), while `museu` and `hemisferic` merge multi-layer transparent walls into giant `alphaMode: "BLEND"` meshes that will mis-sort in WebGL. Preview renders at 3–8 Cycles samples (`site_check.py`, `agora.py`, `umbracle.py`) show heavy denoiser smearing.
   - **Fix**: Enable auto-smooth / split normals by angle (~35°) before GLB export; standardize glass PBR (either opaque reflective architectural glass with consistent tint for map use, or split single-layer `BLEND` shells from opaque backing); render previews at `>= 32` samples.
   - **Test**: Inspect exported GLB `NORMAL` accessors to confirm split normals on 90° edges and consistent `alphaMode` across all landmark glazing.

8. **Validation Suite Blind Spots & `compare.py` Datum Bug (`compare.py`, `integrity.py`, `site_check.py`, `verify.py`)**:
   - **Evidence**:
     - `compare.py` compares IGN `campus.tif` (`mdsn_e025`, normalized building height *above local ground*) directly against `p.z` (height *above pool zero*), omitting Umbracle’s `+7.25 m` podium (`max_grid_m: 19` vs `max_model: 25.2` in `comparison.json`).
     - `integrity.py` hardcodes world `(-4..4, -4..4)` in `test()`, so roof-hole detection only tests Hemisfèric; full-footprint ground slabs allow deleting 99% of the other five roofs while passing `coverage >= 0.98`.
     - `site_check.py` skips all sloped triangles (`19,577` of `32,406` excluded); `verify.py` checks `ciutat.glb` against `assemble.py`’s post-processed `bounds.json` instead of standalone GLBs; `README.md` omits `site_preview.py`.
   - **Fix**: Subtract local podium/ground Z when comparing against normalized `mdsn_e025` (and mask non-building bridge cells); center roof-height sampling per landmark centroid (`z >= 0.4 * H_max`); compare `ciutat.glb` directly against standalone GLBs.
   - **Test**: Inject a synthetic central roof deletion on all five buildings in `integrity.py` and assert all five fail.

---

### 2. Speculative / Needs External Verification
- **Palau Published 75 m vs 65.7 m Datum (`palau.md`)**: Likely measures from lower basement/service foundation (~`-9.3 m`) rather than pool zero, but requires as-built section verification before altering the 65.7 m visible height.
- **OpenCities Base-Map Alignment**: Local equirectangular scaling (`86,072` / `111,024 m/deg` at `130.56°`) can drift ~0.2–0.5 m at complex extremities (`±500 m`) relative to EPSG:25830 / Web Mercator; verify against target engine projection.
