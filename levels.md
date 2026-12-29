# Elevations and uncertainty

The model uses the reflecting pools as local zero. The Spanish IGN [surface raster](https://wcs-mds.idee.es/mds?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=mds05&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326&SUBSET=Lat(39.4518,39.46)&SUBSET=Long(-0.3585,-0.3475)&FORMAT=image/tiff) has a nominal 5 m grid and integer metre values. The level near the centre of the northern promenade and the lower axial path is about 3 m in this grid. We subtract 3 m throughout. The original 5 m offset biased the comparison. Differences in vertical reference, local relief, mixed pixels and survey date remain unresolved.

The initial flat 8.5 m deck placed the street and most approaches too high. [levels.py](levels.py) assigns the Umbracle podium 7.25 m, slopes down to a southern road at 5 m and eases down to the western terrace at 6.25 m. Montolivet rises to 8.85 m and the Assut road rises from 5 to 9 m then falls to 4 m. These are fitted exterior levels. The short slope south of the podium represents a change of level, without kerb or ramp detail. The 8.5 m construction plane in the site generator is adjusted before export.

| Sample area | Cells | Median model minus surface, m |
|---|---:|---:|
| North promenade | 33 | +0.25 |
| West esplanade | 50 | +0.25 |
| West Umbracle deck | 17 | +0.25 |
| East podium | 30 | +0.25 |
| Southern road | 71 | 0.00 |
| Montolivet road | 115 | −0.15 |
| Assut carriageways | 296 | +0.03 |

These are in-sample median residuals on selected hard surfaces. They cannot establish accuracy at individual points. The larger differences over buildings include effects of roof slope, overhangs, vegetation and glazing. The separate [normalized building grid](https://wcs-mds.idee.es/mds?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=mdsn_e025&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326&SUBSET=Lat(39.4518,39.46)&SUBSET=Long(-0.3585,-0.3475)&FORMAT=image/tiff) has no usable returns above the 5 m comparison threshold over the Assut deck. The surface grid misses most of its slim pylon. Use the documented rise above the road for that structure.

See [comparison.json](comparison.json) for all sample counts and signed percentiles. The sampling window for each landmark comprises points in its mapped footprint and points whose uppermost model hit is that landmark. The two sides of the comparison are counted independently at a 5 m threshold. A grid-only point means the raster met the threshold but the landmark was absent, obscured or lower. Model-only points include empty raster returns. The raster files are cropped to the coordinates in the README.

For the normalized grid, campus.umbracle reports height above the +7.25 m podium. The pool-based alternative remains in campus.umbracle_pool_reference. The choice of local terrain beneath this elevated garden is uncertain. The separate surface comparison retains the pool reference.
