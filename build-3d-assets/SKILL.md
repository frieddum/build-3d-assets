---
name: build-3d-assets
description: Create, refine, and check 3D assets from photos, sketches, or descriptions. Use for props, machinery, plants, characters, and environments in Blender, Three.js, or another 3D editor. Covers GLB delivery, proportions, joints, topology, UVs, materials, and lighting. Useful when a model looks too simple, looks plastic, or only matches from the front. Skip for a standalone 2D illustration.
---

# 3D Workshop

Identify the features that make this particular subject recognizable and what the viewer needs to do with it. Keep an editable construction until the asset passes inspection in its intended environment. Respond in the user's language.

## Choose an approach

- In an existing scene, inspect units, axes, collections, materials, and the entry point. Edit a working version of the requested objects. A clean background process is useful for isolated tests.
- Choose an editable source suited to the deliverable. For an orbitable object without other requirements, provide a GLB and the source script or project. Consider deformation for characters, thickness and connectivity for printing, and projected size and frame time for interactive work. Respect intentional stylization.
- Use available local tools. The included Python library handles parametric forms. For Blender, use its available interface or a background process. Port the construction and validation methods to other environments as needed. The package works independently of online services, accounts, and other skills.
- Ask one focused question if a consequential choice cannot be inferred. For reversible choices, use a reasonable assumption and disclose it if it affects the result. Physical scale inferred from a photo without a known measurement is approximate.

## Workflow

1. **Study the reference.** Mark the key view, main axis, extremes, distinctive gaps, contacts, and a few unique features. For a written brief, establish proportions and one defining shape. See [Reference matching](references/matching.md) for cameras, masks, and ambiguous areas.
2. **Choose a construction for each part.** Block out the major forms and spaces between them. Check the profile, back, and three-quarter views without texture. Then refine cross sections, fit, edge thickness, and secondary relief. Read [Building the form](references/modeling.md) for techniques and common failure modes. For living forms, faces, clothing, and motion, see [Organic forms and characters](references/organic.md).
3. **Develop the surface.** Identify the material and finish from the reference. Decide which cues to preserve or simplify for the requested style. Separate pigment, relief, and reflection. Reimport the asset, inspect clay and unlit base color, then rotate it under different lights. See [Materials, UVs, and lighting](references/surface.md).
4. **Inspect actual renders.** For each visible defect, identify the angle, location, likely cause, and correction. Fix the main issue, repeat the shot with the same camera, and inspect an adjacent view. Verify that the improvement survives export. Work through correctable discrepancies that matter at the intended viewing scale.
5. **Deliver a usable asset.** Reimport the final file and check materials, attachments, and the interactions you claim to support. Apply the relevant [delivery checks](references/delivery.md). Show the most informative angle and, where possible, a second view that reveals depth. Link the model and editable source. Summarize the tests performed and meaningful limitations. Say explicitly when you have only verified file structure.

## Included tools

Paths are relative to the skill folder. Read the [tool guide](references/tools.md) before first use for commands and limitations.

| Task | Tool |
|---|---|
| Build a surface of revolution, handle, curved profile, or varying cross section and save a GLB | [forms.py](scripts/forms.py) |
| Check setup with an editable hollow pitcher, spout, fluting, and handle | [demo.py](scripts/demo.py) |
| Explore offset sections, pattern, and a scalloped lampshade rim | [lamp.py](scripts/lamp.py) |
| Reconstruct a pine cone from one photograph using scale annotations, relief, and UVs | [Pine cone walkthrough](references/pine.md) |
| Check indices, degenerate faces, seams, normals, textures, and morph extremes | [mesh_audit.py](scripts/mesh_audit.py) |
| Decode embedded maps, check channels and inspect roughness and normal ranges | [material_audit.py](scripts/material_audit.py) |
| Reimport a GLB, inspect joints, and render seven standard views or a custom view with and without materials | [review_blender.py](scripts/review_blender.py) |
| Measure the mismatch between two registered silhouettes and locate the worst regions | [compare.py](scripts/compare.py) |

Run the tools independently. Use the project's own tools where they already cover the task. Save results in the project outside the skill directory. Preserve the folder structure when distributing the package. Consult [method references](references/sources.md) for deeper treatment of individual techniques.

## Issues to resolve before delivery

- If the subject loses its likeness when the camera turns or textures are disabled, check the profile, depth, holes, and back.
- If recognizable primitives and uniform rounding obscure the intended construction, rebuild the cross sections.
- If material hides a defect, a part floats, a joint drifts, or a distinctive notch is filled, correct the geometry and attachment.
- A polygon count, a passing script, or a single flattering angle gives limited evidence. Test the views and actions the user will actually see.
