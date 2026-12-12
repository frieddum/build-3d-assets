# Local tools

Run these examples from the unpacked skill folder. Substitute an absolute output directory in your project for `out`, especially when the skill is installed under your home directory. Create that directory before the first run. Give each revision a new output name. In PowerShell, invoke an executable whose path contains spaces with `& "C:\path with spaces\blender.exe" --version`.

## Requirements

- Python 3.10+ and NumPy cover the basic modeling examples and GLB audit. Use `python -m pip install numpy` in a dedicated virtual environment if needed.
- The pine cone reconstruction, material audit and silhouette comparison also use OpenCV. In a clean environment, run `python -m pip install opencv-python-headless`. If `cv2` is already available, keep the installed distribution.
- Studio renders use Blender with Cycles and the glTF importer. The examples were tested on Blender 5.3. The background process uses Blender's bundled Python and CPU rendering. You can run it without an open project, server, or GPU setup.

## Quick test

Use `python3` on macOS or Linux if that is the interpreter name. These examples assume an existing output directory.

```sh
python -B -X utf8 scripts/demo.py out/pitcher.glb
python -B -X utf8 scripts/mesh_audit.py out/pitcher.glb --closed
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/review_blender.py -- out/pitcher.glb out/check --views front,right,top,hero --mode both --size 512 --samples 8 --contact Pitcher Handle
python -B -X utf8 scripts/compare.py out/check/front-clay.png out/check/front-material.png
```

The first command builds a glazed pitcher. The second audits two closed meshes separately. The third generates eight PNGs and `camera.json`. Expect two intersection regions where the handle meets the body. The wall returns inside the vessel to create a hollow interior. Handle and body remain separate shells for visualization. Comparing two shaded versions of the same geometry tests frame alignment. It cannot establish a match to a real pitcher.

## PowerShell example

Open a terminal in the unpacked skill folder. Adjust the Blender path on the first line. These commands create a separate test directory and print its location. Python with NumPy is required.

```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$out = Join-Path ([System.IO.Path]::GetTempPath()) ("3D-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $out | Select-Object FullName
python -B -X utf8 scripts/lamp.py "$out/lamp.glb"
python -B -X utf8 scripts/mesh_audit.py "$out/lamp.glb" --closed
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/review_blender.py -- "$out/lamp.glb" "$out/all" --views front,hero,top --size 384 --contact Stem Canopy
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/review_blender.py -- "$out/lamp.glb" "$out/joint" --views custom --eye 1 -2 -1 --center 0.026 0 0.138 --width 0.075 --size 384
```

The final command shows the lampshade attachment from below. The `--eye` vector points from the center toward the camera in Blender coordinates. A detail view intentionally crops the rest of the model. The absolute path works even if Blender is missing from PATH.

## Build your own model

Save a separate script in your project. Pass the path to the skill's `scripts` directory as the first argument and an output GLB as the second. This example creates a curved part with a changing cross section. Identify what each station represents in your own model, such as a mounting point, neck, bend, stop, or end.

```python
import sys
sys.path.insert(0, sys.argv[1])
from forms import Model, sweep, skin

axis = [(0, 0, 0), (0, .003, 0), (.002, .025, 0), (.014, .047, .004),
        (.032, .059, .009), (.050, .062, .010), (.052, .062, .010)]
r = [.009, .010, .008, .006, .006, .009, .008]
rings = sweep(axis, r, depth=[v*.7 for v in r], power=2.6, guide=(0, 0, 1))
model = Model()
model.add("Bow", skin(rings), "#923b2c", rough=.32)
model.save(sys.argv[2])
```

- Coordinates are in meters. +Y is up, +Z faces the viewer, and +X points right. After Blender import, (x, y, z) maps to (x, −z, y).
- `lathe([(radius, height), ...], sides=96)` returns ordered rings around Y. Follow the outer profile from bottom to top. Positive radii prevent a ring collapsing to a pole. For a hollow cup, turn over the lip and follow the inside wall down to the base. For a through-hole, close the profile with `skin(..., loop=True)` without duplicating the first station.
- `sweep(path, r, depth, sides=48, power=2, twist=0, guide=None)` transports a cross section along a polyline with minimal rotation. Choose a transverse guide at the start. Radii, twist in radians, and superellipse exponent may vary per station. An exponent of 2 gives an ellipse. Larger values flatten the walls. Define the curve first since the script connects your points directly. Inspect tight bends for inner self-intersections. Match the first and last frame orientations on a closed curve.
- Rings are arrays shaped `[section, point, xyz]`. Modify them before joining, for instance by deforming both spout walls with the same function. `skin(rings, caps=True)` builds triangles and caps ends with fans suited to flat, convex sections. Triangulate concave ends separately. With `loop=True`, there are no end caps.
- `Model.add(name, (vertices, faces), color, rough, metal)` also accepts arbitrary indexed triangle meshes. Remove unreferenced vertices first. Provide color as hexadecimal sRGB. Both `rough` and `metal` range from 0 to 1. Optional inputs are `tint` for linear per-vertex RGB, `uv` for glTF coordinate pairs, and `albedo` for an opaque PNG/JPEG base-color map. Texture, color, and tint multiply together. Normals use angle-weighted smoothing on shared indices. Split vertices at sharp joins. Match normals across smooth UV seams in the editor.
- Use `metallic_roughness` for linear roughness (green) and metallic (blue). Both multiply their factors, so set `rough=1.` to use the full green range. For a tangent-space normal map, pass `normal` and optionally `normal_scale`. All three map inputs accept file paths or encoded PNG/JPEG bytes and share `uv`. The viewer generates tangents. Check seams after import.
- `Model.save(path)` creates a new static GLB. Use an editor for scene hierarchies, complex UVs, animation, additional UV sets, skeletal deformation, Boolean operations, and retopology.

## Read the reports

Run `python -B scripts/material_audit.py out/model.glb` to inspect embedded material maps. Read the minimum, 5th percentile, median, 95th percentile and maximum over each complete texture. Unused texels count. Vertex tint is reported separately for textured surfaces. Reserve `--dry-cone` for the [included specimen](pine.md). Its regression limits are specific to this example.

**Mesh.** The exit codes for `mesh_audit.py` are 0 for a pass, 1 for a detected error, and 2 for unsupported structure or a read failure. Open boundaries are allowed unless `--closed` is set. The `indexed_edges` fields preserve index splits. The `base` check joins exact XYZ matches within each mesh. This helps distinguish a UV seam from an actual split but can also merge touching surfaces. Inspect `faces_opposing_mean_normal` and `zero_normals`. Orientation uses total signed volume, so one inverted part can be masked.

Supported inputs are uncompressed GLB 2.0 files with indexed triangles, dense attributes, and embedded PNG/JPEG textures. Dimensions are local to each mesh. Each morph target is checked separately at weight 1. The audit excludes self-intersections, bones, intermediate poses, texture decoding, and shader behavior.

**Renders.** Specify comma-separated views from `front,right,back,left,top,bottom,hero`. Modes are `material`, `clay`, and `both`. Clay makes transparent surfaces opaque, which affects leaves and glass. For a quick pass, use `--size 256 --samples 2`. Carry `--width` and `--center X Y Z` forward from the previous `camera.json` to avoid reframing when bounds change. Check `outside_frame`. A perspective photo needs a custom camera.

**Contacts.** Use two distinct mesh names from `mesh_objects` in `--contact A B`. Look for `contact_checks` in `camera.json`. The `patches_on_b` field bounds groups of triangles on B intersecting A. Index splits may fragment a group. When no intersection is found, `sampled_distance_upper_bound` estimates an upper bound from sampled vertices. Treat this as a clue when judging tangency, containment, clearance, or strength. Inspect instances without separate meshes and parts of one mesh in the original scene.

**Silhouettes.** Give `compare.py` the reference mask first and the render in matching coordinates second. Use binary masks with a white subject or images with transparent backgrounds. Set the alpha threshold with `--threshold 128` and the number of regions with `--top 5`. Prepare a mask before using a photograph as a reference. See [registration and interpretation](matching.md).
