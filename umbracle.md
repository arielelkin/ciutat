# L’Umbracle

Rebuild with `blender -b -P umbracle.py`. The script includes the garden polygons and a seeded generator for the plants. Its GLB contains the structure, trees, street furniture, ramp surfaces and parking podium. The preview also adds lighting and a ground plane.

## Placement

The origin is the centre of the canopy at garden level. Use (105.48, −107.13, 7.25) in the shared scene, with metres, +X towards the southeast and +Y towards the northeast in Blender. The floating arches reach 17.999 m above the garden surface. The deck height relative to the pool is estimated. The construction below the garden datum is scaled vertically by 7/8.25 to match the +0.25 m promenade, with no change to the arches or planting above.

## Evidence and limits

- [CACSA's current description](https://cac.es/en/umbracle/) lists 55 fixed and 54 floating steel arches, a height of 18 m, a 320 × 60 m complex, 80 palms and 29 bitter orange trees. The generated totals match those figures for the arches and trees. Individual tree positions, heights and shrub distribution are illustrative.
- [Vía Arquitectura](https://via-arquitectura.net/09/09-068.htm) gives a maximum arch width of 32.8 m. The stems follow that width. The older landscaping inventory differs from CACSA's figures.
- The [UPV geometry study](https://riunet.upv.es/bitstream/10251/31662/1/TESIS%20FJ%20SANCHIS.pdf#page=298), printed pp. 287–295, describes the paired parabolic curves, steel I-sections, metal ties, ventilation sculptures and conical lift towers with helical stairs. The profile parameters, connections, vent spacing and count of stair treads are estimates.
- The [mapped canopy](https://www.openstreetmap.org/way/23433784) covers approximately 270 × 36.8 m. The model uses 54 five-metre bays, with the longer promenade, stairwells and service areas extending beyond them. The 320 m architectural description and the 270 m mapped canopy refer to different extents in this interpretation. The full model includes the arrival areas and their supports. Its bounding box is approximately 361.2 × 52.7 m.
- [PNOA orthoimagery from IGN](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities) informed the overall configuration. The nine garden polygons are from OpenStreetMap ways 1103927457–60 and 1103927462–66. Stair cores reference ways 347311169–70. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. Orthoimagery credit PNOA © Instituto Geográfico Nacional (Spain).

The structure is an exterior visualization. The parking ramps are represented as surface treatments, lower parking levels are simplified and the stairwell openings do not provide a navigable route through the garage. No third-party model, drawing or photo is embedded in the geometry.

## Distant geometry

The same build exports `umbracle-distant.glb` in the same local coordinates. The detailed file uses 40 arch segments and the steel I-section, while the distant file uses 20 and a solid rectangular section. Fine ties, lights, railings and small planting are omitted in the distant file. Keep the detailed file for close views. Selection is manual unless a viewer implements distance switching.

Run `python umbracle-check.py` after rebuilding both landmarks to check the credits, triangle counts, duplicate triangles and arch heights in the GLBs. The distant file has 40,474 triangles compared to 233,626 in the close model. All 109 arch crests agree within 1 mm. The quadratic centrelines lose at most 4 cm between samples, about 0.06 pixels at 600 m for a 1080p view with a vertical field of view of 60°. That estimate applies to the rib curve alone. Visibility of the omitted details and frame rate in OpenCities remain untested.
