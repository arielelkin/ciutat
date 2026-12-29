# Adversarial review: Ciutat de les Arts i les Ciències

I ran nothing. Findings come from the supplied code, statistics and images. "Certain" means it follows from the code or statistics.

**Verdict:** Plan registration and overall massing are good. Fix findings 1-4 before calling this accurate. The current verification cannot detect any of them.

## High priority

### 1. Pont de Montolivet has no underside, and its piers do not reach the deck
**Certain. Severity: high from promenade level.**

- **Evidence:** In `site_build.py`, the deck is `top(...,8.5)` plus `side(...,7.3,8.5)`, with no bottom face. Pier axes end at z = 7.4. Allowing for the tilted 1.7 m end ring, the highest pier vertex is about 8.2 m, still about 0.3 m below the deck sheet. The pier tubes are also uncapped. From below, the deck is an open tray with hollow pier heads inside it.
- **Fix:** Add a soffit at z = 7.3, extend the piers slightly into it and cap them.
- **Verify:** Render from about (-110, 0, 2) looking up. Raycast upward from each pier head and expect immediate contact.

### 2. The +8.5 m street and podium level is probably too high
**The bias is certain. Its cause and size are uncertain. Severity: high, since it affects the site, Umbracle and both bridges.**

- **Evidence:** `comparison.json` gives a site median of **+3.5 m** (campus) and **+2.52 m** (surface). In both cases signed and absolute medians are equal, so the error is predominantly one-directional. Assut is +3.52 m on the surface grid. Umbracle peaks at 26.4 m against a 23 m grid maximum.
- **Caveats:** Hémisfèric (+2.36 m) and Museu (+1.13 m) suggest the assumed 5 m baseline explains part of this. Trees, thin arches and the 5 m cutoff also affect the numbers. Do not simply subtract 3 m.
- **Documentation gap:** The README discusses the Àgora and Palau discrepancies but not this one.
- **Fix:** Sample open road, podium, promenade and bridge-deck patches separately against a terrain or surface grid with a known datum. Then define one shared street-level constant. It is currently spread across `site_build.py`, `assemble.py` and `assut.py`.
- **Verify:** Report residuals by surface type, using hard surfaces away from edges and trees.

### 3. The site south of the Palau does not match the aerial
**Mismatch certain, exact levels uncertain. Severity: high visually.**

- **Evidence:** `research/pal.jpg` shows a broad paved esplanade, a repeating arcade edge curving past the Palau, and a major road. `plan.png` and `ciutat.png` show low lawn there. The raised street block stops near x = -146 in an exposed wall roughly 8 m high.
- **Cause:** The `Street` polygon starts at x = -146, and Umbracle's arcade covers only its own 360 m podium.
- **Fix:** Extend the raised paving and arcade west along the curved edge, or crop the scene deliberately there. "Illustrative surroundings" does not excuse a false level change beside a landmark.
- **Verify:** Overlay the plan on the PNOA image at ground-level control points, then check a southwest oblique render.

### 4. The Museu's south stairs are blocked at the top
**Certain. Severity: medium-high.**

- **Evidence:** In `museu.py`, `box(0,y,17.4,200,.22,1)` at y = -50.9 creates a continuous 1 m parapet. The balustrade loop adds rails from x = -100 to +100 on the same line. The stairs start at y = -51 and occupy |x| = 91.15-99.85, so both flights end at a barrier.
- **Fix:** Stop the parapet, posts and rails at about |x| = 91 on the southern edge.
- **Verify:** Cast a horizontal ray along y through each stair head at 0.5 m above the landing. It should be clear.

## Medium priority

### 5. Coplanar roads and paths cause visible black patches
**Overlaps certain. They are the very likely cause of the patches.**

- **Evidence:** `plan.png` has black patches near pixels (513,485) and (1007,495), with small ones at path crossings. One is also visible in `north.png` near (845,228). Several overlapping road strips share z = 8.52, and all mapped paths share z = 0.26.
- **Related near-coincident surfaces:**
  - `Assut landing` at 8.499 against `Street` at 8.5.
  - The Palau base top at about 0.258 against paving at 0.25 and paths at 0.26.
- **Fix:** Union overlapping strips by material and cut lower surfaces beneath upper ones. Tiny z offsets are a weaker fix because they can still flicker at city distances.
- **Verify:** Detect overlapping horizontal triangles less than 2 cm apart, then re-render the plan.

### 6. The Palau feather looks too open
**Probable. Severity: medium-high visually.**

- **Evidence:** `pal.jpg` shows a mostly continuous feather with narrow rows of small slots. `plan.png` shows broad ladder-like voids. In `palau.py`, openings span 0.145-0.538 of each half-width, almost 6 m per side at the centre. Slats fill only 16.5% of each central interval.
- **Fix:** Narrow the slot band and increase the solid fraction, using the aerial and a close oblique photo.
- **Verify:** Compare matched top views for slot-band width and solid-to-void ratio.

### 7. Palau height calibration distorts the lower geometry
**Certain. Severity: low-medium.**

- **Evidence:** The final vertex remap scales z by about 0.50 below 14.1 m, 1.0 up to 22.8 m, and about 0.95 above. The `Portal` discs are therefore flattened to about half height. The shell's lower edge also gains a slope break near |x| = 21 m, so the finished shell no longer strictly follows the circular construction cited in `palau.md`.
- **Fix:** Apply calibrated levels to the input parameters before generating shells and circular details.
- **Verify:** Check portal aspect ratios and plot the lower-edge slope for discontinuities.

The 65.7 m versus 75 m height conflict is disclosed. I would not change it without a resolved datum.

### 8. L'Hemisfèric's end supports differ from the references
**Difference certain, exact dimensions uncertain. Severity: medium.**

- **Evidence:** The first photo in `refs.jpg` shows a broad, smooth white fork joining the leg and roof edge. `preview.png` shows round posts with blunt tops at the roof edge and loose-looking capsules on the deck. These come from the `Leg`, `Heel` and `Bearing` tubes.
- **Fix:** Replace the leg and saddle junction with one tapered, flattened fork. Remove or embed the capsules.
- **Verify:** Match the camera of the first reference photo and compare silhouettes.

### 9. The checks can pass with major geometry errors
**Certain. Severity: medium.**

- **`verify.py`** proves export consistency against `bounds.json`, which comes from the same assembly. It does not test contact, intersections, open soffits or real dimensions.
- **`compare.py`** discards ray misses and any pair where either height is below 5 m. Missing roofs, excess footprint and large low-side errors can disappear from the statistics. Assut's absence from the campus results is also unexplained.
- **Fix:** Report grid-only, model-only and matched cells per landmark, plus signed percentiles. Add targeted contact and coplanarity checks.
- **Verify:** Delete a roof section in a test copy and shift one building by 10 m. The report should flag both.

## Lower priority

### 10. Small geometry defects
**Certain.**

- **Àgora:** At y = ±40, the recessed side panels end at a point 0.7 m inward, but the end caps follow the straight `p[3]`-`p[4]` edge. This leaves four long triangular slivers open, partly masked by props. Add four closing triangles and check boundary edges after welding.
- **Umbracle:** The 27 lamp posts are generated inside `for s in [-1,1]` without using `s`, so each is duplicated exactly. Move the post call outside that loop and check for duplicate faces.
- **Museu:** The northernmost end buttresses pass through the side terrace slabs (`box(sign*110,39,...)`) without openings. Notch the slab or confirm the junction from a photo.

### 11. The planetarium glows independently of lighting
**Certain in the source material. Severity: low-medium for a map.**

`hemisferic.py` gives the dome emission strength 0.29. This can hide shading errors and make it glow at night. Set it to zero, then inspect the exported emissive factor and a night render.

### 12. Triangle cost is concentrated in repeated detail
**Counts certain, runtime impact unknown.**

- The total is **644,571 triangles in 56 meshes**. Umbracle has 234,370 and L'Hemisfèric 136,780.
- Umbracle's arch side faces alone use about 104,640 triangles, and its ties about 56,160.
- **Fix:** Halving arch segments from 40 to 20 saves about 52,000 triangles. Add distant versions without ties, rails and small planting.
- **Verify:** Compare silhouettes at intended viewing distances and profile in OpenCities.

### 13. Provenance and rebuild gaps

- **Certain:** `agora.py`, `museu.py` and `palau.py` export without embedded copyright, although their notes cite OSM or IGN inputs. Standalone GLBs can lose their attribution. Add appropriate credits and inspect `asset.copyright`.
- **Certain:** The README calls the comparison optional but includes `compare` in the mandatory `set -e` loop. Without the rasters, the rebuild ends in failure. Run it separately.
- **Check:** `site_preview.py` (in `site.md`) and `site_umbracle.json` (in an `umbracle.py` comment) were not supplied. Confirm they exist or remove the references.

## Checked, with no change recommended

- **Orientation and placement:** Landmark order, axes and approximate positions agree with the aerial. Assut's pylon foot also falls close to the base of its visible shadow.
- **Museu roof:** Its apparent north-south offset in the aerial is consistent with building lean. The campus median error is 0.0 m, so do not move it to match the image.
- **Àgora height:** Retaining 70 m is reasonable given the published figure and conflicting grids.
- **Assut geometry:** The code matches the documented 29 front stays, four back stays, 117 m rise and 67 m offset. Exact pylon curvature remains unverified.
- **Water:** Some basins look dry or under works in the aerial. That alone does not disprove the mapped pools.

**Suggested order:** 1, 4 and 5 first, as contained fixes. Then resolve the level datum (2) before extending the site (3), followed by 6-8. Add the checks from 9 alongside the fixes.
