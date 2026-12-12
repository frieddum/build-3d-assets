# Validation and delivery

## Match the checks to the deliverable

| Destination | Critical property | How to check |
|---|---|---|
| Product render | Highlight continuity, surface detail at scale, and convincing joints | Save a final-resolution frame and a close-up, move the light, then change the background |
| Orbitable GLB | Back, underside, units, materials, and pivot | Reimport into a clean scene and the target viewer, rotate through 360°, zoom, and look underneath |
| Game, web, or mobile | Appearance at working distance, load time, and render cost | Measure file size, draw calls, texture dimensions, and frame time on an available device. Inspect LOD transitions |
| Animation | Deformation, support, hinges, and action names | Open the export and check the start, midpoint, most demanding poses, and any loop, including attachments |
| Printing | Scale, volume, walls, process clearances, fit, and supports | Inspect cross sections and individual layers in a suitable slicer for the intended process and material. If these are unknown, report printing as unverified |

## Checks that guide revisions

**Inspect the views.** Place the reference beside the model at the same angle. Also inspect front, profile, back, top, and a close-up of a joint. Choose extra views for likely failures. Check each chair leg against the floor, look into a vessel, or inspect a character's hand in profile and the area under the jaw. Clay reveals shape, wireframe shows polygon distribution, and colored part IDs reveal assembly mistakes. Check the wireframe with hidden edges suppressed as well.

**Measure.** Check dimensions, supports, and gaps in target coordinates. Diagnose degenerate triangles, reversed shells, unused vertices, coincident surfaces, and incorrect winding separately. Before welding, distinguish UV seams, intentional normal splits, and actual cracks. Inspect transforms with negative scale. Positive total volume can mask an inverted component.

**Inspect joints.** For each relevant pair, identify the intended relationship. Two regions of intersection can be appropriate for a pitcher handle in a visualization and unacceptable in a manufacturing assembly. Locate each contact. Contact at one end says little about the other end. Treat an open fabric hem, a petal base, and clearance under a key individually. Compute signed distances to the support plane for each foot or support.

**Revise and retest.** Save the previous camera. Keep a short record of the visible issue, hypothesis, change, and retest. If a spout looks solid from above, return the profile over the lip and down the inner wall. Check the opening from two directions. Rework changes that improve one view at the expense of the structure in another. Identify the cause before increasing mesh density.

## Blender, GLB, and the web

- Save an editable source before destructive operations. Prepare an export copy separately. Check the selected collection, scale, axes, pivots, node names, and inheritance. Exclude temporary cutters and helper geometry. Retain dependencies and licensing information for third-party materials.
- UV seams and split normals can increase the GPU vertex count after triangulation. Inspect the file the viewer will load. Test extensions and compression in the actual consumer. If the audit tool cannot read the compression, audit an uncompressed copy and separately test loading the delivered file.
- In Three.js, inspect texture color spaces, tone mapping, environment, normal direction, UV orientation, alpha, and any manually replaced maps. Account for the parent transform chain when instancing. Check vertex motion in the shadow pass and culling bounds at extreme poses.
- Target the measured bottleneck. Try instancing for repeated objects, simplify unseen geometry, and check decoded texture sizes for memory issues. A 4096 × 4096 RGBA8 texture uses about 64 MiB before mip levels, regardless of compressed PNG size.
- After each optimization, compare the silhouette, a characteristic edge, and material at transition distance and close up. Confirm that joints, UVs, and intentional open edges survived simplification.

## Slow loading or stutter during rotation

1. Start with a clean browser and record bytes received before the first frame showing the model. Measure a return visit, switching to a neighboring object, and rotation separately. Use the same viewport, pixel density, and rendering mode. Report hardware or software rendering and whether the measurement includes HTTP compression. The HTML load event can precede the first visible model.
2. Inspect network requests. Embedding several Base64 models in one page downloads all of them up front. On a website, load separate model files on selection. Reuse maps between detail levels. When the source photo also supplies a texture, reuse those bytes in comparison mode. Test a deep link, fast switching, and retry after interruption. For a standalone HTML file, open it from disk with the network disabled.
3. Measure frame time in motion and render count at rest. Test a simpler mesh, lower canvas resolution, and disabled expensive reflections one at a time. If needed, swap just the geometry during motion while keeping the material, coordinate system, and pivot. Restore full detail when stationary, at high zoom, or when inspecting topology. Keep the main model available if the lightweight variant fails to load.
4. Compare frames from one camera immediately before and after the switch. Check edges, joints, highlights, textures, and apparent scale. Confirm triangle counts from draw calls or engine statistics. Download the original through the UI and compare its checksum with the source file.

In the pine cone test, the original page transferred all versions up front, totaling 45.4 MB. With separate files, the first visible frame needed HTML, one mesh, and one JPEG, about 4.6 MB before HTTP compression. The motion mesh had 42,000 triangles and the main mesh had 200,960. For another asset, choose density using its silhouette, working scale, and measurements on the target device.

## Handoff

Provide the requested format, editable source, and a representative frame. Tell the user which version to open first. Name material limitations, such as a reconstructed back or an untested device. Distinguish a pose check from an animation test, an editor render from a browser test, and two intersecting closed parts from a print-ready solid.
