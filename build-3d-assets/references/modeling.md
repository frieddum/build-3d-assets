# Building the form

## Choose a construction for each part

| Visible feature | Technique | Common failure |
|---|---|---|
| Turned profile, lip, cavity | Revolve a meridian that returns along the inside wall | Coincident vertices at the pole, a sealed neck, or a razor edge |
| Changing oval or flattened shape | Loft through sections with matched landmarks | Constant depth, a drifting seam, or a diagonal crease |
| Arch, handle, cable, or vine | Sweep a cross section along the tangent with a transported local frame and controlled twist | A 180° flip at an inflection or pinched inner radius |
| Cast component with openings and precise joints | Shape the profile, cut openings, set local radii, and inspect reflections | Painted holes or tiny edges after subtraction |
| Complex continuous mass | Subdivide a sparse control cage, sculpt, or use a distance field followed by cleanup | Blurred planes and lost transitions |
| Thin layer or cloth | Shape a midsurface, define edge thickness, and model folds or hems | A visibly paper-thin double-sided plane in close-up |

Primitives make useful blockouts. Before final review, identify joins where the building blocks are still obvious. Blend continuous masses with a shared tangent or create a deliberate break where the construction calls for one. For assembled objects, show the joint, thickness, and supporting faces.

## Cross sections that hold the silhouette

1. Place stations where the character of the form changes. Two endpoints suffice for a straight segment. A tight neck or rolled lip needs extra support. Check extrema for interpolation overshoot.
2. Align the starting point and winding of rings. Match corners, axes, and seams of rectangular or oval sections before connecting them. For contours of unequal length, redistribute vertices between landmarks.
3. Vary major parameters independently and smoothly where possible. If depth controls flattening, adjust depth alone. Changing surface texture amplitude should leave the centerline in place.
4. Separate the start of an edge transition, the point of maximum curvature, and the exit. Check thickness on both sides of a bend. Slice along the normal to inspect the inner wall. Subtracting a fixed amount from the radius produces variable wall thickness on steep slopes.
5. Estimate the number of segments for a circular profile. For radius R in pixels and n segments, the maximum deviation at a chord midpoint is R × (1 − cos(π/n)). Choose n for the permitted error in the closest intended shot. Inspect glossy highlights separately.

## Housings and precision objects

Distinguish broad rounds that define the product silhouette from narrow bevels that catch light around cutouts. On a flat-sided housing, set the design radii, shape openings and steps, treat small edges, then check normals. Inspect triangulation on the export copy.

- Check nonuniform scale in Blender before applying width-dependent modifiers. Apply transforms on a working copy with child objects and rigs in mind.
- Extend a cutter beyond the target wall. Tangencies, near-coincident faces, and very short edges can create sliver triangles. If every bevel shrinks after a cut, look for a neighboring edge limiting the width. Fix the section or placement before disabling overlap protection.
- Planar n-gons can work on static surfaces if triangulation is stable. In bending or subdivision regions, follow changes of curvature with loops. Long thin faces can kink a highlight.
- Weighted normals can flatten reflections next to a bevel. Check the reflected shape of a long light strip and the backlit silhouette independently.
- For a handle, button, or connector, establish the seat, support surface, and clearance needed throughout its motion. A hinged lid turns around its axis, with the far edge tracing an arc. Check the nearest neighboring part along the entire path.

## Scenes and environments

Place objects according to purpose, scale, and the intended viewing path. Walk the camera through at eye level. Check passages, stair landings, furniture feet, and duplicate coplanar faces at contacts. Use the scene's layout to motivate placement.

Separate the distribution system from the repeated object. Set wall module dimensions and joining rules. Group plants of different ages, leave clearings, and account for light and slope. Check for conspicuous repeated markings or identical silhouettes from the main camera. At distance, simplify internal construction before losing the overall contour. Watch level-of-detail transitions in motion.
