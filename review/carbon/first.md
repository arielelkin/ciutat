### Verdict: **NEEDS WORK**

Prior fixes (`REVIEW.md`)f resolved Montolivet’s missing soffit, museum balcony stair blockages, horizontal self-overlaps inside `site.glb`, Palau portal ovalization, dome emission, and GLB copyright metadata. However, an adversarial audit of the generators, JSON outputs, validation scripts, and renders against the PNOA aerials and reference photographs reveals critical inter-model collisions, architectural datum/proportion errors, broken distant LOD batching, and validation blind spots that prevent clean visualization or OpenCities integration.

---

### 1. Certain Defects (Verified by Code, Metrics, and Renders)

#### A. Assembly, Registration & Inter-Model Collisions
1. **17,000 m² Coplanar Z-Fighting & Sealed Umbracle Stairwells (`site_build.py`, `umbracle.py`, `assemble.py`)**
   - **Evidence**: `site_build.py:134–135` builds a solid `Street` block spanning `X ∈ [-74.52, 285.48]`, `Y ∈ [-125.5, -78.3]` calibrated to `Z = +7.25 m`. `assemble.py:12` places `umbracle.glb` at `(105.48, -107.13, 7.25)`, putting `cut_deck` (`umbracle.py:57–58`, identical XY footprint, `z_local = 0`) on the **exact same `Z = 7.25 m` plane**. `site.glb` paves straight over both `R = 8 m` helical stairwell openings (visible in `umbracle-preview.png` but paved shut with blotchy coplanar shading in `ciutat.png` and `north.png`), while `Street`’s vertical wall at `Y = -78.3` slices through all 74 northern Umbracle buttress arches (`Y` to `-73.13`) and hides the recessed `Y = -86.05` garage wall.
   - **Correction**: Subtract the Umbracle podium footprint (`[-74.52, 285.48] × [-125.5, -78.3]`) from `Street` in `site_build.py` so `umbracle.glb` owns its deck, stairwell voids, and north arcade uninterrupted.
2. **Àgora Base-Cap Coplanarity (`agora.py:113–116`, `assemble.py:13`)**
   - **Evidence**: `agora.py` seals `z_local = 0` (`Dark bronze`); `assemble.py` places `agora` at `Z = +0.25 m`, making ~5,000 m² coplanar with `site.glb`’s `Z = +0.25 m` `Limestone` terrace. Also, `site.md` omits Àgora’s Z placement while `agora.md` assumes `Z = 0` plaza origin.
   - **Correction**: Drop the bottom seal cap to `z_local = -0.10` (matching the `-0.115 m` sill bar) or omit internal ground caps, and document `Z = +0.25 m` in `site.md`/`agora.md`.
3. **Museu Forecourt & Eastern Staircase Drowning in Pool (`museu.py:183`, `site_parse.py`, `site_build.py`)**
   - **Evidence**: `site_parse.py:16` parses museum forecourt/stair way `1103649055` into `site.json`, but `site_build.py` never uses it. Placed at `(209.94, 53.72, 0)`, the Museu’s south entrance arches (`Y = +21.55`) open directly into deep water with zero apron, the west stair foot (`Z = 0`) sinks 25 cm below the `Z = +0.25 m` causeway, and the east stair (`X = 305.44, Y = +2.72 → -42.28`) plunges into open cyan water 25 m short of the southern promenade (`ciutat.png`, `plan.png` vs PNOA aerial).
   - **Correction**: Partition `w1103649055` and the eastern stair causeway (`X ≈ 298–320, Y = -67..+22`) as `Limestone` paving at `Z = +0.25 m` in `site_build.py`, and terminate both stair flights cleanly at `Z = +0.25 m`.

#### B. Landmark & Site Architectural Geometry
4. **L’Hemisfèric Planetarium Sphere 5.5 m Too High & Nose Slit (`hemisferic.py:79–95, 134–148`)**
   - **Evidence**: `hemisphere()` places the `R = 16 m` sphere base at `Z = +0.97 m`, pushing its crown to `16.97 m` (~69% of roof height in `preview.png`). Reference photos show the 32 m sphere’s equator sits ~4.5 m below pool level in a sunken bowl, capping near ~11.5–12 m (<50% of arch height) with ribbed meridian bands and an inclined visor. Additionally, `Upper glazing` stops at `|x| = 36 m` while `Roof` runs to `±49.99 m`, leaving an unglazed sky slit and a faceted 6-station `Saddle` box protruding above the smooth shell nose.
   - **Correction**: Lower sphere centre to `Z ≈ -4.5 m`, clip below deck/bowl ring, add meridian ribs, and loft `Saddle` smoothly along `shell(x, s*angle)` to close the `|x| = 36..50 m` reveal.
5. **Pont de l’Assut de l’Or Floating Piers, Solid Deck & Hardcoded Frame (`assut.py:21–24, 45, 60–72`)**
   - **Evidence**: All 10 approach piers start at `Z = +0.13 m` (`line 60`) and the pylon pedestal starts at `Z = +0.08 m` (`line 72`), floating above `Z = 0.0 m` water (`assut-preview.png`). `line 45` extrudes one solid `39.2 m` deck penetrated by the pylon instead of twin carriageways split around a central pylon/stay slot (aerial image). `line 62` blocks `y = 0` and `y = 345` with full-width walls, `panel(1)` blunt-caps the crown without the needle spire, and `P0`/`north` are hardcoded instead of derived from `site.json` (`738978514`). Similarly, `umbracle.py:150` hardcodes OSM garden polygons instead of reading `site.json`.
   - **Correction**: Extend all pier/pylon footings to `Z ≤ -0.2 m`, split the central median slot around pylon/stays, taper the upper 20 m into a circular spire, and compute frame vectors from `site.json`.
6. **Western/Southern Roundabouts & Montolivet Artifacts (`site_build.py:105–203`, `levels.py:13–21`)**
   - **Evidence**: Compared to both aerials, `site_west.png` and `plan.png` show: (a) Montolivet’s two carriageways (`14309848`, `14362238`) slashing straight through the western roundabout island; (b) two disconnected asphalt stubs (`(-178,-139)..(-162,-141)` and `(-169,-117)..(-157,-121)`) floating in paving and 3-row transverse-looking lane dashes (`lines 158–164`) spilling onto sidewalks while leaving two carriageways unmarked; (c) an open water chasm down Montolivet’s median (solid in aerial), floating T-shaped abutment cantilevers at `y = 133`, and V-piers straddling the canal edge (`site_arcade.png`); (d) complete omission of the major southern Assut roundabout (`plan.png` right), replaced by angular Y-strips, a 4.75 m unguarded cliff at the east wedge, and an unkerbed 26.5% grade (`2.25 m` over `8.5 m`, `y = -125.5..-134`).
   - **Correction**: Trim bridge carriageways at roundabout yield rings, model both roundabouts as annular carriageways, close Montolivet’s median and northern cut, delete orphan road stubs, and add retaining walls/ramps at grade breaks.
7. **L’Àgora Inverted `Crown` Normals & Origami End Hoods (`agora.py:90–111`)**
   - **Evidence**: `face(white, ...)` (`line 92`) swaps `(p, q)` for `j < 0` without `[::s]`, inverting triangle winding/normals on 40 of 80 `Crown` trims (`(s=1, j>=0)` and `(s=-1, j<0)`) alongside 240 open edges. Beyond `|y| = 40 m`, radial ribs stop for flat origami triangles (`agora-preview.png`) and an opaque `night` spine (`p[6]..p[7]`), contradicting the aerial’s ribbed tips and cross-ribbed axial skylight.
   - **Correction**: Apply consistent outward winding (`[::s]` without `u,v` reversal) and solidify trims; continue ribs toward `±L` and glaze the central crown slot under transverse arches.
8. **Palau Sub-Base Rods & Missing Axial Bridge Connection (`palau.py:97–98`, `bounds.json`)**
   - **Evidence**: Feather tie rods drop to `Z = -1.389 m` (`X_world = -349.5 m`), colliding with `site.glb`’s western terrace/wall rather than landing on a dedicated western pedestal basin (western aerial), and the eastern axial walkway stops short of the `+7.0 m` entrance mirador.
   - **Correction**: Clip/anchor feather supports onto a modelled western pier pedestal at `Z ≥ 0.25 m` and bridge the eastern axial approach to the entrance apron.

#### C. GLB Engineering, Performance, Materials & Validation
9. **Broken `hemisferic-distant.glb` & Unwelded/Uncapped Meshes (`hemisferic.py:171–186`, `agora.py`, `museu.py`, `umbracle.py`)**
   - **Evidence**: `hemisferic-distant.glb` exports *before* material merging (`lines 179–185`), producing **22 unbatched draw calls** (nearly 3× `hemisferic.glb`’s 8), unapplied cylinder scale on `Dome footing`, and full-resolution `Roof`/`Planetarium`/`Raised shutter`/`Fork` grids. `hemisferic.glb` itself uses 137,892 triangles—mostly microscopic tubes and thousands of hidden internal tube end-caps (present across all six generators). `face()`/`poly()` in `agora.py`, `museu.py`, and `umbracle.py` duplicate vertices per polygon without welding or explicit triangulation of non-planar quads, causing 4× vertex bloat, visibly faceted `Àgora` shells, and ineffective `use_smooth`. None of the 10 GLBs export `TEXCOORD_0` UVs.
   - **Correction**: Decimate curved grids and batch by material *before* exporting `hemisferic-distant.glb`; add distant LODs for `museu` and `palau`; omit hidden interior tube caps; weld shared shell vertices and triangulate non-planar quads deterministically; generate box/cylindrical `TEXCOORD_0` UVs.
10. **Inconsistent Glazing Alpha & Low-Sample Render Artifacts**
    - **Evidence**: `hemisferic` (`alpha=0.21/0.48`) and `museu` (`alpha=0.69`) join double-layer building glass into single `BLENDED` primitives (causing back-to-front alpha-sorting artifacts in real-time GLB viewers), whereas `agora` and `palau` use opaque metallic glass (`alpha=1.0`). Renders use 3–10 Cycles samples (`museu.py` omits denoising, leaving visible arcade noise) under flat uniform world backgrounds.
    - **Correction**: Standardize on opaque tinted low-roughness PBR glazing (or separate inner/outer primitives if blended), enable denoising at ≥32 samples, and light previews with a procedural sky texture.
11. **Validation & Survey-Comparison Defects (`integrity.py`, `compare.py`, `site_check.py`, `umbracle-check.py`)**
    - **Evidence**: `integrity.py:42` hardcodes `range(-4,5,2)` around world `(0,0)` for all landmarks and only tests shift/hole on `hemisferic`. Neither `integrity.py` nor `site_check.py` tests cross-object/cross-landmark coplanar overlaps or sloped surfaces in `ciutat.glb`. `umbracle-check.py` omits `hemisferic-distant.glb`. `compare.py:34` compares pool-referenced `p.z` (`25.2 m`) directly against terrain-normalized `mdsn_e025` (`19 m` above the `+7.25 m` podium), creating a systematic ~7 m datum bias in `comparison.json["campus"]["umbracle"]`. Also, `README.md` omits `site_preview.py` from its rebuild script.

---

### 2. Speculative / Unverified Items (Require External Data or Engine Testing)
- **Pools East of Museu (`site_parse.py` vs Aerial)**: The aerial shows dry paving/event space between the Museu and Assut bridge where `site.glb` places OSM basins (`1293589420/21`); this likely reflects capture-date differences rather than a parser bug, pending target-epoch confirmation for OpenCities.
- **Palau 75 m vs 65.7 m & OpenCities Frame Budget**: Resolving CACSA’s 75 m figure requires municipal/engineering basement datum drawings; runtime frame times and LOD switching distances require live OpenCities profiling.

---

### 3. Actionable Test Criteria for Pass
1. **Cross-Model Overlap Gate**: Extend `site_check.py` to scan **assembled `ciutat.glb`** across all mesh pairs (including sloped triangles with normal dot `> 0.999` within `2 cm` plane distance); require **0** positive-area overlaps.
2. **Navigable Void Gate**: Cast vertical rays at both Umbracle stairwell rings (`(105.48 ± 167.55, -94.08)`), asserting hits descend cleanly below `Z = +7.0 m` in `ciutat.glb`, and verify paved `Z = +0.25 m` support beneath both Museu stair feet.
3. **Per-Landmark Registration & Normal Gate**: Fix `integrity.py` to sample roof-crest rays around each landmark’s centroid, reject `5 m` XY shifts and `3°` yaw perturbations for all six landmarks, and assert consistent outward normals (`0` inverted crown/shell faces).
4. **LOD & Spec Gate**: Assert `hemisferic-distant.glb` has `≤ 8` meshes and `< 25%` of `hemisferic.glb`’s triangles, all pier/support bases reach `Z ≤ 0.0 m` (or underlying terrain), and `compare.py` subtracts local podium elevation when evaluating `mdsn_e025`.
