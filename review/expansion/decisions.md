# Oceanogràfic, trencadís and navigation

This report records an earlier revision. See [current changes](../../UPDATES.md) for updated controls and aquarium measurements.

[Opus 5.6 Medium](opus/review.md) reviewed the first integrated version using code, stills, reference imagery and logs. It returned a conditional pass for the viewer. The following changes and tests were made after that review. The reviewer did not retest them.

| Finding | Response and evidence |
|---|---|
| C1 · normal direction | The generated PNG encodes relief toward image top as positive green. Corrected the WebGL bitangent for these maps. The [shader test](../../viewer/test/normal-test.js) compiles the viewer function and reads pixels for normal and mirrored U. Both [return green 218](checks/normal.log) for input 218. |
| C2 · pan limits | Clamp only the image-up component. In [browser tests](checks/panning.log), both gestures follow a 66 × 40 pixel drag, then retain 100 pixels of horizontal motion during a diagonal drag at 1 and 1,400 m. Ordinary orbit and right-drag look remain separate. |
| C3 · dome distortion | Replaced the fallback band with three meridian charts. The [export test](checks/tiles.log) checks all 6,048 dome triangles. Peak directional stretch ratio fell from 1.72 to 1.20. The horizontal seam is gone. [Three seams remain](../../trencadis.md). |
| C4 · slopes | Added terrain constraints. The maximum difference from the design at 1 m grid samples fell from [1.71 m](../../ocean_grade_before.json) to [9.91 mm](../../ocean_grade.json). The latter also records all 658 support probes. Actual ground elevations remain approximate. |
| C5 · load race | The detail selector is locked during a load and overlapping calls are ignored. The [test](checks/pan-test.js) attempts a second load, checks triangle counts after each completed switch, and verifies that switching to light exits tile inspection. |
| C6 · placement | Added 23 image controls measured separately from the GLB and [perturbation tests](../../oceanografic-ortho.json). Both levels have a median 1.24 m plan discrepancy, with up to 6.07 m at the dolphin canopy. The source image also informed construction. The aggregate tolerance was set after measurement. This cannot establish survey accuracy or verify heights. |
| C7 · water | Lake and dolphin pools use their respective green and blue material colours. Reflections, lighting and haze modulate the result. |
| C8 · reflections | Each plane now has its own render target. All geometry is reflected at 0 m for campus water and 4 m for park water. This costs a second reflection pass. Software rendering skips reflections in motion. No hardware frame-rate or marker test was performed. |
| C9 · keyboard and coping | Space respects focused interactive elements. Added side faces to close [914 exposed coping edges](../../ocean_grade.json). |

The [full](checks/flight-full.log) and [light](checks/flight-light.log) tour checks cast segments between 1,354 camera positions per orientation in landscape and portrait. They check the centre path only. Free flight allows passing through buildings. The [material notes](../../trencadis.md) document unresolved coverage at the Museu and inferred placement at the Umbracle.
