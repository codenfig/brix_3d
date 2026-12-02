"""Run under Blender: blender -b --python convert.py -- input.glb output.fbx output.obj."""
from __future__ import annotations

import sys
from pathlib import Path

import bpy


def main():
    if "--" not in sys.argv:
        raise SystemExit("Usage: blender -b --python convert.py -- input.glb output.fbx output.obj")
    paths = sys.argv[sys.argv.index("--") + 1:]
    if len(paths) != 3:
        raise SystemExit("Expected input GLB, output FBX and output OBJ paths.")
    source, fbx, obj = map(Path, paths)
    if not source.is_file():
        raise FileNotFoundError(f"Input GLB does not exist: {source}")
    fbx.parent.mkdir(parents=True, exist_ok=True)
    obj.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    if not any(item.type == "MESH" for item in bpy.context.scene.objects):
        raise RuntimeError("Imported GLB contains no mesh objects.")

    bpy.ops.export_scene.fbx(
        filepath=str(fbx), use_selection=False,
        path_mode="COPY", embed_textures=True,
    )

    # Ensure packed or generated textures are available next to the OBJ.
    for index, image in enumerate(bpy.data.images):
        if image.source not in {"FILE", "GENERATED"}:
            continue
        destination = obj.parent / f"texture_{index}.png"
        try:
            if image.packed_file:
                image.unpack(method="USE_LOCAL")
            image.filepath_raw = str(destination)
            image.file_format = "PNG"
            image.save()
        except RuntimeError as exc:
            print(f"Warning: could not save texture {image.name}: {exc}")

    bpy.ops.wm.obj_export(
        filepath=str(obj), export_materials=True,
        path_mode="RELATIVE",
    )
    print(f"Exported FBX: {fbx} and OBJ: {obj}")


if __name__ == "__main__":
    main()
