"""Orthographic review of one self-contained GLB in a disposable Blender process."""

import argparse
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import tempfile

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np


# Camera positions relative to the subject, in Blender's Z-up world.
# glTF (+X, +Y, +Z) becomes Blender (+X, +Z, -Y).
VIEWS = {"front": (0, -1, 0), "right": (1, 0, 0), "back": (0, 1, 0),
         "left": (-1, 0, 0), "top": (0, 0, 1), "bottom": (0, 0, -1),
         "hero": (1.0, -1.65, 0.8)}


def parse():
    if "--" not in sys.argv:
        raise ValueError("Pass -- MODEL.glb OUTDIR after the script name")
    stop = sys.argv.index("--")
    cli = argparse.ArgumentParser(
        prog="blender --background --factory-startup --disable-autoexec --python-exit-code 1 "
             "--python review_blender.py --",
        description="Inspect a GLB in Cycles on the CPU. Write transparent PNGs at one scale and camera.json. "
                    "Existing files are preserved. Coordinates use Blender axes after import, with +Z up.")
    cli.add_argument("model", type=Path, help="Local GLB with embedded resources")
    cli.add_argument("outdir", type=Path, help="Output folder for a new run")
    cli.add_argument("--size", type=int, default=512, help="PNG side length in pixels (default 512)")
    cli.add_argument("--samples", type=int, default=6, help="Cycles sample count (default 6)")
    cli.add_argument("--views", default="front,right,back,top,hero",
                     help="Comma-separated views chosen from " + ", ".join(VIEWS))
    cli.add_argument("--eye", nargs=3, type=float, metavar=("X", "Y", "Z"),
                     help="Direction from center to camera in Blender coordinates for the custom view")
    cli.add_argument("--mode", choices=["clay", "material", "both"], default="both",
                     help="Matte clay, original materials, or both (default)")
    cli.add_argument("--width", type=float, help="Frame width in Blender world units")
    cli.add_argument("--center", nargs=3, type=float, metavar=("X", "Y", "Z"),
                     help="Center of all views in Blender world coordinates. Defaults to the center of the bounds.")
    cli.add_argument("--contact", nargs=2, action="append", default=[], metavar=("A", "B"),
                     help="Check two distinct meshes for intersections using their Blender names. Repeatable.")
    args = cli.parse_args(sys.argv[stop + 1:])
    if not (bpy.app.background and not bpy.data.filepath
            and {"--factory-startup", "--disable-autoexec"}.issubset(sys.argv[:stop])):
        cli.error("Start a fresh Blender process with --background --factory-startup --disable-autoexec")
    args.views = [v.strip() for v in args.views.split(",")]
    if args.eye is not None:
        if not (1e-8 < math.hypot(*args.eye) < 1e8):
            cli.error("--eye requires a nonzero direction vector")
        VIEWS["custom"] = tuple(args.eye)
        if "custom" not in args.views:
            args.views.append("custom")
    if not all(v in VIEWS for v in args.views) or len(set(args.views)) != len(args.views):
        cli.error("Choose supported views without duplicates")
    if args.size < 8 or args.samples < 1:
        cli.error("--size must be at least 8 and --samples at least 1")
    if args.width is not None and (not math.isfinite(args.width) or args.width <= 0):
        cli.error("--width must be positive")
    if args.center and not all(map(math.isfinite, args.center)):
        cli.error("--center coordinates must be finite")
    args.model = args.model.resolve(strict=True)
    args.outdir = args.outdir.resolve()
    return args


def validate_glb(path):
    with path.open("rb") as f:
        magic, version, length, size, kind = struct.unpack("<4sIII4s", f.read(20))
        if (path.suffix.lower() != ".glb" or magic != b"glTF" or version != 2 or kind != b"JSON"
                or length != path.stat().st_size or size > length - 20):
            raise ValueError("Expected a valid GLB version 2 file")
        doc = json.loads(f.read(size))
    for field in ("buffers", "images"):
        for resource in doc.get(field, []):
            if "uri" in resource and not resource["uri"].startswith("data:"):
                raise ValueError("External resources are unsupported. Embed them in the GLB.")


def enum(obj, field, value):
    valid = [item.identifier for item in obj.bl_rna.properties[field].enum_items]
    if value not in valid:
        raise ValueError(f"{field}={value} is unavailable in Blender {bpy.app.version_string}. Available options are {valid}")
    setattr(obj, field, value)


def import_vertices(path):
    # Only called in the explicitly requested disposable background process.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=True)
    if "FINISHED" not in result:
        raise RuntimeError(f"GLB import failed with result {result}")
    scene = bpy.context.scene
    for obj in scene.objects:
        if obj.type in {"LIGHT", "CAMERA"}:
            obj.hide_render = True
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    chunks = []
    for inst in deps.object_instances:
        obj = inst.object
        if obj.type != "MESH" or obj.hide_render or not inst.show_self or not obj.data.polygons:
            continue
        matrix = np.array(inst.matrix_world, dtype=np.float64)
        vertices = np.empty((len(obj.data.vertices), 3), dtype=np.float32)
        obj.data.vertices.foreach_get("co", vertices.ravel())
        chunks.append(vertices @ matrix[:3, :3].T + matrix[:3, 3])
    if not chunks:
        raise ValueError("The scene contains no visible mesh surfaces")
    points = np.concatenate(chunks)
    if not np.isfinite(points).all() or np.ptp(points, axis=0).max() <= 0:
        raise ValueError("Invalid coordinates or zero-size model")
    return scene, points


def contact_report(scene, pairs):
    """Intersections in evaluated world space. Keep the two part topologies separate."""
    names = [obj.name for obj in scene.objects if obj.type == "MESH"]
    deps = bpy.context.evaluated_depsgraph_get()
    cache = {}
    def surfaces(key):
        if key not in names:
            raise ValueError(f"Mesh {key!r} was not found. Available meshes are {names}")
        if key not in cache:
            obj = scene.objects[key].evaluated_get(deps)
            mesh = obj.data
            mesh.calc_loop_triangles()
            verts = [obj.matrix_world @ v.co for v in mesh.vertices]
            tris = [tuple(f.vertices) for f in mesh.loop_triangles]
            cache[key] = (BVHTree.FromPolygons(verts, tris, all_triangles=True), verts, tris)
        return cache[key]

    def zones(verts, triangles, hits):
        # Connected patches on the second surface. A UV split can create extra patches.
        adj = {}
        for i in hits:
            a, b, c = triangles[i]
            for x, y in ((a, b), (b, c), (c, a)):
                adj.setdefault(x, set()).add(y)
                adj.setdefault(y, set()).add(x)
        boxes = []
        while adj:
            stack, component = [next(iter(adj))], []
            while stack:
                i = stack.pop()
                if i in adj:
                    component.append(verts[i])
                    stack.extend(adj.pop(i))
            p = np.array(component)
            boxes.append({"vertices": len(p), "min": p.min(0).tolist(), "max": p.max(0).tolist()})
        return sorted(boxes, key=lambda x: -x["vertices"])

    checks = []
    for first, second in pairs:
        if first == second:
            raise ValueError("Select two distinct objects for a contact check")
        a, pa, _ = surfaces(first)
        b, pb, fb = surfaces(second)
        hits = a.overlap(b)
        item = {"a": first, "b": second, "triangle_pairs": len(hits)}
        if hits:
            item["patches_on_b"] = zones(pb, fb, {pair[1] for pair in hits})
        else:
            distances = (tree.find_nearest(v)[3] for tree, points in ((a,pb),(b,pa))
                         for v in points[::max(1, math.ceil(len(points)/8192))])
            item["sampled_distance_upper_bound"] = min(d for d in distances if d is not None)
        checks.append(item)
    return {"mesh_objects": names, "contact_checks": checks,
            "contact_scope": "Surface crossings of the two named mesh objects in Blender world coordinates. "
                             "Not a solid containment or clearance test. Tangencies can be missed. "
                             "Patches are boxes around connected hit triangles on B, split by seams."}


def basis(name):
    z = Vector(VIEWS[name]).normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.99 else Vector((0, z.z, 0))
    x = up.cross(z).normalized()
    y = z.cross(x).normalized()
    return np.array([list(x), list(y), list(z)])


def camera_plan(points, args):
    lo, hi = points.min(axis=0), points.max(axis=0)
    mid = (lo + hi) / 2
    center = np.array(args.center, dtype=float) if args.center else mid
    relative = points - center
    size = float((hi - lo).max())
    distance = 4 * max(size, float(np.abs(relative).max()), 1e-4)
    bounds = {}
    # Include every preset in the scale calculation so rendering only a subset
    # later reproduces the same framing without needing to cache a first run.
    for name in VIEWS:
        projected = relative @ basis(name).T
        bounds[name] = projected.min(axis=0), projected.max(axis=0)
    width = args.width or 2.24 * max(float(np.max(np.abs(np.array(b)[:, :2]))) for b in bounds.values())
    frames = {}
    for name in args.views:
        orientation = basis(name)
        low, high = bounds[name]
        rect = np.array([low[0], -high[1], high[0], -low[1]]) / width + 0.5
        frames[name] = {
            "eye": (center + distance * orientation[2]).tolist(),
            "right": orientation[0].tolist(), "up": orientation[1].tolist(),
            "toward_camera": orientation[2].tolist(),
            "projected_bounds_px_xyxy": (rect * args.size).tolist(),
            "outside_frame": bool((rect < 0).any() or (rect > 1).any()),
            "depth_range": [distance - float(high[2]), distance - float(low[2])],
        }
    return {
        "model": args.model.name, "blender": bpy.app.version_string,
        "world_axes": "Blender XYZ, glTF (x,y,z) maps to (x,-z,y). front looks along +Y.",
        "bounds_convention": "Projected vertices, continuous pixels from top left, x right, y down.",
        "world_min": lo.tolist(), "world_max": hi.tolist(), "vertices": len(points),
        "center": center.tolist(), "width": width, "camera_distance": distance,
        "size_px": args.size, "units_per_pixel": width / args.size,
        "samples": args.samples, "views": frames,
    }


def set_studio(scene, report):
    try:
        scene.render.engine = "CYCLES"
    except TypeError as exc:
        raise RuntimeError("This preview requires Cycles") from exc
    enum(scene.cycles, "device", "CPU")
    scene.cycles.samples = report["samples"]
    scene.cycles.use_denoising = report["samples"] > 1
    if scene.cycles.use_denoising:
        if hasattr(scene.cycles, "denoising_use_gpu"):
            scene.cycles.denoising_use_gpu = False
        # Cycles exposes this enum dynamically. Use the factory CPU denoiser.
        report["denoiser"] = scene.cycles.denoiser
    report["denoising"] = scene.cycles.use_denoising
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 4
    render = scene.render
    render.resolution_percentage = 100
    render.resolution_x = render.resolution_y = report["size_px"]
    render.pixel_aspect_x = render.pixel_aspect_y = 1
    render.film_transparent = True
    enum(render.image_settings, "file_format", "PNG")
    enum(render.image_settings, "color_mode", "RGBA")
    scene.world = bpy.data.worlds.new("Review world")
    scene.world.color = (0.32, 0.32, 0.32)
    data = bpy.data.cameras.new("Review")
    enum(data, "type", "ORTHO")
    data.ortho_scale = report["width"]
    data.clip_start = max(1e-6, report["camera_distance"] * 0.01)
    data.clip_end = report["camera_distance"] * 3
    camera = bpy.data.objects.new("Review", data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    report["clip"] = [data.clip_start, data.clip_end]
    clay = bpy.data.materials.new("Matte relief")
    if clay.node_tree is None:
        clay.use_nodes = True
    bsdf = next(n for n in clay.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.55, 0.52, 0.47, 1)
    bsdf.inputs["Roughness"].default_value = 0.86
    size = max(np.array(report["world_max"]) - np.array(report["world_min"]))
    lights = []
    for name, pos, energy, extent in (
        ("Key", (-1.6, 2.1, 2.0), 155, 1.65),
        ("Fill", (1.8, 0.3, 1.8), 49, 2.0),
        ("Rim", (0.8, 1.6, -1.7), 125, 1.25),
    ):
        ident = next(i.identifier for i in bpy.types.Light.bl_rna.properties["type"].enum_items
                     if i.identifier == "AREA")
        light = bpy.data.lights.new(name, ident)
        light.energy = energy * size ** 2
        light.size = extent * size
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        lights.append((obj, Vector(pos) * size))
    return camera, clay, lights


def main():
    args = parse()
    validate_glb(args.model)
    modes = ["material", "clay"] if args.mode == "both" else [args.mode]
    names = [f"{v}-{m}.png" for v in args.views for m in modes] + ["camera.json"]
    args.outdir.mkdir(parents=True, exist_ok=True)
    if any((args.outdir / name).exists() for name in names):
        raise FileExistsError("Review files already exist. Choose a different folder.")
    scene, points = import_vertices(args.model)
    report = camera_plan(points, args)
    report.update(contact_report(scene, args.contact))
    del points
    camera, clay, lights = set_studio(scene, report)
    mid = (Vector(report["world_max"]) + Vector(report["world_min"])) * 0.5
    report["frame"] = scene.frame_current
    report["modes"] = modes
    with tempfile.TemporaryDirectory(prefix="review-", dir=args.outdir) as directory:
        stage = Path(directory)
        for view, frame in report["views"].items():
            transform = Matrix(basis(view).tolist()).transposed()
            camera.location = frame["eye"]
            camera.rotation_euler = transform.to_euler()
            for lamp, position in lights:
                lamp.location = mid + transform @ position
                lamp.rotation_euler = (mid - lamp.location).to_track_quat("-Z", "Y").to_euler()
            for mode in modes:
                bpy.context.view_layer.material_override = clay if mode == "clay" else None
                scene.render.filepath = str(stage / f"{view}-{mode}.png")
                if "FINISHED" not in bpy.ops.render.render(write_still=True):
                    raise RuntimeError(f"Failed to render {view} in {mode} mode")
        (stage / "camera.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        for name in names:
            with (stage / name).open("rb") as src, (args.outdir / name).open("xb") as dst:
                shutil.copyfileobj(src, dst)
    print(f"Review — {len(names) - 1} PNG, {args.outdir / 'camera.json'}")


if __name__ == "__main__":
    main()
