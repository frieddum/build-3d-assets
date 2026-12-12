# Materials, UVs, and lighting

## Read the reference

Compare a broad face, an edge, and a recess on the same part. Trace the grain and look at the width and continuity of reflections. Use a second angle if available to distinguish a stain from a shadow. For realism, match the variation between these areas. For stylization, decide which cues to exaggerate or simplify and keep those choices consistent. Values inferred from a single photo are estimates.

**Dry pine cone.** Look at a scale's exposed tip, fibrous face, and overlap. Build the lifted edge in geometry. Follow the fibers with shallow relief and vary roughness in small patches where the surface changes. Keep the dry areas broadly matte. Give a narrower highlight to a spot of resin only if the reference shows one. Let the overlapping scales cast their own shadows.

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

If a photograph supplies the color, mask obvious highlights and cast shadows first. Estimate the lighting gradient on a patch of similar pigment and correct it gently in linear color. Preserve grain, stains, and real changes of hue. Reconstruct clipped spots from nearby matching material and mark them as inferred. A dark patch alone is weak evidence of a depression.

## Light the form

Begin with a legible silhouette and one large source above and to the side. Move it until a bright band reveals how the main surface turns. Vary the source's apparent angular size to control softness. Use fill to hold shadow detail while retaining contrast. Add a rim where a specific edge gets lost. A dark reflection card next to a bright one can define metal more clearly than another lamp.

Check grayscale, thumbnail, and close-up views. The strongest contrast should support the subject. Look for a gap between the base and its contact shadow. Fix any floating geometry before tuning the shadow.

## Check the exported asset

Reimport the final file in the target viewer or editor. Keep camera, exposure, and tone mapping fixed for each comparison. The bundled Blender review script offers clay and material renders. Set up the other passes in the editor.

1. **Clay and unlit.** Matte gray isolates shape and edge rounding. View base color alone without lighting or ambient occlusion. A fixed glare spot or a directional shadow here points to lighting baked into the texture.
2. **Turn under three lights.** Rotate the asset under diffuse daylight to check color, a large studio light to judge highlight width, and a grazing light to reveal seams and relief. Stop the turn and move the light across the same patch. Pigment stays put while the reflection travels.
3. **Trace plastic shine.** If the same glossy strip runs across every surface, first check the light's apparent size. Toggle the clearcoat and normal map separately. Verify roughness channel, color space, and strength after import. Compare a small corrected area with the original at the intended zoom before changing the whole asset.
