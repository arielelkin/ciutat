# Palau de les Arts Reina Sofía

Run `blender -b -P palau.py` to recreate the exterior GLB and camera preview, plus the optional palau-distant.glb. The pool in the preview is a rendering aid. The export only contains the building. In Blender, +X points southeast along the campus, +Y northeast and +Z up. The origin lies at pool level below the centre of the paired shells. Preserve it when placing the model. The western support makes the overall bounding box asymmetric.

## Dimensions and evidence

- The [building operator](https://www.lesarts.com/en/the-building-and-how-to-get-there.html) and the [Ciutat's dedicated Palau page](https://cac.es/palau-de-les-arts/) give 75 m height. The [general guide](https://cac.es/arquitectura/) gives 73 m. These could use different elevation references. The current model instead uses 65.7 m above the pool and 87 m maximum width. The [scaled elevation in Sanchis, PDF page 231](https://riunet.upv.es/server/api/core/bitstreams/1561972f-fa2e-46d9-9e55-143df6f4c26b/content#page=231) gives approximately 65.7 m from its baseline to the crown. The IGN surface grid indicates about 64 m above the surroundings and the normalized building-height grid peaks around 67 m. The model adjusts the lower podium and upper structure separately to preserve the mirador rise. This calibration assumes that the drawing baseline is close to the pool level. The exact reference used in the published 75 m figure is unresolved.
- The Ciutat reports a 163 m envelope. Francisco Javier Sanchis Sampedro's [2013 doctoral thesis](https://riunet.upv.es/server/api/core/bitstreams/1561972f-fa2e-46d9-9e55-143df6f4c26b/content#page=232), printed pp. 220–231, describes a 172 m shell structure and gives a geometric analysis of its circular sections, lenticular plan, rounded diamond opening and 400 mm panel spacing. The model uses that 172 m structural length for the pointed shells. The 163 m figure remains unresolved.
- The published 230 m feather length is interpreted as the developed length along a nominal reference arc, nominal radius 135 m before elevation calibration, with a triangular V section. The final adjusted curves are approximate. The 61 construction segments in the thesis are distinct from the visible slats. Slot count, support positions and roof curvature are estimates.
- The model is original procedural geometry. [East end](https://commons.wikimedia.org/wiki/File:Palacio_de_las_Artes_Reina_Sof%C3%ADa_en_atardecer.jpg) and [oblique](https://commons.wikimedia.org/wiki/File:El_Palau_de_les_Arts_Reina_Sof%C3%ADa,_Valencia_-_Jan_2007.jpg) photographs guided visual checks. No photographic textures or drawing assets are included.

The glazed miradors follow the parabolic vertical surface and sloping gallery described in Sanchis pp. 232–235. The 55° slope and maximum 8.70 m rise are preserved. The terrace railings, garden, recessed glazing, diagonals and circular windows were developed as separate procedural elements, then grouped by material.

## Checks and limitations

Blender 5.3 round trip on the exported mesh yielded eight objects and 74,600 triangles. The model spans X −120.70 to +88.43 m, Y ±43.50 m, Z 0.00 to +65.70 m. Inclined supports meet the apron and the western bearing seat. The apron top sits at 0.397 m, above the 0.25 m promenade.

This exterior study simplifies the western facade, service core, terraces, glazing and miradors. The terrace and shell intersections, lateral openings and mirrored end geometries need comparison with dimensioned elevations or laser survey. The garden and circular windows are schematic. No interior, bridges or site landscaping are included.

## Roof openings and portal geometry

The paired slot bands follow the proportions visible in the PNOA orthophoto (© Instituto Geográfico Nacional). Their centrelines are about 4.29 m apart and the widest band is 1.35 m across. Each band has 58 open bays. Along 30 m of the middle of the roof, 53.67% of vertical samples at y = ±2.1 m hit a blade or slat. At oblique angles the deep reveals mask many openings. The aperture dimensions remain approximate.

The script calibrates section levels before generating cylindrical details. It checks all four 1.58 m portal radii to within 0.01 mm and tests the smooth lower shell edge for changes of slope at metre intervals. These checks only describe numerical geometry. The standalone GLB contains the source credits. Run `blender -b -P palau_agora_checks.py` to recheck both models and measure the paired roof openings.
