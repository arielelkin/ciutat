# Adversarial review and resolution

Claude Opus 5.6 at medium effort reviewed the pre-fix generators, dimensions, survey comparison, reference images and renders. [Its report](review/findings.md) describes the earlier revision. The reviewer did not execute Blender. We applied the following corrections and ran the checks locally. This is a technical review, not architectural certification.

| Finding | Resolution and evidence |
|---|---|
| 1. Montolivet support | Added the underside and capped the forked pier heads. All 28 contacts passed after grading. [Underside](site_bridge.png) |
| 2. Level bias | Measured hard-surface patches separately. The podium, southern road and bridges have distinct grades. [Residuals and assumptions](levels.md) |
| 3. Palau surroundings | Extended the western road network and esplanade with a curved 19-bay arcade. [Arcade](site_arcade.png) |
| 4. Stair obstruction | Opened both balustrades and parapets. 90 horizontal rays passed, with 54 floor contacts and retained parapet controls. |
| 5. Road overlap | Partitioned paving, paths, roads and markings into non-overlapping triangles. The exported site scan reports zero positive-area horizontal overlaps within 2 cm. It excludes slopes and intersections between separate models. |
| 6–7. Palau | Narrowed roof slots to about 1.35 m at maximum width. Recomputed section levels before generating the circular portals. Tested slot obstruction and shell continuity. |
| 8. Hemisfèric | Replaced blunt struts with tapered fork transitions and embedded pivots. [Oblique view](review/fork.png). Dimensions still need an as-built section. |
| 9. Validation | Added footprint coverage, signed percentiles and explicit missing-return counts. The test rejected a simulated 10 m displacement and removal of the central roof in separate in-memory copies. |
| 10. Small defects | Closed the Àgora end seams, removed repeated lamps, posts and beams, and notched the museum terrace around the buttresses. Checked for duplicate triangles inside each mesh. |
| 11. Glow | Removed dome emission, inspected exported materials and rendered a [low-light view](review/night.png). |
| 12. Detail cost | Added distant variants for the Umbracle and Hemisfèric. The full scene retains the detailed arches and metalwork. Runtime profiling and automatic switching in OpenCities remain outstanding. |
| 13. Provenance | Verified credits in ten GLBs. Separated optional raster analysis from the rebuild. The Umbracle generator embeds the nine mapped planting outlines. |

The large combined GLB is for inspection. Use the individual models for subsequent integration and check for duplicated site features. The Palau’s open perimeter and overhangs require attention during registration. Its surfaces cover roughly 91% of sampled mapped footprint points, versus over 99% at the other landmarks. This is a coverage test, not a reconstruction accuracy percentage.
