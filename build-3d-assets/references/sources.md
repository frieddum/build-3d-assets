# Methods and further reading

These resources describe individual techniques. You can use 3D Workshop independently. The scripts in this package were written for it and contain no code copied from the repositories below.

## Matching a photograph

| Reference | Application to [reference matching](matching.md) |
|---|---|
| [1Pio · Blender Workbench](https://github.com/1Pio/blender-workbench) | Compare outlines and projected landmarks region by region. Check whether camera placement explains the mismatch. |
| [majidmanzarpour · Blender Image to 3D](https://github.com/majidmanzarpour/blender-game-skills/blob/main/skills/blender-image-to-3d/SKILL.md) | Lock the camera, compare silhouette and width profile before detailing, and mark inferred regions. |
| [colinurbs · Reference Modeling](https://github.com/colinurbs/claude-modeling-skills/blob/main/skills/reference-modeling/SKILL.md) | Check how section depth changes. After correcting one view, revisit the others. |

## Construction and topology

| Reference | Application to [form construction](modeling.md) |
|---|---|
| [Scenario Labs · Hard Surface](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-hard-surface/SKILL.md) | Diagnose disappearing bevels after a cut. Check short edges and kinks in highlights. |
| [Rwijngaarden · Hard-Surface Modeling](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-hardsurface-modeling/SKILL.md) | Account for object scale when choosing bevel width. Coordinate Boolean operations, rounding, and normal adjustments. |
| [Rwijngaarden · Retopology & UVs](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-retopology-uv/SKILL.md) | Route loops for deformation, hide seams, and leave padding between UV islands. |

## Organic forms and movement

| Reference | Application to [organic forms and characters](organic.md) |
|---|---|
| [Scenario Labs · Sculpting](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-sculpting/SKILL.md) | Establish cheek and jaw planes. Check large forms in clay before adding fine creases. |
| [EL4CTEO · Sculpting](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-sculpting/SKILL.md) | Select remeshing techniques for the detail scale and account for brush limitations in background mode. |
| [ifBars · Blender Character Workflow](https://github.com/ifBars/blender-agent-studio/blob/main/plugins/blender-agent-studio/skills/blender-character-workflow/SKILL.md) | Inspect clothing fit, accessories, and volume during bending and twisting. Recheck key poses after export. |
| [nicksonthc · Procedural Vegetation](https://github.com/nicksonthc/ghibli-threejs/blob/main/skills/threejs-procedural-vegetation/SKILL.md) | Group vegetation, simplify distant foliage, and inspect shadows from alpha-cutout leaves. |

## Materials and lighting

| Reference | Application to [materials, UVs, and lighting](surface.md) |
|---|---|
| [Scenario Labs · Texturing and Shading](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-texturing-shading/SKILL.md) | Separate the base material from surface variation. Match mask scale to the size of wear marks. |
| [EL4CTEO · Physically Based Materials](https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-pbr-materials/SKILL.md) | Distinguish color maps from linear data. Check ORM channels and normal-map orientation. |
| [Scenario Labs · UV Unwrapping and Baking](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-uv-baking/SKILL.md) | Inspect density and distortion using a checker pattern. Fit the baking cage when transferring relief. |
| [Scenario Labs · Lighting and Rendering](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-lighting-rendering/SKILL.md) | Lock the camera and add key, fill, and rim lights in sequence. Check tone and silhouette. |

## Validation and export

| Reference | Application to [validation and delivery](delivery.md) |
|---|---|
| [Rwijngaarden · Asset QA](https://github.com/Rwijngaarden/blender_skills/blob/main/skills/blender-asset-qa/SKILL.md) | Combine multiple views with checks for normal issues, degenerate faces, open edges, and detached parts. |
| [nicksonthc · Blender to GLB for Three.js](https://github.com/nicksonthc/ghibli-threejs/blob/main/skills/threejs-blender-glb-pipeline/SKILL.md) | Align axes, units, and attachments. Inspect dimensions, UVs, and parent transforms in the web scene. |
| [Blender Manual · glTF 2.0](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) | Check supported material configurations and channel packing. Allow for vertex splits at UV seams and sharp edges on export. |
