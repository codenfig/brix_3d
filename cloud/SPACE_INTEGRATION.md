# Integrate FBX into codenfig/brix-3d

Use the duplicated Microsoft TRELLIS.2 Space. Keep its SDK configuration and existing dependencies.

1. Upload cloud/brix_export.py from this repository as brix_export.py at the Space root.
2. Append `bpy==4.5.3` to requirements.txt (requires compatible Python, normally 3.11 or 3.12; verify wheel availability).
3. Append libgl1, libegl1, libx11-6, libxi6, libxrender1, libxxf86vm1, libsm6, one per line, to packages.txt.
4. In app.py add `from brix_export import export_fbx` after `import spaces`. Change `extension_webp=True` to `extension_webp=False` for Blender import compatibility.
5. Immediately after the download_btn declaration add `fbx_download = gr.File(label="Download FBX")` with the same indentation. Add `glb_path_state = gr.State()` beside output_buf. Change extract_glb return to `return glb_path, glb_path, glb_path`. Change its event outputs to `[glb_output, download_btn, glb_path_state]` and chain `.success(export_fbx, inputs=[glb_path_state], outputs=[fbx_download])`. This avoids relying on DownloadButton as an input component. Optionally chain the extraction handler after successful generation for one-click export, retaining the existing manual extraction button.
6. Wait for rebuild, generate an asset and extract GLB. Confirm FBX appears and opens in Blender.

These instructions were checked against the public upstream app.py structure, not the private or inaccessible destination Space. Runtime and wheel compatibility remain untested. The old prepare_space.py is experimental; prefer this manual procedure until it is revised. No credentials are needed for browser edits while logged into Hugging Face.
