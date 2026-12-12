# 3D Workshop

[Download the Codex skill](https://github.com/frieddum/build-3d-assets/releases/latest/download/build-3d-assets.zip) · [Compare the pine cones](https://frieddum.github.io/herbarium-studio/compare/) · [Explore the sample models](https://frieddum.github.io/herbarium-studio/examples/)

Build editable 3D models from reference photos, sketches, or a written description. This skill gives Codex a modeling workflow, Python tools for constructing and checking GLB files, and a Blender script for rendering multiple views. The examples include a pine cone, a pitcher, and a desk lamp.

## Try it in Codex

1. Download and unpack the ZIP. Locate the `build-3d-assets` folder containing `SKILL.md`.
2. Copy the entire folder into your project's `.agents/skills/` directory. The entry point should be `.agents/skills/build-3d-assets/SKILL.md`. Open the project in Codex. If the skill hasn't appeared yet, restart Codex.
3. Try this prompt.

> Use $build-3d-assets to reconstruct the pine cone from the included photo and annotations. Save the GLB in my project, check its mesh, and show me the front and back.

The pine cone example uses Python 3.10+, NumPy, and OpenCV. You'll also need Blender to render views with `review_blender.py`. See the [tool guide](build-3d-assets/references/tools.md) and [pine cone walkthrough](build-3d-assets/references/pine.md).

## Which model does the example build?

On the [comparison page](https://frieddum.github.io/herbarium-studio/compare/), choose the first button in the model selector (built with the skill). The script builds this static model with 200,960 triangles. We traced 46 visible patches by hand and estimated the back from the visible structure. The photo doesn't establish the species or physical dimensions.

The dry scales have separate maps for color, roughness and fine relief. Try moving the light along the ridges. Use the photo button for the original reference. The [material audit](build-3d-assets/scripts/material_audit.py) checks the channels in an exported GLB. The [surface guide](build-3d-assets/references/surface.md) shows how to judge the result under different lights.

The annotations fit the included [Pine cone2 photograph](https://commons.wikimedia.org/wiki/File:Pine_cone2.jpg) (CC0). Trace the outline and features again for another photo. The second button selects an earlier version with moving scales. The three numerical buttons select levels of detail for the Tripo model. Both are separate from this download.
