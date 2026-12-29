# Carbon review and decisions

> Historical record. See [current changes](UPDATES.md) for subsequent geometry and validation updates.

[Carbon’s follow-up](review/carbon/followup.md) passed the revised exterior study. The detailed campus contains 648,542 triangles and the distant version contains 173,194. Both passed the cross-model surface check.

The [initial assessment](review/carbon/first.md) and [focused review](review/carbon/focused.md) address the earlier version. The current model is an exterior study in metres. The detailed geometry, transparent surfaces and distant variants still need an OpenCities renderer test before integration.

- [Site and Pont de l’Assut](site-carbon.md) covers the street cutout, stairwells, approach and new junctions. The site bank now supplies the buried end of the bridge. Only the exposed edges of the raised layers retain caps at that joint.
- [Museu and Umbracle](museu-carbon.md) documents the dry stair runs, garden and shared walls. Use the site together with the Umbracle.
- [Palau and Àgora](palau-carbon.md) covers the revised supports, slab elevations, end panels, crown and mesh orientation.
- L’Hemisfèric now centres the 32 m sphere on the pool plane. The [architect's description](https://prod.calatrava.com/motion/ciudad-de-las-artes-y-de-las-ciencias-valencia.html) and [operator dimensions](https://cac.es/arquitectura/) support a hemisphere. A photograph with the upper part obscured by the lid does not establish a centre 4.5 m underwater. The tapered end supports follow the shell with finer sampling. The side photograph shows daylight beneath the nose, so that opening remains. The exact support curves and sphere datum are estimates.
- The four distant substitutions reduce tessellation and fine detail. The other models keep their original detail. Material boundaries and hard normals can require split vertices. These meshes are intended for rendering, with some open and intersecting parts. They are unsuitable for fabrication. The three assembled views use 32 samples and denoising. The glass remains translucent and may sort differently in other viewers.

## Verification

Run the [rebuild instructions](README.md). The [cross-model scan](contacts.py) tests positive-area overlap of near-parallel triangles from different components of the detailed GLB, including inclined faces. Both faces must be within 2 cm of the other plane. An empty [detailed result](contacts.json) or [distant result](contacts-distant.json) means no such pairs passed the test. This does not exclude arbitrary solid intersections.

The integrity checks compare the assembly to the separate exports, perturb each landmark by 5 m and 3° independently, and check central heights and mapped coverage. These catch assembly errors. They cannot establish the true position of a misplaced source model. See [levels](levels.md) for the raster comparison and unresolved datums.

## Additional [independent review](review/carbon/direct.md)

The western arcade now has continuous height adjustment below the old threshold. The exported front and rear profiles of all 19 arches pass a monotonicity check from each end to the crown.

[Plan probes](plan_probe.py) found limestone, paving or park at all 1,460 one-metre cell centres beneath the Museu's notched northern end plates. There was no basin at those samples. The elevated terrace remains, with access and detailed grade transitions unresolved. At the Palau, 64 of the 120 planted centres show garden or olive material from directly above. The shell obscures part of the planting. The aerial alone does not determine a larger shell opening. We kept the fitted shell.

Apparent roof colour depends on illumination. The current materials are approximations. Fine edge shading, terrace access, and the precise extent of the roof glazing remain candidates for closer photographic comparison.

## Follow-up notes

The four circular planter centres south of Àgora are 13.06, 7.30, 7.26 and 13.10 m from the nearest mapped pool boundary, measured to the closest point on any segment. A radius of 2.52 m and coping half-width of 0.225 m leave ample clearance. The reported clip did not reproduce. The Palau rims retain their smooth shading pending closer visual comparison. Test the Hemisfèric glazing for sorting in the target renderer.
