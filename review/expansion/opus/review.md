# Adversarial review: València exterior study

**Verdict**
- **Local viewer: conditional pass.** Middle-drag and Shift+left-drag work in the logged case. Fix C1, C2 and C5 before release.
- **Exterior models: pass as an approximate visual study.** They are not dimensionally verified against the orthophoto. Fix C3 and check C4 before relying on close-up or ground-level views.

I reviewed source, logs and images only, and ran nothing.

## Confirmed defects

**C1. High: ceramic relief is inverted along one axis in WebGL**
- **Evidence:** `trencadis_tiles.py` writes a +Y-up normal map, which is the glTF convention. Exported glTF V runs down the image, and `renderer.js` uploads without flipping. In `ceramicNormal`, `sign(det*dot(cross(px,py),n))` aligns the bitangent with +V, which is image-down. Green is therefore reversed on every island, mirrored or not.
- **Effect:** WebGL joint shading disagrees with Blender. `trencadis_check.py` compares PNG bytes and cannot detect this.
- **Fix:** negate the bitangent, using `n*local.z+(local.x*tangent-local.y*bitangent)*reliefScale`.
- **Test:** render a front-facing quad with standard glTF UVs and constant normal RGB (128, 218, 218). The shaded normal must tilt towards the image top. Repeat with mirrored U.

**C2. Medium: panning freezes at the height limit**
- **Evidence:** `pan()` scales the whole movement by the remaining vertical allowance. At `eye.y=1`, any downward component gives a factor of 0, so horizontal movement stops too. A drag of 100 px right and 1 px up does nothing. The same happens at 1400 m when moving up.
- **Fix:** when the limit is reached, keep the camera-right component and limit only the image-up component.
- **Test:** set `eye.y=1` with a level view and drag (+100, −1). Expect about 100 px of lateral tracking and unchanged height. Test both gestures.

**C3. Medium: undocumented seam and strong stretch on the Hemisfèric dome**
- **Evidence:** the azimuthal chart's horizontal scale exceeds the 1.33 cutoff at latitude 6.18°. Both face rows touching that ring therefore fall back to `planar()`. The first retained ring, at 8.88°, predicts a scale of 1.316, exactly the logged maximum.
- **Effect:** a chart break about 99 m long circles the dome at z≈2.47 m, with further breaks between planar charts below it. About 1.5 m of this band sits above the trim. At the "Inspect" target, near 19° latitude, tiles are about 1.5 times taller than wide, and the screenshot shows vertical elongation. The documentation mentions rim distortion but not the fallback.
- **Fix:** use latitude bands or gores with deliberate joints, and limit anisotropy.
- **Test:** compare UVs across shared edges and report seam length. Compute the singular values of each triangle's UV Jacobian and fail above an agreed ratio, such as 1.25. Edge-length checks alone miss seams and shear.

**C4. Medium: terrain does not enforce its own slope profile**
- **Evidence:** `height()` changes slope at `street_y+9` and `street_y+15`, but neither line is added to the Delaunay triangulation. Heights are evaluated only at existing vertices, so triangles crossing those lines interpolate straight through. Trees use the analytic height instead.
- **Fix:** insert both breaklines, plus the bends in `roadz`, before triangulating.
- **Test:** ray-cast a 1 m grid outside water and coping. Compare with `height()` and require less than 0.05 m error. Also check the ground under every kiosk, post and tree.

**C5. Medium: overlapping model loads can mix detail levels**
- **Evidence:** the quality selector sits in a modal dialog above the loading screen and stays usable. `start()` has no guard, while `loadModel()` clears and fills shared arrays across `await`s. Two quick changes can interleave, and the first to finish clears `busy`.
- **Fix:** disable the selector while loading, or build into local arrays and commit only the latest request.
- **Test:** delay `createImageBitmap`, then switch light→full→light. Final draw count and triangles must match a single light load.

**C6. Medium: Oceanogràfic validation is largely self-referential**
- **Evidence:** `oceanografic-check.py` calls its values "independent of the model", but repeats the generator's centres, angles and heights. `integrity.py` omits the Oceanogràfic from its mapped-footprint test. Its registration test only compares the assembly with the project's own exports.
- **Effect:** a wrong centre or rotation copied into both files would pass.
- **Fix/test:** digitise control points from the georeferenced orthophoto separately. Report residuals for the shell tips, aviary, Arctic dome, canopy and solar roofs. Confirm that a 3 m shift and a 5° rotation fail.

**C7. Low–medium: WebGL discards the water colours**
- **Evidence:** the GLB separates green `Lago vivo` from blue `Ocean pools`. The water shader ignores `albedo` and gives both the same cyan tint. The orthophoto shows a dark green lake and saturated blue dolphin pools.
- **Fix/test:** derive the tint from `albedo`, then compare pixels from both waters under matching views.

**C8. Low–medium: reflections combine two water planes**
- **Evidence:** each object is mirrored by its own precinct, at 0 or 4 m, into one shared texture. A campus object reflected in park water is therefore displaced 8 m vertically.
- **Fix/test:** use one reflection pass per visible water level. Test with a marker beside the precinct boundary.

**C9. Low: keyboard and coping details**
- Space always toggles the tour, even when another button has focus. Ignore the shortcut on interactive elements.
- Pool coping is a single sheet at 4.29 m, while walls and paving stop at 4.25 m. This leaves an open 4 cm edge. Add side faces.

## Evidence gaps and hypotheses

- **Orthophoto fit:** the eight-lobed restaurant, three-lobed entrance, crescent canopy and three solar roofs agree qualitatively. No registered overlay was supplied, so metre-level fit is unproven.
- **Terrain impact:** C4 may leave objects floating or buried. The amount is unmeasured.
- **Full-detail tour:** `flight-full.log` is empty. Only the light tour shows zero hits, and it tests the camera's centre path without near-plane clearance.
- **Performance:** full detail has 785,811 triangles, and most are submitted again for reflections, with no frustum culling. No frame times, memory use or load times were supplied. Slowness is plausible but unconfirmed.
- **Panning coverage:** the log shows one matching displacement for both gestures. It does not show height limits, different zooms, portrait layout or release outside the canvas.
- **Surface contacts:** `contacts.py` compares different landmarks only. Near-coplanar surfaces within the Oceanogràfic remain untested.
- **Mosaic extent:** the Umbracle colour split and Museu coverage are unresolved, as the documentation fairly states. Leaving the Museu plain is defensible.

## Aesthetic preferences, not defects

- Faceted trees and hexagonal turret openings look coarse at close range.
- The aviary lattice is visually dense. Its illustrative status is disclosed.
- Stronger grout contrast would make Àgora's tiles easier to read.

**Fix order:** C1, C2, C5, C3, C4, C6, then the rest.
