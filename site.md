# Ciutat de les Arts i les Ciències · Pool level

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Retain this attribution in public use. The [OSM API extract](https://api.openstreetmap.org/api/0.6/map?bbox=-0.3585,39.4503,-0.3450,39.4600) was reduced to selected nodes, ways, tags, change dates and versions in site.osm. The transformed coordinates and feature IDs are in site.json. Both files are available under ODbL 1.0.

## Coordinates

Local Blender coordinates in metres. Origin at WGS84 longitude −0.3538811°, latitude 39.4566823°. Positive X follows the museum's long axis southeast at true bearing 130.56°. Positive Y points northeast. The horizontal mapping is a local equirectangular approximation, with factors 86,072 and 111,024 metres per degree of longitude and latitude. The pool surface defines Z zero. There is no surveyed absolute elevation. Standard Y-up GLB vectors are (X, Z, −Y) relative to Blender.

| Object | OSM | Local footprint box centre (X, Y) | Width × depth |
|---|---|---|---|
| Palau | [w23433773](https://www.openstreetmap.org/way/23433773) | −231.32, 0.87 | 176.54 × 88.46 m |
| Hemisfèric | [w23433774](https://www.openstreetmap.org/way/23433774) | 0.10, 0.05 | 100.74 × 47.54 m |
| Museu, main volume | [w23433775](https://www.openstreetmap.org/way/23433775) | 209.94, 53.72 | 202.52 × 83.26 m |

The [museum relation](https://www.openstreetmap.org/relation/14693200) includes the south arcade and end stairways in w1103649055, down to Y = −43.0 m. OSM footprints are used for registration only. Roof overhangs and independently sourced dimensions can vary.

## Rebuild

From this directory run these commands with Python 3 and Blender 5.3.

```sh
python -B site_parse.py
blender -b --python-exit-code 1 -P site_build.py
blender -b --python-exit-code 1 -P site_preview.py
```

The script uses the mapped outlines of 18 basins, selected pedestrian route centrelines, and the central portion of [Pont de Montolivet](https://www.openstreetmap.org/way/738981357). Triangulated paving is cut out around every pool. No geometry from closed map sources is included.

The terrace boundary, grass, cropped perimeter, colours, kerbs, lane markings, path widths and bridge supports are illustrative. Paving height (+0.25 m) and bridge deck (up to +8.85 m) are estimates. The southern street and bridge approaches are schematic, and the surrounding ramps and gardens are incomplete. Use the site as an assembly aid and review overlap with the actual Valencia map before publishing.

## East and south extensions

[Àgora w37523471](https://www.openstreetmap.org/way/37523471) occupies a box centred at (470.47, −0.69) measuring 66.24 × 103.30 m. It shares mapped edges with pools w186360895 and w186360898. [Umbracle w23433784](https://www.openstreetmap.org/way/23433784) has a mapped central roof measuring 270.14 × 36.79 m, centred at (105.48, −107.13). The garden is at +7.25 m, with a grade down to the road at +5 m. The bridge to the east is in a separate [Assut model](assut.md).

The final count includes 15 basins in the central area, two at the Àgora and the [pond r14693199](https://www.openstreetmap.org/relation/14693199) under the northern approach, including its island. The 12 circular platforms near L’Hemisfèric and four south of the Àgora are centred on OSM tree nodes. Their arrangement was checked against PNOA imagery © [Instituto Geográfico Nacional](https://www.ign.es/), Spain. Platform radius, crown shape, planting height, crossing profiles and light poles are approximations. The open ends of the bridge decks terminate at the study perimeter. Pier placement under Pont de Montolivet is schematic. The aerial view shows the deck only.

## Western extension and verification

The raised esplanade, a 19-bay arcade and mapped roads extend west past the Palau. The plan follows PNOA aerial imagery with approximate curved frontage, bay spacing and retaining profiles. Road and path polygons are partitioned by a constrained triangulation. Elevations are adjusted by [levels.py](levels.py) before export. See [levels.md](levels.md) for the comparison. The underside of Montolivet closes at 1.2 m below the deck. Run `blender -b --python-exit-code 1 -P site_check.py` to check the 28 pier heads and scan horizontal surfaces in site.glb for positive-area overlaps closer than 2 cm. This test excludes inclined surfaces and geometry belonging to other landmarks.

[Site probes](site_probe.py) check the stair aprons and the Assut landing against the exported geometry. The [sample results](site_after.json) cover the joint where the bridge and bank share a 39.2 m cross section. The Àgora plaza sits 0.25 m above pool level.

The Montolivet median follows OSM way 738981357. The model omits the stair wall and structural semi-arches described in the [bridge reference](https://puentesvalencia.com/2023/09/15/puente-de-monteolivete-ii/) because their profiles and positions remain uncertain.

Both carriageways of Carrer d’Eduardo Primo Yúfera follow ways 143066563 and 437056169 from the [eastern map extract](https://api.openstreetmap.org/api/0.6/map?bbox=-0.3521,39.4518,-0.3491,39.4542) © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
