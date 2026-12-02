"""CPU-only Blender export, called after the ZeroGPU GLB job completes."""
from pathlib import Path
import subprocess
import sys

def export_fbx(glb_path):
    import gradio as gr
    if not glb_path or not Path(glb_path).is_file():
        raise gr.Error("No GLB was generated.")
    glb = Path(glb_path).resolve()
    fbx = glb.with_suffix(".fbx")
    code = """
import bpy, sys
src, dst = sys.argv[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
if not any(o.type == 'MESH' for o in bpy.context.scene.objects):
    raise RuntimeError('No mesh found')
bpy.ops.export_scene.fbx(filepath=dst, path_mode='COPY', embed_textures=True)
"""
    try:
        subprocess.run([sys.executable, "-c", code, str(glb), str(fbx)],
                       check=True, capture_output=True, text=True, timeout=300)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise gr.Error("FBX conversion failed. Your GLB is still available.") from exc
    if not fbx.is_file():
        raise gr.Error("FBX export did not produce a file.")
    return str(fbx)
