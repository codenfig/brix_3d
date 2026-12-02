"""Prepare a Hugging Face Space from the upstream TRELLIS.2 Space."""
import argparse
import ast
from pathlib import Path
import shutil
import subprocess

UPSTREAM = "https://huggingface.co/spaces/microsoft/TRELLIS.2"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("Upstream layout changed: " + old[:100])
    return text.replace(old, new, 1)


def patch_app(text):
    text = replace_once(text, "import spaces\n", "import spaces\nfrom brix_export import export_fbx\n")
    text = replace_once(text, "extension_webp=True", "extension_webp=False")
    text = replace_once(text, 'download_btn = gr.DownloadButton(label="Download GLB")',
        'download_btn = gr.DownloadButton(label="Download GLB")\n                    fbx_download = gr.File(label="Download FBX")')
    text = replace_once(text, "outputs=[glb_output, download_btn],\n    )",
        "outputs=[glb_output, download_btn],\n    ).success(export_fbx, inputs=[download_btn], outputs=[fbx_download])")
    text = replace_once(text, "outputs=[output_buf, preview_output],\n    )",
        "outputs=[output_buf, preview_output],\n    ).success(\n        lambda: gr.Walkthrough(selected=1), outputs=walkthrough\n    ).success(\n        extract_glb, inputs=[output_buf, decimation_target, texture_size],\n        outputs=[glb_output, download_btn]\n    ).success(export_fbx, inputs=[download_btn], outputs=[fbx_download])")
    ast.parse(text)
    return text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    parser.add_argument("--revision", default="main")
    args = parser.parse_args()
    dst = args.destination
    if dst.exists():
        raise SystemExit("Choose a new destination directory.")
    subprocess.run(["git", "clone", UPSTREAM, str(dst)], check=True)
    subprocess.run(["git", "-C", str(dst), "checkout", args.revision], check=True)
    subprocess.run(["git", "-C", str(dst), "lfs", "pull"], check=True)
    app = dst / "app.py"
    app.write_text(patch_app(app.read_text()))
    shutil.copy2(Path(__file__).with_name("brix_export.py"), dst)
    req = dst / "requirements.txt"
    with req.open("a") as f:
        f.write("\n# Brix 3D CPU FBX exporter\nbpy==4.5.3\n")
    packages = dst / "packages.txt"
    with packages.open("a") as f:
        f.write("\nlibgl1\nlibegl1\nlibx11-6\nlibxi6\nlibxrender1\nlibxxf86vm1\nlibsm6\n")
    readme = dst / "README.md"
    readme.write_text(readme.read_text().replace("title: TRELLIS.2", "title: Brix 3D", 1))
    print("Prepared Space at", dst)


if __name__ == "__main__":
    main()
