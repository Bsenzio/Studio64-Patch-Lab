# Studio64 Patch Lab

[Open the research site](https://bsenzio.github.io/Studio64-Patch-Lab/) · [Short paper](docs/paper/Studio64_short_paper.pdf) · [Measurements](docs/assets/metrics/results.json) · [Protocol and limitations](research/methodology.md)

**Geometry-Guided Adaptive Patch Reconstruction for Low-Polygon Texture Remapping**

One spiral shell, one 224-triangle mesh, three different 64 × 64 base colors. The unfiltered reprojection has the best mean scores across eight matched views in this experiment. The proposed adaptive filter recovers some of the loss relative to conventional NLM. Results describe this sample and parameter setting only.

| Model | Triangles | Vertices | Maps | Mean PSNR | Mean SSIM | Foreground MAE |
|---|---:|---:|---|---:|---:|---:|
| A · Reference | 535,010 | 297,006 | 4 × 2048² | reference | reference | reference |
| B · Reprojected | 224 | 216 | 1 × 64² | 20.445 | 0.72218 | 24.47 |
| C · NLM | 224 | 216 | 1 × 64² | 20.171 | 0.71161 | 26.07 |
| D · Experimental adaptive | 224 | 216 | 1 × 64² | 20.234 | 0.71385 | 25.72 |

## Run locally

The published files are self-contained. With Python installed, run `python -m http.server 8364 --bind 127.0.0.1 --directory docs` here and open http://127.0.0.1:8364/. Use a WebGL 2 browser. The site loads real GLBs, and image uploads stay in the browser. The default simulator uses the same code and inputs as the offline experiment. No client-side filtering is required for the models. Pages publishes main from /docs.

## Reproduce

The original lab archive and prior draft were unavailable. This is a new experiment using the verified source, not a reconstruction of undocumented earlier scores. The reference in `docs/assets/models/high.glb` is the original Meshy_AI_a_spiral_seashell_with_Okinawa_20260602_texture.glb, SHA-256 `6487e8af223dd6286324a02b9b7ded6d2a60ee9a0e9cc9eb0d2a281a931793cc`. It retains all material maps. The teaching note is cited in the paper and is not redistributed.

Run commands from the repository root in a clean checkout. The published run used Windows x64, Python 3.11, Node 26.13, Chrome and an OpenGL 3.3+ AMD Vega 11 context. Install Python dependencies in a virtual environment and use `npm ci`. Keep the checked-in bake for a controlled filter comparison. To reproduce that comparison skip the first command below. Running the full procedure rewrites generated assets. Mesh repair and chart packing can vary between runs or platforms. Verify topology and review the paper prose, table summary and captions before publishing a new run.

```sh
python scripts/bake.py
node scripts/filter.mjs
python scripts/render.py
python scripts/plate.py
python scripts/paper.py
```

1. Bake reads the packed source GLB, repairs a working mesh, decimates, unwraps, reprojects and writes the unfiltered GLB and the four resolution fields.
2. Node generates the filtered texels and median timings. The browser worker imports the same ES module.
3. Render embeds the new textures into B's mesh and measures all eight views. Plate renders the two halves of the title illustration. The paper uses the saved figures and data.
4. To refresh the optional libdragon sprites run `python scripts/sdk.py` with Pyrite64 SDK mksprite on PATH, or supply its executable path as the first argument. See [hardware notes](research/methodology.md#hardware-check).
5. For viewer source changes run `npx esbuild scripts/viewer.js --bundle --minify --format=esm --outfile=docs/vendor/viewer.js`. Three.js and the two Latin webfonts ship locally with their licenses. No bundling is needed for the other JS files.

## Verify

```sh
python -m pip install -r requirements.txt
npm ci
node tests/validate.mjs
python tests/check.py
python tests/site.py http://127.0.0.1:8364/
```

Start the local server in another terminal for the last test. Chrome must be installed. The browser test also accepts the public URL, saves desktop and mobile screenshots in the parent directory and compares downloaded bytes against this checkout. The untouched source has a validator warning for generated tangents. The matched RGB pass does not use a normal map.

Original engineering reference: RetroArcDo Studio64. Assets are N64-oriented GLBs and optional CI4 sprites. No native Fast3D display list or hardware certification is supplied.
