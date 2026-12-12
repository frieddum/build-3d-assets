# Organic forms, characters, and moving parts

## When a form looks inflated

Use a matte side-lit view. Identify flat areas, recesses, and changes of direction. On a round blockout, mark those regions first. To flatten a patch procedurally toward a plane through p with unit normal n, compute d = (v − p)·n for vertex v. Offset the vertex by −w·d·n, where weight w falls off smoothly toward the edge. For a one-sided cut, move only vertices with positive d. Check remaining thickness from the back. This preserves a plane and its transition through a surface that uniform smoothing could erase.

- Establish mass and support direction at low mesh density. Squint or view at icon size. Check how the volumes overlap.
- Refine stretching, compression, bony landmarks, ridges, transitions, and undercuts. Add pores, fine creases, and fibers once the major planes read under side light.
- For a remesh, choose spacing relative to the thinnest bridge you need to preserve. Test a small patch. Remeshing can seal openings, fuse fingers, and destroy UVs. Retain the original parts. In background Blender, prefer explicit vertex operations and modifiers since interactive brushes often require a window context.

## Repeated overlapping parts

Pine cones, buds, fish scales, and tiled roofs each have an order of assembly. Identify how parts are placed, which ones overlap, where edges are visible, and what anchors each element. Use distribution rules for initial positions and adjust individual pieces to the landmarks.

**Pine cone exercise.** Keep the core curve, thickness at the base, contours of several prominent scales, offsets of their peaks, and degree of opening as independent parameters. For each scale, build sections from the thin inner plate to the thick outer shield with its sloping face. Its side wall should read during a turn. Gaps follow from curvature and relative placement. Check the center, both ends, and the back with textures off.

Group variation by cause. The size and angle of young elements may vary with height along the axis. Chips and cracks are usually local. Assign stable IDs and use independent random streams for placement, shape, tint, and damage. Changing speckles should leave the branch in place. Repeated internal highlights and teeth can reveal a single module even at different scales.

## Leaves and flowers

- Derive the attachment point and tangent from the parent's final curve. Orient the child shoot relative to it and inherit parent motion. Recompute the node if the parent is smoothed again.
- For a large leaf, describe midrib curvature, transverse bend, twist, and the edge profile. Share the geometry across both faces. Give the upper and lower surfaces their own waxiness, veins, and color.
- Build the corolla around an axis continuing the flower stalk. Inspect calyx attachment from below, the central disc from above, and petal overlap in profile. In close-up, check translucency and curling at thin edges.
- Group instances and simple surfaces for distant plants. Keep the attachment, wind phase, and dominant silhouette consistent across detail levels. Carry alpha cutouts and vertex motion through to the shadow pass.

## Face, body, and clothing

Set the line of action, supporting foot, and inclinations of the pelvis, rib cage, and head. Check the balance of front and back masses, contact along the sole, and joint placement. For a quadruped, mark the shoulder girdle, pelvis, and anatomical joints. Inspect a load-bearing limb in profile.

Check skull depth, ear attachment, jaw and nose projection, brow arc, cheek plane, and chin. A profile can reveal a shallow skull with too much facial detail on its front. Wrap the lids around the eyeball and add thickness at the lash line. Define the lip closure, volume, and transition to the chin. Group hair by growth direction, check gaps at the scalp, and then separate flyaways.

For clothing, locate suspension points, tension between them, and the loose mass below. Folds radiate from their causes and bunch up on the inside of bends. Inspect the thickness and inside of collars, cuffs, and hems. Balance quiet and detailed areas in stylized work.

## Deformation

Route loops around the eyes and mouth. Leave enough loops on both sides of each joint. Move complex poles out of active creases. Place pivots within the structure, then tune weights. Preserve vertex order for facial expressions and morphs. Compare neutral, intermediate, extreme, and combined poses. Check eyelid closure, thumb contact in a grip, and volume loss during forearm rotation. Rotate rigid parts about their hinges. Linear interpolation of endpoint positions follows a chord instead of an arc.

Repeat the poses after export. Move the root to reveal eyes, lashes, accessories, or attachments left behind. Describe a static model as static unless animation readiness has been tested.
