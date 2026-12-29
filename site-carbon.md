# Site and Assut review

> Historical record. See [current changes](UPDATES.md) for subsequent geometry and validation updates.

The site and bridge checks use exported GLBs. See the [baseline samples](site_before.json), [current samples](site_after.json), [site geometry report](site_result.json), [site plan](site_preview.png) and [vertical calibration](levels.md).

## Findings from the first and focused reviews

| Claim | Verification and action |
|---|---|
| The street covers the Umbracle roof and stairwells | The concave street polygon already excludes the podium. Before and after this pass, none of 16,920 vertical rays in the rectangle hit an upper deck in site.glb. Four rings of 24 rays per stairwell hit only the lower plaza at +0.25 m. No second subtraction was made. |
| The Museu south façade opens directly over water | The central east–west promenade is dry. The long flights at the ends projected over the mapped basin, with the original lower landings reaching the dry returns. The new pool edge follows the inside of the flights near the footprint of w1103649055 and maintains the curved returns. All 90 probes down the two strips reach limestone at +0.25 m. The dry fill under the entire stair run is a modeling choice. |
| The approach piers and pylon were floating | All ten pier bases at +0.13 m and the pylon base at +0.08 m already intersected the terrain at +0.25 or +0.26 m. Their bottom faces now extend to −0.25 m for tolerance beneath the terrain. |
| The Assut road and street overlap | The two old outlines disagreed near the west edge. Both assets now derive the 39.2 m joint from the same OSM centreline, w738978514. Five pairs of rays 4 cm to either side confirm the matching core elevations at +5 m and a 4 cm wearing course on the carriageways. On the bridge side the underlying site falls to the low promenade across the joint. The bank wall closes the south end of the bridge. The north cut retains its abutment. |
| The bridge requires a central gap and needle | The [UPV study](https://riunet.upv.es/server/api/core/bitstreams/c55bb3b5-ec01-4fc3-bf8f-18eb97ba0305/content#page=38) describes a central box girder and pedestrian deck, a polygonal tapered mast and a connection for four back stays. The deck retains its central spine. No verified dimensions support adding a large needle. |
| Road rings and supports were missing | Both junctions now use ordered OSM arc chains. The eastern roundabout replaces the angular Y junction. The western through lanes remain because mapped primary ways 12465184 and 98711540 and the IGN aerial support them. The short approach segments now form continuous paths. Lane markings follow the road tangents. The Montolivet median is filled across the lower crossing as an approximation based on the aerial, while the two northern spans stay separate. Added end and wing supports, plus rails east of the Umbracle. |
| Àgora and southern grading | The Àgora placement is +0.25 m at the plaza. The calibrated southern grade is unchanged. The steep strip behind the Umbracle is an approximate bank, not a measured accessible ramp. Sidewalks, tree positions outside mapped areas, bridge edge details and road markings are schematic. |

## Reproduce the checks

After rebuilding site.glb and assut.glb, run the following from the project directory.

```sh
blender -b --python-exit-code 1 -P site_probe.py
blender -b --python-exit-code 1 -P site_check.py
blender -b --python-exit-code 1 -P site_preview.py
```

The final site export passed 28 Montolivet pier contact tests. A separating-axis sweep of 18,437 horizontal triangles found zero positive-area overlaps closer than 2 cm. This threshold applies to the site in isolation. Sampling the bridge joint, stair flights and building cutouts does not certify every possible intersection between the assembled models.

The map extract is © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Reference orthophotography is PNOA © Instituto Geográfico Nacional, Spain.
