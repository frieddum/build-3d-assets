# From reference to volume

## Decide what needs to match

For a specific worn boot, match the instep, missing eyelet, crease in the leather, and changes in sole thickness. A new boot inspired by the same reference can vary in shape while keeping the proportions and material treatment. If the references show different objects, assign each image a job. One might establish construction, another the finish, a third the attachment. Explain how you resolve incompatible evidence.

Distinguish observed features, features inferred from construction or symmetry, and design choices. With a single photo, keep the back, underside, internal cavities, and wall thickness independently adjustable. Show the reverse. Request another angle only if a hidden feature determines whether the asset will work.

## Match the camera before detailing

1. Preserve the original frame and aspect ratio. Record the coordinate transform for any crop. Avoid stretching the photo along one axis.
2. Mark verticals, lines known to be parallel, overlaps, and how circular sections appear. Use camera metadata and one known dimension where available. For an orthographic drawing, match the field width. If edges converge or the near end appears larger, test a perspective camera.
3. In weak perspective, the minor-to-major axis ratio of a projected circular face approximates the absolute cosine of the angle between its normal and the viewing direction. Use another landmark for a deformed rim. Perspective and an off-center object make this only a starting estimate.
4. Use the blockout to solve rotation, translation, and size in frame separately. Check focal length and camera distance together against near and far features. Several combinations can fit a single shot. Establish thickness from a side view or document the assumption.
5. If all landmarks shift equally, check the camera and object origin first. For a local mismatch, adjust that section. Consult an independent view when uncertain. Lock camera, framing, and light for comparisons between versions.

## Measurements

- **Overall dimensions and extrema.** Record the height of the widest section and how far the centerline bends.
- **Negative space.** Compare the opening in a handle, clearance under an arch, gaps between fingers, or the area of visible inner wall. Preserve holes in masks.
- **Internal landmarks.** Pick features that can move even with an accurate silhouette, such as eye corners, a hinge center, or a crest. Measure pixel distances between projected landmarks and marks on the photograph. Divide by the object's height in pixels for resolution-independent comparisons.
- **Depth profile.** Sample sections at the base, the widest point, changes of curvature, and the tip. Store width, depth, center offset, and angle at each station in a table you can edit one attribute at a time.

## Diagnose discrepancies

Use registered masks with matching crops. In `compare.py`, regions use a top-left origin and exclude the final X and Y coordinates. When an object touches the frame, check whether the crop is intentional.

| Observation | First thing to check |
|---|---|
| Excess on the left and a deficit on the right at every height | Camera centering or model translation |
| Center aligns and error grows toward the edges | Focal length, scale, lens distortion |
| Width profile matches but outlines diverge | Section centers and axis tilt |
| Strong overlap with one large local error | A tip, protrusion, missing tooth, or mask error |
| Outline matches but a feature looks flat | Depth in three-quarter view, convexity, changes of plane |
| Doubled edges after texturing | A shadow baked into color, misplaced UVs, or projection onto a neighboring surface |

IoU is the area of intersection divided by the area of union. A large body can hide the loss of a tiny but critical hook. Check `contour.p95_px`, the worst regions, and individual landmarks. When differences fall within the uncertainty of manual tracing, use another view and the actual viewing scale to choose a version.

## Color from photographs

Project from the matched camera. Compute visibility first, rejecting points behind the front surface and samples at grazing angles. Account for background spill, hard shadows, and specular highlights when estimating base color. With several views, favor sharp, front-facing patches. Match exposure on shared details before baking to UVs. Extend hidden areas according to the material structure. Test a camera orbit for projections that slide with the viewer. Give each side of a two-faced object an appropriate finish.
