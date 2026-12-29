# Palau and Àgora exterior review

> Historical record. See [current changes](UPDATES.md) for subsequent geometry and validation updates.

I tested the concerns in the initial and focused reviews against the generators and reimported models. Reproduce the checks from this directory with these commands.

```sh
blender -b --python-exit-code 1 -P palau.py
blender -b --python-exit-code 1 -P agora.py
blender -b --python-exit-code 1 -P palau_agora_checks.py
```

| Export | Meshes | Triangles | Lowest / highest local Z in metres |
|---|---:|---:|---:|
| Palau | 7 | 74,600 | 0.000 / 65.700 |
| Palau distant | 5 | 14,700 | 0.000 / 65.684 |
| Àgora | 7 | 33,870 | −0.150 / 70.143 |

## Palau

- Reimporting the original GLB showed the lowest vertices on the apron rakers at −1.39 m. The western ties reached approximately −0.52 m. Downward site rays around the ties hit limestone at +0.25 m. The revised rakers and vestibule bars terminate inside the apron, with planar ends. Four western ties now terminate at +0.60 m within a small support seat whose top is +0.65 m. This bearing detail is an inference. Its exact dimensions require drawings.
- The previous interior cylindrical slab bottom was at +0.248 m, almost coincident with the +0.25 m limestone. That hidden cap is now at +0.144 m. Both GLBs are checked for horizontal formwork within 2 cm of the promenade.
- The distant variant uses coarser shell grids and terrace sections, a continuous feather and simplified supports. Railings, slot bands, tiny window details and planting disappear. The model retains the same XY extents, with a crest difference below 2 cm. Use it only at a distance where these elements are subpixel. No viewer-specific switching distance has been measured.
- The observation gallery at 7 m is not enough evidence for a new bridge to the east. No elevated walkway or new western basin was added. The existing height datum and interior simplifications remain subject to the limitations in [palau.md](palau.md).

## Àgora

- The sealed floor moved from local 0 to −0.10 m under the +0.25 m campus plaza. The sill stays at the glazing base. The 80 stepped white trims now have independent front and back faces with closed returns. The external face of each trim is oriented away from the building centre. The ridge strip uses the glass material under the existing transverse members.
- The recessed side return sits at constant Y. Its normal is therefore parallel to Y, so the review's claim of a zero Y component was incorrect. Explicitly oriented returns and reimport checks now verify every directed edge at 0.1 mm coordinate precision. There are zero boundary edges, non-manifold edges, mismatched directed edges and duplicate triangles. This test does not rule out geometric intersections between separate closed parts.
- The model now reuses vertices per material and fixes quad diagonals before export. The faceted ceramic end panels remain because the [end view](https://commons.wikimedia.org/wiki/File:Ágora,_Ciudad_de_las_Artes_y_las_Ciencias,_Valencia,_España,_2014-06-29,_DD_44.JPG) and [oblique view](https://commons.wikimedia.org/wiki/File:Àgora_06112010.jpg) show broad smooth end areas beyond the last exposed props. The glass remains an opaque approximation. The model uses solid materials without texture maps or UV coordinates.
