# Studio64 Patch Lab

[Open the research site](https://bsenzio.github.io/Studio64-Patch-Lab/) · [Short paper](docs/paper/Studio64_short_paper.pdf) · [Protocol and limitations](research/methodology.md)

**Geometry-Guided Adaptive Patch Reconstruction for Low-Polygon Texture Remapping**

[Seashell](https://bsenzio.github.io/Studio64-Patch-Lab/) · [Electrician](https://bsenzio.github.io/Studio64-Patch-Lab/electrician/) · [Surreal sunscreen](https://bsenzio.github.io/Studio64-Patch-Lab/sunscreen/) · [Combined measurements](docs/paper/comparison.csv)

## Neural Texture Reconstruction Laboratory

[Compare seven methods](https://bsenzio.github.io/Studio64-Patch-Lab/neural/) · [Engineering report and literature](research/NEURAL.md) · [Training](scripts/neural.py) · [Checkpoints](research/weights) · [Full results](docs/neural/summary.csv) · [Shuffled CPU trials](docs/neural/interleaved.json)

The third study adds four trained alternatives, 32² and 64² models, native Asset Workshop captures, SDK conversions and paired timing and quality measurements. The original two studies follow.

## Original comparison

Each object has one 224-triangle mesh, three 64 × 64 RGB8 base colors and eight matched camera angles. Plain reprojection led the mean PSNR, SSIM and foreground MAE on each object. Adaptive NLM scored between plain reprojection and conventional NLM on average. These are three trials with a single parameter setting. Compare methods within each row because framing, geometry and background coverage differ across objects.

| Trial | Source triangles | Export vertices A → B | PSNR plain | PSNR NLM | PSNR adaptive | Adaptive minus plain SSIM |
|---|---:|---:|---:|---:|---:|---:|
| [Shell](docs/assets/metrics/results.json) | 535,010 | 297,006 → 216 | 20.445 | 20.171 | 20.234 | −0.008331 |
| [Electrician](docs/electrician/assets/metrics/results.json) | 4,699 | 3,802 → 279 | 30.699 | 30.515 | 30.614 | −0.000846 |
| [Sunscreen](docs/sunscreen/assets/metrics/results.json) | 890,278 | 466,523 → 287 | 20.511 | 20.498 | 20.505 | −0.000014 |

## Fixed-window study

[Open the 21 × 21 study](https://bsenzio.github.io/Studio64-Patch-Lab/#patches) · [Means](docs/paper/window21-means.csv) · [Per-view results](docs/paper/window21-views.csv)

The first study above used 11 × 11 searches. The second study varies patch width with a 21 × 21 search, h = 18 and the same geometry and input texels. For conventional NLM, 3 × 3 gave the highest average PSNR on the shell and electrician, and 9 × 9 led on the sunscreen. The unfiltered control scored higher on mean PSNR and SSIM and lower on foreground MAE for all three models. The edge metric favored filtering. See pages 7 and 8 of the paper for the controls and limits.

The study panel compares matched views, nearest-neighbor texture previews and amplified differences. Each row can send its exact parameters to the browser worker. Select “Fixed + geometry” to isolate geometric weighting from changes in support.

To rebuild from the checked-in 64² fields after installation, run these commands at the repository root. The two sweep scripts cover all three cases regardless of STUDIO64_CASE. The browser check expects the server described below.

```sh
node scripts/sweep.mjs
python scripts/sweep.py
python scripts/site.py
python scripts/paper.py
python tests/sweep_check.py
node tests/validate.mjs
python tests/study_browser.py http://127.0.0.1:8364/
```

The scripts write intermediate RGBA files locally. Timings depend on CPU load. Original controls are checked against the saved renders before accepting a new sweep. Review the paper prose if the measurements change.

## Run locally

The published files are self-contained. With Python installed, run `python -m http.server 8364 --bind 127.0.0.1 --directory docs` here and open http://127.0.0.1:8364/. Use a WebGL 2 browser. The site loads real GLBs, and image uploads stay in the browser. The default simulator uses the same code and inputs as the offline experiment. No client-side filtering is required for the models. Pages publishes main from /docs.

## Reproduce

The reference in `docs/assets/models/high.glb` is the original Meshy_AI_a_spiral_seashell_with_Okinawa_20260602_texture.glb, SHA-256 `6487e8af223dd6286324a02b9b7ded6d2a60ee9a0e9cc9eb0d2a281a931793cc`. It retains all material maps. The teaching note is cited in the paper and is not redistributed.

Run commands from the repository root in a clean checkout. The published run used Windows x64, Python 3.11, Node 26.13, Chrome and an OpenGL 3.3+ AMD Vega 11 context. Install Python dependencies in a virtual environment with `python -m pip install -r requirements.txt` and use `npm ci`. Select a model by setting `STUDIO64_CASE` to `electrician`, `sunscreen` or `seashell` (default). For example in PowerShell use `$env:STUDIO64_CASE="electrician"` before running the commands. The site and paper scripts always combine all three experiments. Keep the checked-in bake for a controlled filter comparison. To reproduce that comparison skip the first command below. Running the full procedure rewrites generated assets. Mesh repair and chart packing can vary between runs or platforms. Verify topology and review the paper prose, table summary and captions before publishing a new run.

```sh
python scripts/bake.py
node scripts/filter.mjs
python scripts/render.py
python scripts/plate.py
python scripts/repair_normals.py
python scripts/site.py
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

Start the local server in another terminal for the last test. Chrome must be installed. The browser test also accepts the public URL, saves desktop and mobile screenshots in the parent directory and compares downloaded bytes against this checkout. Repeat the offline check with each case selected. Repeat the browser check with the /electrician/ and /sunscreen/ paths. The three untouched sources have generated-tangent warnings. The electrician original also has two zero normals. The validator test reports and asserts those known issues, and checks the separate repaired copy and all reductions for zero errors. The matched RGB pass does not use a normal map.

The engineering reference is RetroArcDo Studio64. Assets are N64-oriented GLBs and optional CI4 sprites. No native Fast3D display list or hardware certification is supplied.
