"""Brix 3D: local TRELLIS image-to-mesh generator."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import gradio as gr
from PIL import Image

MODEL_ID = "microsoft/TRELLIS-image-large"
_pipeline = None


def blender_binary() -> str:
    """Resolve Blender executable without requiring Blender's Python modules."""
    candidate = os.getenv("BLENDER_PATH") or shutil.which("blender")
    if not candidate:
        raise RuntimeError("Blender not found. Install Blender 4.x or set BLENDER_PATH.")
    return candidate


def get_pipeline():
    """Load weights once per application process."""
    global _pipeline
    if _pipeline is None:
        try:
            import torch
            from trellis.pipelines import TrellisImageTo3DPipeline
        except ImportError as exc:
            raise RuntimeError(
                "Install Microsoft TRELLIS and its CUDA dependencies first. "
                "See README.md for installation instructions."
            ) from exc
        if not torch.cuda.is_available():
            raise RuntimeError("TRELLIS requires a compatible NVIDIA CUDA GPU.")
        pipeline = TrellisImageTo3DPipeline.from_pretrained(MODEL_ID)
        pipeline.cuda()
        _pipeline = pipeline
    return _pipeline


def convert_glb(glb: Path, fbx: Path, obj: Path) -> None:
    script = Path(__file__).resolve().with_name("convert.py")
    command = [
        blender_binary(), "-b", "--python-exit-code", "1",
        "--python", str(script), "--", str(glb), str(fbx), str(obj),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Blender export timed out after 10 minutes.") from exc
    if result.returncode != 0:
        output = (result.stderr or result.stdout or "Unknown Blender error")[-2500:]
        raise RuntimeError(f"Blender export failed: {output}")
    if not fbx.is_file() or not obj.is_file():
        raise RuntimeError("Blender finished without creating both FBX and OBJ files.")


def package_obj(folder: Path, obj: Path, archive: Path) -> Path:
    """Zip OBJ with its referenced MTL and texture files."""
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as destination:
        for asset in sorted(folder.iterdir()):
            if asset.is_file() and asset.suffix.lower() in {
                ".obj", ".mtl", ".png", ".jpg", ".jpeg", ".tga", ".webp"
            }:
                destination.write(asset, arcname=asset.name)
    if not obj.is_file():
        raise RuntimeError("OBJ model missing.")
    return archive


def generate(image: Image.Image | None, seed: int):
    if image is None:
        raise gr.Error("Upload an image before generating.")
    if not isinstance(image, Image.Image):
        raise gr.Error("Invalid input image.")
    try:
        pipeline = get_pipeline()
        # Import here so the UI loads even if TRELLIS has not been installed.
        from trellis.utils import postprocessing_utils
        outputs = pipeline.run(image.convert("RGB"), seed=int(seed), formats=["gaussian", "mesh"])
        mesh = postprocessing_utils.to_glb(
            outputs["gaussian"][0], outputs["mesh"][0],
            simplify=0.95, texture_size=1024,
        )
        folder = Path(tempfile.mkdtemp(prefix="brix3d_"))
        glb, fbx, obj = (folder / f"model.{ext}" for ext in ("glb", "fbx", "obj"))
        archive = folder / "model_obj.zip"
        mesh.export(str(glb))
        if not glb.is_file():
            raise RuntimeError("TRELLIS did not create the GLB mesh.")
        convert_glb(glb, fbx, obj)
        package_obj(folder, obj, archive)
        return str(glb), str(fbx), str(glb), str(archive)
    except gr.Error:
        raise
    except Exception as exc:
        raise gr.Error(f"3D generation failed: {exc}") from exc


def build_ui():
    with gr.Blocks(title="Brix 3D") as demo:
        gr.Markdown(
            "# Brix 3D\n"
            "Convert one image into a textured 3D mesh with Microsoft TRELLIS. "
            "Requires an NVIDIA CUDA GPU and Blender 4.x."
        )
        with gr.Row():
            with gr.Column():
                source = gr.Image(label="Upload a PNG, JPG or WebP image", type="pil")
                seed = gr.Number(label="Random seed", value=42, precision=0)
                submit = gr.Button("Generate 3D model", variant="primary")
            with gr.Column():
                preview = gr.Model3D(label="Interactive 3D preview")
                fbx = gr.File(label="Download FBX")
                glb = gr.File(label="Download GLB")
                obj = gr.File(label="Download OBJ + materials ZIP")
        submit.click(
            fn=generate,
            inputs=[source, seed],
            outputs=[preview, fbx, glb, obj],
            concurrency_limit=1,
        )
    return demo


if __name__ == "__main__":
    build_ui().queue().launch(
        server_name=os.getenv("BRIX_HOST", "127.0.0.1"),
        server_port=int(os.getenv("BRIX_PORT", "7860")),
    )
