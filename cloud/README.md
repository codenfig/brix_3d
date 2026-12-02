# Brix 3D — Hugging Face ZeroGPU deployment

This deployment builds on Microsoft's TRELLIS.2 Gradio Space rather than attempting to compile the original TRELLIS CUDA dependencies from scratch. It preserves the upstream dependency configuration and GPU decorators. Brix adds automatic GLB extraction and CPU FBX export after generation. GLB remains available if FBX conversion fails. FBX material fidelity varies.

## Setup

1. Sign into Hugging Face, verify your email, and create a public Gradio Space called brix-3d. Select ZeroGPU if your account is eligible. Do not select paid hardware unless you intend to pay.
2. On any machine with Git, Git LFS and Python 3 (or GitHub Codespaces), run:

```bash
git clone -b feature/trellis-image-to-3d https://github.com/codenfig/brix_3d.git
cd brix_3d
python3 cloud/prepare_space.py ../brix-space
cd ../brix-space
git remote rename origin upstream
git remote add origin https://huggingface.co/spaces/YOUR_USERNAME/brix-3d
git add .
git commit -m "Add Brix automatic FBX export"
git push --force-with-lease origin HEAD:main
```

Before pushing, run `git fetch origin main` so the lease reflects the existing Space branch. This replaces the initial Space template; use only a newly created empty/template Space. Authenticate with your own Hugging Face write token via Git credential prompt, never commit it. No GPU is required on the machine preparing files. Git LFS objects may be large.

The Space automatically builds. Inspect build and runtime logs. Upload an alpha-masked object image, click Generate, then download GLB and FBX when ready. The upstream background removal may call an external Space for opaque images; avoid sensitive uploads.

The preparation script fails explicitly if upstream source layout changes. Use --revision with a reviewed upstream commit to reproduce a build. The Blender wheel and runtime have not been tested on ZeroGPU; adjust the pin if needed. Free hosting eligibility, quotas and successful deployment are not guaranteed.

Official docs: https://huggingface.co/docs/hub/spaces-zerogpu
Upstream: https://huggingface.co/spaces/microsoft/TRELLIS.2
