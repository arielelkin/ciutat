# L’Oceanogràfic de València

Run `blender -b --python-exit-code 1 -P oceanografic.py` from this folder. The generator needs the local `ocean_data.json` map extract. It writes the detailed and distant architectural GLBs. It also renders three stills with the landscape and water from `ocean_site.glb` if present. Set `SKIP_RENDER=1` for geometry only.

The architecture uses the common Blender frame, in metres. Place both GLBs at the world origin without any extra transform. +X runs southeast, +Y northeast and +Z up. The exterior walking level is 4.25 m above the original precinct pool datum, with park water 25 cm below that. Foundations extend below grade. The architectural exports omit landscaping, water, cameras and lighting.

## Dimensions and construction

[The Ciutat identifies the entrance and restaurant as Candela designs](https://cac.es/oceanografic/). The [UPV study of the geometric construction](https://riunet.upv.es/bitstream/10251/31662/1/TESIS%20FJ%20SANCHIS.pdf#page=332), printed pages 319–343, documents the development by the engineering teams after Candela's death. Its drawings and dimensions guide the procedural surfaces. The restaurant pays tribute to Los Manantiales and was developed by Carlos Lázaro and Alberto Domingo.

| Feature | Centre (X, Y) | Geometry above the garden |
|---|---|---|
| Edifici d’Accés | 659.30, 7.34 | Three hyperbolic paraboloids, 11 m at the centre, crests at 21 m, supports 30 m apart |
| Restaurant Submarí | 695.28, 71.96 | Eight 45° petals, 8 m at the centre, 12 m crests, opposite supports 35.5 m apart |
| Aviari | 548.3, 22.5 | Truncated sphere of 16.09 m radius reaching 26 m |
| Àrtic | 731.42, 137.51 | 44 m span with an 11.5 m spherical cap, entrance passages and partial ring |
| Mar Roig | 764.77, 69.28 at the fan vertex | Radial auditorium with a curved roof, estimated rise and ribs |
| Delfinari | 836.4, 151.8 at the arc centre | 17 stepped seating courses under seven scalloped canopy bays, open pool and rear stays |

For each shell, the coordinates along and across the petal define a saddle with height `H + A u² − B v²`. A is fixed by the crest and B by the support elevation. The restaurant's outer rim follows the intersection of the saddle and a plane inclined approximately 61° from horizontal. The entrance uses the tangent circular arcs described on printed page 321 of the UPV study. Each convex crown arc has an estimated 3.10 m centre offset. The concave flanks pass through the bearings and join the crown tangentially at ±30°. The join angle and offset approximate the mapped profile. The 12 cm shell depth from page 323 is applied vertically, so its normal thickness varies with slope. The cylindrical façades follow the shell undersides. The thin edge, rear lining, mullion spacing, supports, shoe shape, door details and plain lettering are interpretations. The type uses Blender's built-in font. No proprietary logo is included.

The [operator's published aviary height](https://servicios.cac.es/portalocupacio/ofertas/163/TEMARIO/7.Informacion_General_CACSA.pdf#page=23) and the sampled IGN surface support 26 m. The mapped 27 m value is less consistent with those sources. The geometry is a latitude-and-longitude wire lattice with diagonal bracing. Its cable count and member diameters are illustrative. Height samples at the slender shell tips are less reliable than published dimensions. The overhead image informed broad placement. The comparison below quantifies remaining differences. The centre of the triangular entrance is computed from its three corners, so it differs from the bounding-box centre.

The campus also includes Mediterranean, Antarctic and other smaller membrane canopies, auxiliary restaurants and kiosks, ticket structures, a treatment plant, service buildings and three solar-panel roofs. The tent profiles, secondary buildings, terrace entries, sections under the stands, booth counts, terrace heights, mechanical equipment, panel arrays and materials are schematic visual reconstructions. The model excludes aquarium interiors, animals, underground passages and engineering details. The glass uses opaque tinted materials for stable depth sorting.

## Data attribution and checks

Map geometry © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0, including ways 194346756–58, 23433777–78, 23433781–83, 23438995, 23446737 and 454324309–14. The geometry file includes extra credits for [PNOA © Instituto Geográfico Nacional (Spain)](https://centrodedescargas.cnig.es/CentroDescargas/). The [orthophoto service](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities) informed orientation, broad proportions and secondary roof layouts. No map tiles, imagery or third-party models are embedded.

Run `blender -b --python-exit-code 1 -P oceanografic-check.py` to reimport both GLBs and check the eleven crests and supports by ray casting, shell centre heights, aviary height, Arctic cap, service roofs and open section of the dolphin pool. The script also checks credits, material batching, duplicate triangles and zero-area geometry. The detailed file has 102,298 triangles in 12 materials. The distant file keeps the main silhouettes with 17,954 triangles, reducing geometry by 82.4%. Profile the result in the target viewer before selecting a switching distance.

## Orthophoto comparison

Run `python oceanografic-ortho.py` with the two exported GLBs. This standard-library check measures visible features directly from the GLB meshes. The other test, `oceanografic-check.py`, checks that the export preserves the intended dimensions. It shares targets with the generator.

The [registration report](oceanografic-ortho.json) records 23 image points, measured and model coordinates, individual horizontal distances, the source URL and SHA-256 checksums. The image observations were manually picked in the 2066 × 2998 north-up [IGN orthophoto](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=OI.OrthoimageCoverage&STYLES=&SRS=EPSG:4326&BBOX=-0.3500,39.448,-0.3420,39.457&WIDTH=2066&HEIGHT=2998&FORMAT=image/jpeg), with origin at the top left. The script transforms pixels using the image bounds and common site frame. The check applies no offset or best-fit rotation. The model itself uses seven of these points for calibration. Raw imagery is optional for repeating the calculation. Save the original as `ocean_ref.jpg` beside the script to verify the image checksum. The live service can update over time.

| Image feature | Number | Detailed GLB plan discrepancy |
|---|---:|---:|
| Entrance support tips | 3 | 1.17–2.34 m |
| Entrance rounded crest estimates | 3 | 1.16–4.37 m |
| Restaurant petal tips | 8 | 0.43–1.24 m |
| Aviary centre | 1 | 0.31 m |
| Arctic dome centre | 1 | 0.23 m |
| Dolphin canopy corners (fit) | 4 | 0.27–0.68 m |
| Solar array centres (fit) | 3 | 0.05–0.12 m |

The 16 points excluded from the canopy and solar array fits give a **median plan discrepancy of 1.10 m** in both exports. Eight are on the restaurant, so that median can hide local errors. One rounded entrance crest differs by 4.37 m. The documented heights, threefold symmetry and 30 m spacing of supports take priority over moving that crest to a less certain image pick.

The canopy follows an annular sector estimated from its four corners. Its centre (837.55, 155.95) is separate from the seating arc. The inner and outer radii are 44.85 m and 60.94 m. The photograph shows seven membrane bays and paired stays. The three dark solar rectangles occupy a line at −52.44°, spaced 31.88 m apart around (905.90, 202.62). Panel grid spacing is illustrative. Before these fits the image offsets were 3.17–6.07 m at the canopy and 2.73–3.01 m at the panels. The new panel residuals fall below the pixel size. They measure agreement with picked points only.

Including all seven fitted features lowers the median to 0.76 m for the full model and 0.77 m for the distant one. In both sets a 2 m median tolerance detects all tested 3 m translations at 5° direction intervals and both 5° rotations about the centroid of all model control points. This is a whole-park regression threshold chosen after measuring the scene. Roof lean, sampling at roughly 0.33 m per pixel, manual picking and simplified shapes can all affect these values. The checks use imagery also consulted during design. They neither establish survey-grade accuracy nor validate elevations.
