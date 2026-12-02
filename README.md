# Brix 3D

Python image-to-3D application using Microsoft's original TRELLIS image-to-3D model and Blender to export FBX, GLB and OBJ.

## Features

- Upload an image in a local Gradio interface
- Generate a textured GLB mesh using pretrained TRELLIS weights
- Preview 3D output and download FBX, GLB or a ZIP containing OBJ/MTL/textures
- Single-generation GPU queue and actionable dependency checks

## Prerequisites

- Linux (recommended), NVIDIA CUDA-capable GPU with sufficient VRAM (16 GB or more recommended)
- A working installation of [Microsoft TRELLIS](https://github.com/microsoft/TRELLIS) with its CUDA dependencies and model requirements
- Blender 4.x with its CLI executable on `PATH`, or `BLENDER_PATH` set to its full path

## Install

Install the [original TRELLIS repository](https://github.com/microsoft/TRELLIS) and activate its environment, following its current documentation. Then clone this repository and install the UI dependency in the TRELLIS environment:

```bash
git clone https://github.com/codenfig/brix_3d.git
cd brix_3d
pip install -r requirements.txt
```

Make the TRELLIS package importable either by installing it in the active environment or setting `PYTHONPATH` to its checkout root:

```bash
export PYTHONPATH=/path/to/TRELLIS:$PYTHONPATH
python app.py
```

Open <http://127.0.0.1:7860>. The first inference downloads `microsoft/TRELLIS-image-large` weights. This app does not contain or train the AI model.

## Notes

- Inferred invisible surfaces may not be physically accurate.
- GLB is the primary textured asset; material appearance in FBX/OBJ depends on downstream software.
- Generated assets remain in your operating system's temporary directory until manually removed.
- Run locally; no authentication, retention policy, or hardening is included for public hosting.
- GPU inference and Blender export require external dependencies and hardware; automated tests cover only dependency-free helpers.

## Verify

```bash
python -m compileall -q app.py convert.py
python -m unittest discover -s tests -v
```
