# Museu de les Ciències, València

Run `blender -b -P museu.py` to regenerate the original procedural GLB and render. The ground, sky and camera are excluded from the GLB. The model uses metres. In Blender, +X points southeast and +Y points northeast toward the Turia. Place the origin at (209.94, 53.72, 0) in the shared scene. The lower plaza at Calatrava's −7 m datum is the local zero. The main northern promenade stands 7 m above it, the southern balcony 17.4 m above it.

## Geometry and evidence

- [F. J. Sanchis, UPV thesis, printed pp. 251–263](https://riunet.upv.es/bitstream/10251/31662/1/TESIS%20FJ%20SANCHIS.pdf#page=263) describes a 241 × 104 × 53.5 m building, a roof of 21 repeated modules and 20 glazed curtain bays. The model includes stairways and terraces beyond the nominal width. [CACSA](https://cac.es/arquitectura/) rounds the height to 54 m.
- [Calatrava's published design](https://informesdelaconstruccion.revistas.csic.es/index.php/informesdelaconstruccion/article/download/688/773/1228), especially Figs. 3, 6 and 7, informs the elevation, 10 m frames, five tree piers on 40 m centres, 30 × 5 m entrance arches, end trusses, inclined screen and decks.
- The [OpenStreetMap building relation](https://www.openstreetmap.org/relation/14693200) anchors the scene placement. © OpenStreetMap contributors, ODbL. [IGN/CNIG](https://centrodedescargas.cnig.es/CentroDescargas/) elevation data and PNOA orthophotography informed the roof and deck profile. See site attribution for dataset details.
- In the shared IGN sample, approximate median surface heights at relative transverse coordinates −30, −20, −10, 0, +10 m are 33, 39, 44, 47, 49 m. A quadratic profile approximates the roof between folds. The maximum measured height of any given fold is sensitive to raster resolution.

The roof and glazing curves, member cross sections, exact end inclination, stair count, gallery interiors and colours are estimated. The trusses and concrete supports are a visual reconstruction. No engineering drawings, photographs or textures are embedded. This is an exterior study for map use, unsuitable for construction or accessibility measurements.

## Detailed exterior pass

The [UPV analysis of the end portal and piers](https://riunet.upv.es/bitstream/10251/31662/1/TESIS%20FJ%20SANCHIS.pdf#page=280), printed pp. 269–277, informs the conical spandrels between the segmental arches and the faceted branching interior structure. The two gables use the same portal approximation. The service door is static. The model also includes the folded roof trusses, glazing rails, stairs and terrace railings. The standalone render shows the southern approach and a second view, `museu-preview-north.png`, shows the glazed façade.

## Access checks

The southern parapet and rails end before the two stair flights. The centre handrail starts below the landing. Both side terraces have estimated recesses around their inclined buttresses. These openings are visual approximations pending measured plans. Run `blender -b --python-exit-code 1 -P museu-check.py` to test the exported GLB. The test checks stair clearances at five heights, verifies the landing surfaces below, and checks for both the terrace openings and the adjacent solid slabs.
