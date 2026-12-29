# L’Oceanogràfic site

Both `ocean_site.glb` and `oceanografic.glb` use the [common campus coordinates](site.md). Place both at the origin with no rotation or scale. The site extends from X 480 to 970 m and Y −112 to 293 m.

## Sources and interpretation

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The [map extract](https://api.openstreetmap.org/api/0.6/map?bbox=-0.3500,39.4480,-0.3420,39.4570) was filtered and transformed into `ocean_data.json`, with local metre coordinates, feature IDs, multipolygon membership and selected tags. Retain the attribution and share the derived map database under ODbL 1.0.
- The [aquarium perimeter](https://www.openstreetmap.org/way/23433776), [Lago vivo](https://www.openstreetmap.org/relation/13847572) and individual tanks determine the site plan. Four closed rings form the lake, eleven further basins include the [Delfinari](https://www.openstreetmap.org/way/23433783), and a clipped section of [the northern channel](https://www.openstreetmap.org/way/4787619) follows the park edge. The site joins the neighbouring road and promenade along the revised eastern boundary of `site_build.py`.
- PNOA © Instituto Geográfico Nacional, Spain. [Aerial imagery](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=OI.OrthoimageCoverage&STYLES=&SRS=EPSG:4326&BBOX=-0.3500,39.448,-0.3420,39.457&WIDTH=2066&HEIGHT=2998&FORMAT=image/jpeg) informed the paths, roof context and candidate tree crowns. Colour filtering and spatial thinning produced `ocean_canopy.json`. The generator masks candidates inside water, buildings and mapped paths. The 334 rendered trees include 13 placed procedurally inside the aviary. The broadleaf crowns combine four overlapping lobes. Palm fronds use tapered, folded blades. They approximate canopy cover. Positions, species and heights have not been independently surveyed.
- The [IGN 5 m surface raster](https://wcs-mds.idee.es/mds?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=mds05&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326&SUBSET=Lat(39.4480,39.457)&SUBSET=Long(-0.3500,-0.3420)&FORMAT=image/tiff) generally reads 7–8 m absolute across the aquarium plaza. Subtracting the [3 m campus reference](levels.md) gives an estimated common plaza at +4.25 m. The terrace drops to the +0.25 m promenade across a retaining wall. The exact cross-section, channel banks, service bridge, access ramps, fences, tank edges and path widths remain approximate. Seasonal water levels are unknown.

## Rebuild and verify

The generators require the two derived JSON inputs. No network request or raw photo is needed for an ordinary build. Run the existing site generator first to obtain the adjacent edge. The aquarium buildings are separate.

```sh
blender -b --python-exit-code 1 -P ocean_site.py
blender -b --python-exit-code 1 -P ocean_check.py
blender -b --python-exit-code 1 -P ocean_grade.py
```

[Export checks](ocean_validation.json) reimport both site models, test thirty positions on the road and wall boundaries, probe all fifteen basin rings and check seven elevation controls. The 55,615 triangles are grouped into sixteen meshes, each with a single material. There are no duplicate triangles at 0.1 mm rounding. The seam tests are samples and do not certify every inter-model contact.

| Control | X, Y (m) | Z (m) | Material |
|---|---|---:|---|
| Entry pavilion | 662, 9 | 4.25 | Granite |
| Restaurant | 695, 72 | 4.25 | Granite |
| Lago vivo | 695, 29 | 4.00 | Lago vivo |
| Delfinari | 840, 133 | 4.00 | Ocean pools |
| Northern channel | 638, 168 | −0.70 | Turia channel |

The road grades from +5 m at the western seam toward +2.1 m in the east. Material names above are those of the standalone GLB. The assembled scene may prefix material or mesh names.

## Grading and pool edges

The terrain triangulation now includes the two grade changes 9 m and 15 m north of the road axis, all bends in that axis, and the longitudinal changes at X = 545, 610 and 860 m. The cross-slope is split into strips up to 2 m wide so the triangles follow the design surface. The narrow road shoulder and the bridge rails use the same metre frame as the deck.

[The independent grade check](ocean_grade.py) casts vertical rays into the exported GLB at 1 m spacing across dry ground. It excludes open water, coping and bridge structures. The comparison measures interpolation error against the intended model surface. It does not imply centimetre-level agreement with a survey.

| Measurement | [Initial](ocean_grade_before.json) | [Revised](ocean_grade.json) |
|---|---:|---:|
| Dry grid samples | 105,825 | 105,826 |
| Maximum absolute error | 1.707 m | 0.00991 m |
| Errors of 5 cm or greater | 3,069 | 0 |
| Coping boundary edges without returns | 914 | 0 |

All 15 basins have 4 cm raised coping. The outside returns meet the terrace and the inside returns continue below the water line. The exported check counts a side face at every boundary edge of the top strips. Ground checks also cover all 334 tree centres, 288 fence and rail post centres, and 36 vertex or centre samples at five kiosk, ticket and service footprints. None of the tested foundations sits above its support. The post and tree positions are regenerated in [ocean_supports.json](ocean_supports.json) with each site build.
