# Ciutat de les Arts i les Ciències · València

[Explore the live model](https://ciutat.arivibes.com/). Run `python viewer/web.py` to build the four public files in `dist/`. Use `bash deploy.sh --dry-run` to check the build and `bash deploy.sh` to publish with the authenticated Cloudflare CLI. Only the HTML page, social preview image and two compressed models go online.

The viewer follows browser language preferences for Spanish, Catalan (including Valencian) and English, with English as the fallback. The © Sources button opens the map attribution and reference links.

Open **[Valencia.html](Valencia.html)** directly in a modern WebGL 2 browser for an offline guided flight or free exploration. Both models are embedded. Press ? for controls and model detail, 0 to reset, or 1–7 to visit a landmark. Left-drag to orbit, right-drag to look around, and use middle-drag or Shift + left-drag to pan. Scroll, pinch or use + and − to approach the orbit target and continue through it. The default is Fast. Press ? to choose Precise, Fast or Faster for pan and zoom. Press 7 for the Oceanogràfic and choose the entrance, restaurant, aviary or dolphinarium. Press T at the Palau (1), Hemisfèric (2), Umbracle (4) or Àgora (6) to inspect the [trencadís](trencadis.md). This switches to full detail. Press T again to return. After regenerating both GLBs, run `python viewer/build.py` to refresh the single-file viewer.

Open **ciutat.blend** for the editable scene or **ciutat.glb** for all seven landmarks in metres. The three views are [southwest](ciutat.png), [plan](plan.png) and [reverse](north.png). The plan has southeast to the right, northeast up. Both bridges and both Oceanogràfic layers use the site frame. The other buildings retain local origins. See [site.md](site.md) for coordinates and [bounds.json](bounds.json) for placements, actual mesh bounds and triangle counts.

This is an exterior reconstruction of the [Palau](palau.md), L’Hemisfèric, the [Museu](museu.md), [Umbracle](umbracle.md), [Pont de l’Assut de l’Or](assut.md), [Àgora](agora.md) and [Oceanogràfic](oceanografic.md) with its [park and pools](ocean_site.md). The campus includes reflecting pools, paths and part of the Pont de Montolivet. The surroundings are cropped. Access routes, plantings, support details and materials are illustrative. No interior, underground level, animated mechanism or engineering use is intended.

See [current changes](UPDATES.md), [historical Carbon review and decisions](CARBON.md), [earlier review](REVIEW.md) and [elevation checks](levels.md). Open **ciutat-distant.glb** for the lighter campus. It substitutes the Palau, Hemisfèric, Museu, Umbracle and Oceanogràfic architecture at their original origins. The site supplies shared walls at the Umbracle and Assut bridge.

## Rebuild with Blender 5.3

Run from the project directory. Regeneration replaces generated scenes, exports and previews. Keep the five trencadis PNG maps, ocean_data.json and ocean_canopy.json beside the scripts. These are ready to use. The original source imagery and aquarium map download for regenerating those extracts are excluded.

```sh
set -e
python -B site_parse.py
for script in site_build ocean_site oceanografic ocean_check ocean_grade oceanografic-check ocean_preview hemisferic palau museu umbracle agora assut site_probe site_check site_preview plan_probe palau_agora_checks
do
  blender -b --python-exit-code 1 -P "$script.py"
done
blender -b --python-exit-code 1 -P museu-check.py -- --site
DISTANT=1 blender -b --python-exit-code 1 -P assemble.py
for script in assemble verify contacts integrity
do
  blender -b --python-exit-code 1 -P "$script.py"
done
blender -b --python-exit-code 1 -P contacts.py -- --distant
blender -b --python-exit-code 1 -P verify.py -- --distant
python oceanografic-ortho.py
python umbracle-check.py
python trencadis_check.py --assembly
python viewer/build.py
# Optional, requires research/campus.tif and research/surface.tif
blender -b --python-exit-code 1 -P compare.py
```

The check reimports the combined GLB and compares each component’s triangle count, mesh count and bounds with the assembled inputs. It also checks mesh validity, positive triangle area and finite coordinates. This is a detailed study. OpenCities conversion, orientation, materials, distant meshes and performance still need testing against the Valencia scene. Avoid duplicate geometry where the base map supplies water, paths and bridges.

## L’Hemisfèric

[The operator](https://cac.es/arquitectura/) gives a roof length of 100 m and dome diameter of 32 m. The apron extends beyond the roof. Following [F. J. Sanchis Sampedro, UPV, 2013, pp. 239–249](https://riunet.upv.es/bitstream/10251/31662/1/TESIS%20FJ%20SANCHIS.pdf#page=251), the roof uses a circular segment revolved around its chord. A 24 m rise, with the axis 0.72 m above water, yields a 24.76 m peak including seams.

The [operator’s gallery](https://cac.es/hemisferic/) shows the open walkway and curved glazed gates. The model depicts a static raised position. Gate curvature, hinge locations, panel spacing, end supports, handrails, dome base and deck offsets remain estimates. The thesis gives 90 m gates, while this model uses an 80 m projected glazed span plus supports. The precise gate section and end geometry need verification. The model omits the sunken gallery.

## Sources and cross-checks

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The apron, garden beds, basin outlines and registration use OSM. Preserve attribution when sharing.

Elevation and imagery © Instituto Geográfico Nacional, Spain. [IGN/CNIG terms](https://centrodedescargas.cnig.es/CentroDescargas/). PNOA Máxima Actualidad [orthophotography](https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetCapabilities) informed orientation and proportions. No photographs, reference drawings or closed map assets are embedded.

[compare.py](compare.py) samples the highest visible model surface by vertical ray at IGN grid cell centres. [comparison.json](comparison.json) reports model minus grid in metres for cells where both are at least 5 m high, and counts the unmatched cells separately. “campus” uses the normalized building raster mdsn_e025 at nominal 2.5 m. “surface” uses the 5 m mds05 surface raster minus an estimated 3 m local baseline. The latter is approximate and includes trees. Plaza and water elevations vary. These are diagnostic comparisons on overlapping returns, not a survey or independent accuracy guarantee. Sparse structures, glass, planting and overhangs limit comparisons. In particular the normalized grid for Àgora exceeds both the published fixed roof and the surface grid. We retain the 70 m fixed roof. For the Palau we use 65.7 m visible above pool level, supported by both grids and the scaled elevation. The operator’s 75 m datum remains unresolved.

The raster inputs in research/ are uncompressed little-endian GeoTIFFs from the [IGN WCS](https://wcs-mds.idee.es/mds?SERVICE=WCS&REQUEST=GetCapabilities), version 2.0.1, EPSG 4326, latitude 39.4518 to 39.46, longitude −0.3585 to −0.3475. Keep research/campus.tif and research/surface.tif for the optional comparison. Exclude reference documents, mail, private review inputs and earlier prototypes from publication. Resolve licensing and source credit before submission.
