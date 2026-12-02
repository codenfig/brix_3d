"""Patch an existing duplicated TRELLIS.2 Space without replacing its history."""
import ast
import os
import tempfile
from pathlib import Path
import subprocess
import sys

SPACE = "codenfig/brix-3d"

def replace(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError("Unexpected upstream layout: " + old)
    return text.replace(old, new, 1)

def main():
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise SystemExit("Set the HF_TOKEN GitHub Actions secret first.")
    subprocess.run([sys.executable, "-m", "pip", "install", "huggingface_hub"], check=True)
    from huggingface_hub import HfApi, hf_hub_download, CommitOperationAdd
    api = HfApi(token=token)
    info = api.repo_info(SPACE, repo_type="space")
    revision = info.sha
    def read(name):
        return Path(hf_hub_download(SPACE, name, repo_type="space", revision=revision, token=token)).read_text()
    app = read("app.py")
    req = read("requirements.txt")
    packages = read("packages.txt")
    if "from brix_export import export_fbx" not in app:
        app = replace(app, "import spaces\n", "import spaces\nfrom brix_export import export_fbx\n")
        app = replace(app, "extension_webp=True", "extension_webp=False")
        app = replace(app, "return glb_path, glb_path", "return glb_path, glb_path, glb_path")
        app = replace(app, 'download_btn = gr.DownloadButton(label="Download GLB")', 'download_btn = gr.DownloadButton(label="Download GLB")\n                    fbx_download = gr.File(label="Download FBX")')
        app = replace(app, "output_buf = gr.State()", "output_buf = gr.State()\n    glb_path_state = gr.State()")
        app = replace(app, "outputs=[glb_output, download_btn],\n    )", "outputs=[glb_output, download_btn, glb_path_state],\n    ).success(export_fbx, inputs=[glb_path_state], outputs=[fbx_download])")
        app = replace(app, "outputs=[output_buf, preview_output],\n    )", "outputs=[output_buf, preview_output],\n    ).success(lambda: gr.Walkthrough(selected=1), outputs=walkthrough).success(\n        extract_glb, inputs=[output_buf, decimation_target, texture_size],\n        outputs=[glb_output, download_btn, glb_path_state],\n    ).success(export_fbx, inputs=[glb_path_state], outputs=[fbx_download])")
    ast.parse(app)
    exporter = Path(__file__).with_name("brix_export.py").read_text()
    ast.parse(exporter)
    if not any(line.strip().startswith("bpy") for line in req.splitlines()):
        req += "\nbpy==4.5.3\n"
    for package in ("libgl1", "libegl1", "libx11-6", "libxi6", "libxrender1", "libxxf86vm1", "libsm6"):
        if package not in packages.splitlines():
            packages += "\n" + package + "\n"
    files = {"app.py": app, "requirements.txt": req, "packages.txt": packages, "brix_export.py": exporter}
    operations = [CommitOperationAdd(path_in_repo=name, path_or_fileobj=value.encode()) for name,value in files.items()]
    result = api.create_commit(repo_id=SPACE, repo_type="space", operations=operations,
        parent_commit=revision, commit_message="Integrate automatic Brix 3D FBX export")
    print(result.commit_url)

if __name__ == "__main__":
    main()
