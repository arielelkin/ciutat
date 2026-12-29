# Ceramic cladding · València

The detailed GLBs contain four original glaze colours and a shared tangent-space normal map. These are procedural studies of broken tiles. Individual fragments, their positions, joint dimensions and glaze colours are approximations. The design contains no photographic textures or map imagery.

## Where the mosaic appears

| Surface | Evidence and scope |
|---|---|
| L’Hemisfèric | White on the outside of the projection dome. The [construction account, TECNO 35, pp. 22–23](https://media.ohla-group.com/wp-content/uploads/2022/11/17135520/Tecno-35-Septiembre-1999.-LHemisferic.-Valencia.pdf#page=23) describes factory fragments on mesh, with white flexible mortar. The outer roof, white concrete tripods and steel members retain separate finishes. The report gives 30 m for the concrete vault. The model retains the 32 m nominal dome dimension in the [Ciutat guide](https://cac.es/arquitectura/). |
| Palau de les Arts | The [Ciutat's coverage report](https://cac.es/mas-de-20000-metros-cuadrados-de-trencadis-recubren-el-palau-de-les-arts-reina-sofia/) identifies the two lateral shells, some walls, internal finishes and site works. The model isolates the paired white shells from the steel feather, piers and trim. The outer faces use a brighter white glaze. The returns and inner shells use plain white paint. The theatre interior and individual stage-house walls are outside this material study. |
| L’Àgora | Cobalt ceramic on the lower opaque envelope including the pointed ends. The [construction description in CERCHA 154](https://www.cgate.es/cercha/pdf/154.pdf#page=67) distinguishes the tiled panels from the upper solar glazing. [Valencia Plaza](https://valenciaplaza.com/valenciaplaza/a-vueltas-con-el-trencadis) describes the colour. The exposed props and ridge trim keep their steel finishes. |
| L’Umbracle | The [Ciutat's account](https://cac.es/vegetacion_mediterranea/) confirms blue trencadís on parking ventilation cones and distinguishes the steel arches. The [installer](https://crisan.es/producto/trencadis/) confirms work at this building. [Exterior observations](https://wohnmobil-reiseblog.de/valencia-umbracle.html) describe both blue and white conical elements. The model uses white on the two large stair turrets and light blue on the small ventilation forms and terminal tile discs. The precise split between colours and which vents are exposed need local verification. |
| Museu de les Ciències | The [installer](https://crisan.es/producto/trencadis/) confirms trencadís work at the museum. Its exact coverage on the simplified exterior is unresolved. The model leaves the existing white structural elements plain. |
| Bridge and other public space | No blanket ceramic finish was added to white steel, concrete or paving. The specific boundaries of the mosaic on circulation and pool edges need detail photographs. |

## Fragment scale and texture behaviour

The [manufacturer’s size catalogue](https://www.trencadis.es/en/catalogue/sizes/) offers combinations of graded pieces and relates size to curvature. The [product catalogue](https://www.trencadis.es/wp-content/uploads/2023/06/Catalogo-de-productos_Trencadis-Innovacion.pdf) illustrates angular fragments with eased corners. Both guided the design. No catalogue photographs are used as textures. The target width of 6–7 cm comes from the project brief. Joint width and colour are visual estimates.

A single seamless square contains 1,290 pieces, including 458 triangles and 832 quadrilaterals. The generator scatters points with a minimum spacing, triangulates periodic copies, removes selected diagonals and keeps the intersections sharp to avoid blobs of grout. The edges wrap through the image boundary. Colour, relief and tilt vary by shard. All of this runs once when baking the maps. No individual tiles are meshed or generated during navigation.

Each surface uses the same 1.75 m repeat. The [bake log](review/glaze/maps.log) measures fragment widths after subtracting a 1.1 mm inset from each side of the joint. The width of each convex shard is its mean caliper width over all directions, equal to perimeter divided by π. The median is 65.2 mm and the 10th and 90th percentiles are 47.6 and 78.4 mm. Individual fragments vary. The [wrap test](review/glaze/seams.log) compares transitions across the image edges with those within each map.

The portable GLBs use single-sided ceramic materials. The viewer and editable Blender scenes show plain linings on reverse faces. The [inspection rays](review/glaze/rays.log) hit the outward-facing sides at all four presets.

The five 1024 × 1024 PNGs are embedded. The coloured maps use sRGB. `trencadis-normal.png` is linear tangent-space data. Use repeat sampling on `TEXCOORD_0` with mipmaps. Derive tangents from the UVs where the renderer requires them. The glazed material is dielectric, with roughness 0.31. Distant variants use an average colour. Àgora shares its detailed GLB across both scenes.

The dome uses three azimuthal charts bounded by meridians. The Palau follows the longitudinal and transverse arcs of the shells. The larger Umbracle cones unroll into sectors. The remaining panels use near-normal planar projections. Curved surfaces distort some shard shapes. Adjacent projection charts may cut across a tile. Repetition becomes visible on long walls at grazing angles.

## Rebuild and verify

The existing PNGs suffice to rebuild the buildings. Regenerate the maps only when changing the ceramic pattern. Use Blender's bundled NumPy.

```sh
blender -b --python-exit-code 1 -P trencadis_tiles.py
for building in hemisferic palau agora umbracle
do
  blender -b --python-exit-code 1 -P "$building.py"
done
python trencadis_check.py
blender -b --python-exit-code 1 -P trencadis_preview.py
```

After rebuilding both campus variants, run `python trencadis_check.py --assembly`. This checks the embedded PNG bytes, active material links, neutral base factor and UV edge lengths. Median texture metres per model metre ranged from 0.981 to 1.007 across all five detailed materials. The two close-up renders, [Palau](trencadis-palau-preview.png) and [Àgora](trencadis-agora-preview.png), use the reimported GLBs with oblique light chosen to reveal the joints.

## Hemisfèric dome projection

The three 120° charts meet on meridians at 0°, 120° and 240° measured from local +X toward +Y. Their centres are 0.49 radians above the equator. The radial function interpolates between equal-area and stereographic projections. The dome bypasses the planar fallback, so the join positions are deterministic. These are texture cuts, not measured construction joints. Shards may be interrupted along the three meridians.

The validation script compares both endpoint UVs across coincident 3D edges after reimporting glTF data. It measures the singular values of the UV Jacobian in a local orthonormal surface basis for all 6,048 triangles. The scale values include the 1.75 m repeat. Anisotropy is the ratio of larger to smaller singular value. A value of 1 indicates undistorted shape.

| Dome metric | Previous chart | Three charts |
|---|---:|---:|
| Total UV seam length | 111.387 m | 72.480 m |
| Horizontal UV seam length | 99.307 m | 0 m |
| Min–max directional scale | 0.7669–1.3164 | 0.9505–1.1774 |
| Median anisotropy | 1.1224 | 1.0730 |
| Maximum anisotropy | 1.7165 | 1.1966 |

The check rejects additional seams, a displaced meridian, any horizontal seam, anisotropy of 1.25 or more, and directional scale outside 0.90–1.20. The distant asset retains its average-colour material.
