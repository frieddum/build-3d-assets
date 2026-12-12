# Materials, UVs, and lighting

## Isolate the cause

Prepare three matching views. Use matte gray to inspect shape alone, unlit base color to judge pigment, and the final material under a large white light moving across an edge. Keep the camera fixed. If a line already looks too uniform in gray, adjust geometry. If the color is convincing but the highlight looks plastic, inspect roughness, normal orientation, and the environment.

## Physical layers

Start with the intact surface. Identify the substrate, manufacturing process, grain direction, and most distinctive contact area. Some objects need no wear. Test a patch at the intended magnification.

| Surface | Distinctive cues | Check |
|---|---|---|
| Glazed ceramic | Thick rounded lip, smooth glaze, a subtle shift in recesses, exposed clay foot | A long highlight changes width continuously across the shoulder |
| Painted metal | Dielectric coating with a separate conductive layer visible at chips | Paint and exposed metal respond differently to the same light |
| Dry wood | Fibers run with growth, end grain cuts across them, cracks follow the structure | Grain continues across a bevel and changes pattern on the cut |
| Matte fabric | Large folds, thread direction, soft grazing response, hem | Weave stays stable as the camera pulls back |
| Glass | Inner and outer boundaries, rim, reflected environment, contrast behind the glass | Compare the center and rim against light and dark backgrounds |
| Skin and leaves | Local roughness, varying thickness, scattering or transmission in backlight | Ears, thin edges, or veins remain legible as the light moves |

Roughness controls the spread of reflections. In a metallic/roughness workflow, exposed metal typically has metallic near 1. Most paint, wood, ceramic, and skin have metallic near 0. Intermediate values can represent mixed coverage within a pixel. Match the topmost visible material. A neutral reflective metal can look black in an empty environment.

Separate irregularities by scale. Use geometry for silhouette breaks and deep recesses. Use a height or normal map for fine relief that changes reflection direction. Put fading and pigment in base color. A greasy fingerprint may need only a roughness change. Avoid duplicating one frequency band in displacement and normals. Using identical noise for three channels creates correlated patches that read as random grime.

## UV layout and baking

1. Place seams out of the main view. Cut a tube lengthwise and inspect its ends. Distinguish UV splits from normal splits. For tangent-space normal baking, a hard edge usually needs a UV split.
2. Inspect a numbered checker grid around the whole asset. Check order, stretching, and cell size. Set texel density for the closest view. A 10 cm patch spanning 400 pixels suggests a starting density of 40 pixels per centimeter at 1:1. Allow for filtering and intended zoom.
3. Leave padding between islands and dilate colors into the margins. An eight-pixel gap becomes two pixels when downsampled fourfold. Test the smallest mip levels in use against a contrasting background. Mirror only where the pattern makes sense and the tangent basis remains correct.
4. Lock the low-resolution mesh, triangulation, and normals before baking. Measure distance to the source relief. Adjust the cage so each ray reaches its own surface without hitting a neighbor. Bake close parts separately if needed. Inspect seams and bright halos under grazing light.
5. For ordinary PNG/JPEG textures, use sRGB for base color and emissive maps. Read data maps as linear, non-color data. Conventional ORM packs occlusion in red, roughness in green, and metallic in blue. In glTF, bind occlusion separately even if it shares the image. glTF uses +Y tangent-space normal maps. Convert the green channel once if the source uses the opposite convention.
6. Check the target format before transferring a procedural material. Bake unsupported nodes into their corresponding channels. Keep cast shadows and specular highlights out of base color when the asset will be relit.

## Light the form

Begin with a legible silhouette and one large source above and to the side. Move it until a bright band reveals how the main surface turns. Vary the source's apparent angular size to control softness. Use fill to hold shadow detail while retaining contrast. Add a rim where a specific edge gets lost. A dark reflection card next to a bright one can define metal more clearly than another lamp.

Check grayscale, thumbnail, and close-up views. The strongest contrast should support the subject. Look for a gap between the base and its contact shadow. Fix any floating geometry before tuning the shadow. Hold exposure, tone mapping, and framing constant across versions. Run a separate material test with a different light angle and source size.
