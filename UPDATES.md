# Smaller wheel steps

At the default speed, a −100 pixel wheel input closes 8.6% of the distance when approaching from afar and moves 0.9 m near or beyond the target. Ceramic close-ups use 4.05 cm steps for the same input. Button, pinch and pan settings are unchanged. The [wheel test](viewer/test/zoom-test.js) checks the first increment, continued movement across 12 views, reverse travel and line-mode input. [Recorded results](review/wheel/travel.log) show signed distances from the target after inputs 1, 167 and 168, followed by final height.

## Earlier zoom and exterior ceramic finishes

The wheel now closes about 35% of a distant gap per −100 pixel input at the default setting. It continues at about 4.3 m per input near and beyond the target. Wheel and button motion eases over 165 ms unless reduced motion is enabled. Pinch responds directly. Pan speed is unchanged. See [zoom travel](review/glaze/zoom-result.log), [easing and texture count](review/glaze/glaze-result.log) and [control tests](review/glaze/pan-result.log).

The new [ceramic pattern](trencadis.md) has straight grout intersections and a median glazed width of 6.52 cm. The Palau has its own brighter white map. Inner faces no longer display the ceramic pattern.

## Previous continuous zoom release

The wheel, pinch and zoom buttons can now carry the camera through the old orbit target. Far from the target the step scales with distance. Inside 14 m it moves at a steady rate. Ceramic inspection uses a smaller 0.55 m transition for close work. The camera still stays between 1 and 1,400 m relative to the original pools, and can pass through geometry. Use 0 to reset.

At the default speed a −100 pixel wheel event closes about 53% of a distant gap and moves about 10.7 m in the steady regime. The [browser regression](viewer/test/zoom-test.js) records view ID, signed progress past the target after inputs 1, 34 and 35, and ending altitude in metres. Compare [before](review/zoom/before.log) with [after](review/zoom/after.log). It also checks small wheel inputs, line units and reversal. The [controls test](review/zoom/controls.log) covers zoom buttons, speed settings, panning and model swaps.

## Earlier navigation, ceramic pattern and aquarium refinements

Use **? → Pan & zoom speed** in the [viewer](Valencia.html). Fast is the default. The [browser checks](review/refinement/panning.log) measure drag displacement at normal height and at both altitude limits, plus the orbit distance remaining after a −100 pixel wheel input and one zoom button press. The three speeds are listed in increasing order.

The [new ceramic cell](trencadis.md) contains 1,290 irregular pieces and repeats at two physical scales. The detailed campus still uses four 1024 × 1024 maps for these materials. The [Oceanogràfic](oceanografic.md) has a revised entrance, dolphinarium canopy, solar arrays and [planting](ocean_site.md). The latest assembly has 809,939 triangles in 88 meshes and 251,131 triangles in 79 meshes at distance. Both [full](review/refinement/flight-full.log) and [light](review/refinement/flight-light.log) models passed the existing landscape and portrait camera path tests.

The earlier review, navigation measurements and counts below refer to previous revisions.

## Earlier Oceanogràfic and trencadís release

The [offline viewer](Valencia.html) now has seven landmarks. Press 7 for four additional aquarium views. Press T at 1, 2, 4 or 6 to inspect the ceramic finish. Middle-drag and Shift + left-drag pan the camera.

The updated assembly has 790,169 triangles in 88 meshes at full detail and 232,403 in 79 meshes at distance. See the [architecture](oceanografic.md), [terrain](ocean_site.md), [ceramics](trencadis.md), [Opus review](review/expansion/opus/review.md) and [responses and tests](review/expansion/decisions.md).

## Earlier changes following the paired review

That revision had 652,037 triangles in 58 meshes, with 177,573 triangles in 49 meshes at distance. This is a 72.8% reduction. Rebuild and test using README.md. Historical reviews refer to earlier models.

- Pont de Montolivet follows the complete inner return of OSM way 738981357. Two median rays now reach the lower plaza, and four control rays still hit the carriageways. The [bridge description](https://puentesvalencia.com/2023/09/15/puente-de-monteolivete-ii/) documents a stair wall and structural semi-arches. Their exact profiles and placement are unresolved and remain omitted. The western promenade has projecting ribs based on the PNOA rhythm, with estimated sections.
- [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, supplied ways 143066563 and 437056169 through the [additional east extract](https://api.openstreetmap.org/api/0.6/map?bbox=-0.3521,39.4518,-0.3491,39.4542). Both carriageways of Carrer d’Eduardo Primo Yúfera now meet the ring. The cropped boundary, bank and markings remain approximate. The Assut bridge includes an estimated bearing block under its four back stays. The buried foundation is excluded.
- All 63 flared members survive both Museu levels of detail. Moving the eastern support cleared the pedestrian path. The northwestern plaza paving now extends beneath the end plate. The north curtain is translucent on the detailed model. The remote version keeps opaque glass. Check sorting in the target renderer.
- The Hemisfèric roof uses a separate coated metal finish. The dome has a neutral ceramic colour and the supports have straighter bevelled cheeks. The distant globe now seats on its trim. Its original 14 cm gap is gone. The moving gate position remains an estimate. Neither the supplied photographs nor the nominal 90 m length establishes its precise projected chord.
- Corrected face winding on the Museu gable and curtain return, Palau skylight slats, and Umbracle beds and terminal fans. Split normals across sharp Palau shell returns. Removed hidden mating caps at the museum and Hemisfèric where safe. Some intersecting solids and internal faces remain. The contact scan covers pairs of different components only.
- Validation now checks distant envelopes, independent component placement, dome seating, tapered museum end rings, path clearance and bridge and road samples. Cross-model contact scans, reimport checks and component tests passed. The distant variant keeps the site, Àgora and Assut at full detail pending a measured engine budget. No in-engine performance, accessibility or survey certification is implied.
