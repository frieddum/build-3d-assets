# Reconstructing a pine cone from one photograph

This example uses measurements and a construction specific to one natural object. The included annotations match only the bundled photograph. For another subject, measure its outlines and adapt the construction.

## Reproduce the sample

Install Python, NumPy, and OpenCV, create an output directory called `out`, and run the following from the skill folder. Substitute an absolute output directory when working from an installed skill. The last command requires Blender. Use its full path if it isn't on PATH.

```sh
python -B -X utf8 scripts/pine.py assets/Pine_cone2.jpg out/pine.glb
python -B -X utf8 scripts/mesh_audit.py out/pine.glb --closed
python -B -X utf8 scripts/material_audit.py out/pine.glb --dry-cone
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/review_blender.py -- out/pine.glb out/angles --width 0.128 --center 0 0 0 --views front,hero,back,left,right,top,bottom --mode both --size 640 --samples 6
```

Hiroshi Kumai took the [Pine cone2 photograph](https://commons.wikimedia.org/wiki/File:Pine_cone2.jpg), released under CC0 1.0. The archive includes the original 3457 × 2513 image. The photograph has no scale reference or confirmed species identification. The model uses nominal dimensions for consistent viewing.

## Read the construction

1. In [pine_marks.py](../scripts/pine_marks.py), `outline` records the visible outer boundary. The `profile` table sets reference heights at cross sections. The `plates` contours cover 46 annotated patches. Each record starts with the peak coordinates followed by polygon points. Compare sharp central patches with blurry peripheral ones. The latter have greater uncertainty.
2. [pine.py](../scripts/pine.py) maps the projection onto cross sections. It estimates the radius from the top and bottom edges at a given axial position, then translates vertical position into an angle around a body of revolution. The mapping is limited near the silhouette. Otherwise, a few pixels of error can stretch a scale around the circumference. A top view revealed this distortion in the first version.
3. Nested contours form the peak, ridge, shoulder, edge, and plate running into the core. Blurry and unseen regions reuse texture from elsewhere in the photograph. UVs anchor it to the surface. Local brightness differences contribute fine relief. Surface maps use the same donor patches with margins for filtering.
4. The back assumes a similar arrangement. Additional rows along the upper and lower boundaries and at the ends were reconstructed separately. Another angle would be needed to confirm a hidden feature. The number of modeled plates does not establish the number of scales on the actual cone.
5. [forms.py](../scripts/forms.py) connects sections and writes a static GLB. The shells overlap internally and are grouped in one display mesh. The result has no opening mechanism or individual hinges and has not been prepared as a single solid for printing.

## Relight the dry scales

[pine_surface.py](../scripts/pine_surface.py) builds three maps. Its settings are an interpretation of dry wood for this specimen. One photo cannot separate pigment, relief and lighting exactly.

- The sRGB color map compresses broad light and shadow variations, softens bright tips and retains local marks. A little procedural grain restores texture where the photo is soft. The original photograph stays available for inspection.
- Local contrast and fine creases vary the roughness. The green channel spans roughly 0.78–0.97 with a factor of 1. Blue and the metallic factor are zero. The normal map adds finer pores and fibres at a scale of 0.75. The viewer derives tangents from the UVs.
- Vertex tint includes a contact estimate from 48 viewing directions. It darkens sheltered roots independently of the position of the studio light. This approximation stays fixed when the light moves.

Reimport the GLB and rotate it under soft daylight, a studio key and grazing light. Inspect the ridge, gaps and reverse side. The [surface checklist](surface.md) explains how to isolate highlights baked into a photo. The dry-cone audit checks the maps and factors. It cannot certify a visual match.

## Check the fit

The camera command above corresponds to a crop centered at (1520, 1180) in the source image, with a square width of 2560 source pixels. For an N × N mask, map an outline point to pixels using `(point − center) × N / 2560 + N / 2`. Use `compare.py` to compare the white silhouette on black with the alpha channel of `front-clay.png`. The manually traced bottom edge partly merges with its shadow. Inspect three major peaks, the side profile, both ends, and the changes during rotation. A matching outline in one view constrains only part of the surface.
