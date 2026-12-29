# Museu and Umbracle review decisions

> Historical record. See [current changes](UPDATES.md) for subsequent geometry and validation updates.

## What changed

Both southern museum flights now run from the 17.4 m balcony to the +0.25 m paved apron. Each side uses one continuous flight with 99 treads and risers, a sloping underside and a short solid foot. The upper landing is clear of the railings. The stair count is an estimate. Site paving under both flights belongs to the site model.

The Umbracle garden stays at +7.25 m. The two parking staircases descend to the promenade with 48 treads and one final rise on each side. The parking block extends about 5 cm below the plaza, and the outer posts are inset to avoid the neighbouring terrace. The site provides the street wall at local Y = −18.37 m and the two end walls at local X = ±180 m. The standalone podium therefore has open ends and an open rear wall. Test this model in the assembled scene.

The detailed arches have a centred 21 mm web and 29 mm flanges. These are visual approximations. The original upper and lower inner flange points had opposite vertical signs, so they were distinct. The web was off-centre. Explicit triangles now join the web to each flange on both end caps. During generation, the summed area of each cap is compared with two 256 × 29 mm flanges plus a 21 × 220 mm web. A separate export test rejects zero-area triangles and exact duplicates regardless of winding.

The museum uses opaque tinted low-roughness glass to avoid sorting artefacts in real-time viewers. This sacrifices interior visibility. Identical vertex positions are shared within each museum material before export. Rendering normals can still split them in glTF. The model uses solid colours without textures, so it has no UV channels. Blender standalone previews use denoising with 32 samples.

## Verification

Run the following from the project directory after rebuilding the three models.

```sh
blender -b --python-exit-code 1 -P museu-check.py -- --site
python umbracle-check.py
```

The first command checks 90 horizontal museum stair-head rays, 54 landing heights, solid and open terrace controls, and both lower risers. The optional `--site` loads the site and Umbracle together with the museum. It checks 40 points on the two causeways and all 96 spiral stair treads in world coordinates. This is a geometry check. It cannot certify accessibility or navigation.

The second command checks the four standalone GLBs, including their copyright fields, every triangle area and all 109 arch crests. The maximum chord sag for parabolic centrelines is 15.78 × (2 × span / 20)² / 4, using a span factor of 1 or 0.866. Sorted coordinate triples already catch reversed exact duplicates. The test does not detect every near-overlap.

| Asset | Close triangles | Distant triangles | Reduction |
|---|---:|---:|---:|
| Museu | 114,662 | 14,014 | 87.8% |
| Umbracle | 233,626 | 40,474 | 82.7% |

The distant museum keeps the roof folds and principal structural members. It substitutes an incline for each flight, simplifies the glazing and omits fine steelwork and beam caps. Use the close version at walking distance. The generator produces both versions. Performance in OpenCities remains unmeasured.
