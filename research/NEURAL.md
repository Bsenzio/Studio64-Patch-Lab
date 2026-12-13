# Comparing patches, convolutions and self-attention after mesh reduction

[Interactive lab](https://bsenzio.github.io/Studio64-Patch-Lab/neural/) · [Short paper, pp. 9–12](../docs/paper/Studio64_short_paper.pdf) · [All trials](../docs/neural/summary.csv) · [Training runs](../docs/neural/training.json)

## Decision for Asset Workshop

Start the import preview with the area bake. Keep the trained options available for inspection. The hybrid reduced the median filter time relative to both 21-wide NLM implementations at 64², but lost PSNR to the bake on two of three objects. A second seed exposed a substantial regression on the electrician. On the shell and bottle the time for repair, simplification and UV generation dwarfed the filter savings.

The [twelve native captures](../docs/neural/workshop) record the actual Studio64G importer and linked variants in a disposable example project. The importer reads the GLB, inspects it and saves it to a library. We timed those steps once per file, excluding startup, UI refresh and screenshots. The proposed import feature would automate steps 2 and 3. Today the lab scripts perform those steps externally.

1. Import the GLB and retain its original hash, materials and triangle count.
2. Weld and repair, decimate with quadric error to 224 triangles, pack new UVs with xatlas, then sample the closest source triangle at 256². The electrician uses the [existing component cleanup](methodology.md). The source stays intact.
3. Downsample the dominant island separately in each footprint. Restore empty texels from nearest coverage. Freeze UVs, positions, indices, normals, camera and RGB8 budget for all seven alternatives. No model sees the target reference renders as input at inference.
4. Reimport the area bake, adaptive NLM and hybrid as child GLBs. Check actual GLB counts below the native viewer. Its unused optimization target remains at 80. Inspect the 3D views and use the matched slider before deciding whether to export.

## Measurements

Values below give each object equal weight. The [42 primary rows](../docs/neural/primary.csv) keep each model and size separate. Times are means of per-object medians. All quality columns except the last refer to 64².

| Method | 64² ms | 32² ms | PSNR dB | SSIM | LPIPS | MAE | Gradient | Seam jump | 32² dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0 | 0.161 | 0.077 | 23.88501 | 0.840699 | 0.13883 | 22.5654 | 7.9715 | 12.506 | 23.6634 |
| M1 | 29.272 | 4.062 | 23.76026 | 0.837536 | 0.14978 | 23.2998 | 7.9089 | 12.383 | 23.5486 |
| M2 | 76.651 | 9.309 | 23.76920 | 0.837428 | 0.15079 | 23.2217 | 7.9394 | 12.898 | 23.5779 |
| M3 | 2.868 | 1.445 | 23.87714 | 0.840604 | 0.13904 | 22.6783 | 7.9716 | 12.465 | 23.6590 |
| M4 | 6.396 | 2.883 | 23.88310 | 0.840654 | 0.13894 | 22.6397 | 7.9722 | 12.518 | 23.6635 |
| M5 | 7.988 | 3.654 | 23.88771 | 0.839600 | 0.14007 | 22.9024 | 7.9820 | 13.100 | 23.6675 |
| M6 | 8.829 | 3.763 | 23.86332 | 0.839681 | 0.14021 | 23.0275 | 7.9785 | 13.032 | 23.6365 |

| Source | Vertices | Charts | 64² occupancy | UV error bits | Mean gap / diagonal | Confidence | Silhouette IoU | Seam pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| seashell | 216 | 18 | 48.66% | 0.0964 | 0.589% | 0.809 | 0.9639 | 88 |
| electrician | 279 | 36 | 45.75% | 0.1052 | 0.276% | 0.911 | 0.9070 | 132 |
| sunscreen | 287 | 42 | 52.73% | 0.0862 | 0.472% | 0.851 | 0.9018 | 136 |

UV error is area-weighted absolute log2 relative area distortion. Occupancy counts valid majority-chart footprints after downsampling. Gap is measured at 256². Confidence is measured on the 64² field. Each method inherits identical silhouette error (1 − IoU).

| Method | Parameters | Checkpoint bytes | Mean train s | Seed 64 dB | Seed 2026 dB |
|---|---:|---:|---:|---:|---:|
| M3 | 531 | 5161 | 0.719 | 23.87714 | 23.86600 |
| M4 | 651 | 6191 | 1.325 | 23.88310 | 23.86408 |
| M5 | 723 | 6706 | 1.418 | 23.88771 | 23.75074 |
| M6 | 1011 | 7858 | 1.339 | 23.86332 | 23.54521 |

The 24 runs took 28.81 s inside the training loops. Peak process working sets were 426.6 MiB during training and 460.5 MiB during generation and timing. The electrician shifted from 30.6384 to 29.6827 dB when the seed changed.

### Ablations at 64²

| Change | Shell dB | Electrician dB | Sunscreen dB | Mean dB | Mean SSIM |
|---|---:|---:|---:|---:|---:|
| Area bake | 20.4454 | 30.6987 | 20.5110 | 23.8850 | 0.840699 |
| 3 × 3, search 21, h 18 | 20.2162 | 30.6012 | 20.4633 | 23.7603 | 0.837536 |
| Search 7 | 20.2593 | 30.6261 | 20.4888 | 23.7914 | 0.837966 |
| Strength 9 | 20.3835 | 30.6687 | 20.5101 | 23.8541 | 0.839864 |
| Strength 36 | 20.1241 | 30.4637 | 20.2380 | 23.6086 | 0.834906 |
| Patch 9 | 20.1308 | 30.4826 | 20.4839 | 23.6991 | 0.836269 |
| Adaptive without gradient | 20.2065 | 30.5954 | 20.5032 | 23.7684 | 0.837417 |
| Adaptive with gradient | 20.2074 | 30.5967 | 20.5034 | 23.7692 | 0.837428 |
| Filter then reduce | 20.4056 | 30.6634 | 20.5054 | 23.8581 | 0.840256 |
| Reduce then filter | 20.2162 | 30.6012 | 20.4633 | 23.7603 | 0.837536 |
| Geometry attention | 20.4420 | 30.6799 | 20.5413 | 23.8877 | 0.839600 |
| Disable mask | 20.4419 | 30.6826 | 20.5408 | 23.8884 | 0.839717 |
| Zero normals | 20.4257 | 30.7148 | 20.5152 | 23.8852 | 0.840355 |
| Zero bend | 20.4580 | 30.3393 | 20.5215 | 23.7730 | 0.837936 |
| RGB555 before and after M1 | 20.1932 | 30.5740 | 20.4718 | 23.7463 | 0.836991 |
| RGB555 after M1 | 20.1938 | 30.5765 | 20.4717 | 23.7473 | 0.836955 |

The geometry removals are inference interventions on the trained M5 checkpoint. Removing the hard mask sends 79.0% of weight outside the query chart and changes mean PSNR by +0.00072 dB. The mask guarantees isolation, with no consistent quality advantage. M4 assigns 91.5% outside the chart. A high weight alone does not establish useful information transfer. M5's +0.0027 dB margin over M0 on seed 64 vanishes on repetition. The simplest neural option, M3, was the fastest trained method.

Filtering before reduction changes mean PSNR by +0.0978 dB at 29.5× the order-test time. Both paths begin with the rounded 256² projection. Their windows match in texels, so they span different physical areas. No setting was selected on these test scores.

| 64² color simulation | RGB8 dB | CI4 dB | CI8 dB | RGBA16 dB |
|---|---:|---:|---:|---:|
| M0 | 23.8850 | 23.7883 | 23.8624 | 23.8759 |
| M1 | 23.7603 | 23.6446 | 23.7481 | 23.7473 |
| M2 | 23.7692 | 23.6744 | 23.7695 | 23.7569 |
| M3 | 23.8771 | 23.7906 | 23.8458 | 23.8652 |
| M4 | 23.8831 | 23.7958 | 23.8571 | 23.8724 |
| M5 | 23.8877 | 23.7643 | 23.8742 | 23.8776 |
| M6 | 23.8633 | 23.7665 | 23.8356 | 23.8561 |

### How to read the time comparison

All primary times use [21 shuffled warm rounds](../docs/neural/interleaved.json) for each object and size, with RNG seed 64. Q1 and Q3 appear in the browser. One CPU thread runs Numba for M1/M2 and PyTorch for M3–M6. M0 gathers and packs colors from the already reduced field. Feature construction, padding and output rounding are included. Weight loading, code compilation, file I/O, training and render evaluation are excluded. The [initial sequential pass](../docs/neural/timings.json) has 11 samples for most rows and five for the matched filtering-order test. The ms column in summary.csv refers to that sequential pass. core_ms reuses the atlas. The second pass responds to scheduling variability in short calls. Machine load, runtime choice and memory allocation all affect these numbers. Use ratios from one block at a time. No claim is made about other implementations or other computers.

Training times include the 60 update loop with validation and checkpoint writes, excluding data generation and initialization. Peak working set is process-wide, cumulative across folds and includes imported libraries. No accelerator was used for learning. Dedicated GPU memory during OpenGL evaluation was not instrumented. There is no console timing. The previously recorded [mesh and bake measurements](../docs/assets/metrics/preparation.json) and fresh [import records](../docs/neural/workshop/imports.json) are separate observations. Adding them cannot recover an end-to-end trace.

## Methods and controls

- **M0** uses [the existing area bake](../scripts/bake.py). At 64² its RGB bytes and scores reproduce the previous baseline. Both 32² and 64² use the same 224 triangles. Smaller features lost to the initial reduction cannot be recovered from additional HD information in these residual models.
- **M1** uses normalized exponential weights over valid patch overlaps. The kernel divides the RGB sum of squares by 3 times overlap size times 255². Strength is 18/255. A 21 × 21 search and 3 × 3 patch are the primary setting. The UV coverage guard shared with the earlier study isolates islands. See [the 3, 5, 7 and 9 sweep](../docs/paper/window21-means.csv). The CPU port checks byte equality with the browser implementation at two conventional widths and the previous adaptive width on every object.
- **M2** adds 0.12 times half the clamped normal discrepancy, plus squared differences in bend, UV stretch, nearest-surface gap and local gradient weighted by 0.03, 0.02, 0.04 and 0.04. Bend uses face-normal dispersion from smooth corners. Stretch is absolute log2 area distortion divided by three and clipped. Gap is nearest-source distance normalized to 3% of the bounding-box diagonal and clipped. Confidence is one minus gap. These are proxies, not probabilities or principal curvatures. Gradient is the maximum same-chart cardinal-neighbor RGB distance divided by 255√3. Patch width falls from 9 to 3 in steps of two at quartiles of maximum bend, stretch or gradient.
- **M3** uses a shared linear transform over unfolded 3 × 3 RGB patches, equivalent to a convolution. Invalid taps repeat the center. A SiLU activation and pointwise head predict a bounded residual. All learned outputs add 0.2 times tanh of the prediction to the area bake, clamp and round to RGB8.
- **M4** encodes individual colors into 12 channels. One head projects queries, keys and values into eight channels each. Keys and values are averaged by UV chart and spatial bin on an 8 × 8 grid. Each valid texel uses softmax of QKᵀ / √8 over these pooled tokens. This is pooled self-attention on one atlas. Cross-attention would use a separate source for keys and values. There is no transformer stack.
- **M5** adds a learned six-channel geometry projection and subtracts squared distances between each geometry vector and its pooled mean before softmax. Geometry uses normal xyz, bend, stretch and gap scaled by (1, 1, 1, 1.5, 1, 2). Other chart logits receive negative infinity. Desired cross-seam transfers are also blocked. Chart membership is a conservative connectivity constraint. It does not model geodesics, direct HD normals or reliable matches across seam interiors.
- **M6** combines M3's bounded convolution with M5's geometry and nonlocal attention. Both local and attended channels feed the reconstruction head. Quantization runs after reconstruction and is shared across methods. No GNN was trained.

### Training and generalization

| Test | Training source | Validation source |
|---|---|---|
| Seashell | Electrician | Sunscreen |
| Electrician | Sunscreen | Seashell |
| Sunscreen | Seashell | Electrician |

Each fold trains from scratch with seeds 64 and 2026. We report seed 64 consistently. A CPU Adam optimizer runs 60 updates at 0.008 on the full 64² atlas. For each object we fix 2,048 common-foreground locations per view using seed 224. Every update draws 3,072 samples with replacement. The loss equals rendered RGB MSE + 0.05 MAE + 0.02 mean squared RGB correction in [0,1]. Visibility and diffuse factors are fixed. Texture gradients flow through bilinear sampling. Validation evaluates all 16,384 samples every five steps. The best validation loss determines the saved checkpoint. There is no test-based seed selection. Training curves store step, current minibatch loss and full validation loss. Reusing 64² weights at 32² tests resolution transfer.

Every test object is excluded from its own training and validation. The other folds reuse sources in different roles. These three familiar cases cannot establish broad generalization. Eight views are correlated repeated measurements. Two seeds expose instability but cannot yield a reliable population confidence interval. A larger, untouched dataset and matched tuning budgets are needed.

### Image, UV and hardware checks

Eight 512² orthographic yaws share encoded base color, bilinear sampling and a diffuse key. PSNR and SSIM use the full image. Background can inflate both. Foreground MAE uses the union of silhouettes. Interior MAE and first-difference disagreement use their intersection. IoU isolates silhouette overlap. LPIPS v0.1 uses SqueezeNet on the full frame in [-1,1] for the 42 primary rows. See [raw angles](../docs/neural/angles.csv) and [perceptual distances](../docs/neural/lpips.csv).

Seam error averages the absolute bilinear RGB jump between paired UV edges at ten equal subinterval midpoints per shared geometric edge. Discontinuities can be intentional. Attention leakage measures mean probability mass assigned outside the query island. It does not measure all bleeding caused by texture filtering at export. Each visualized attention vector uses the covered texel nearest the atlas center. Key mass is divided equally among contributing texels. Raw float arrays sum to one. The display normalizes each map to its own peak. See also the original [padding and border study](methodology.md).

| Size | RGB8 bytes | CI4 index + palette bytes | CI8 index + palette bytes | RGBA16 bytes | SDK TMEM for CI4 / CI8 / RGBA16 |
|---|---:|---:|---:|---:|---|
| 32² | 3,072 | 512 + 32 | 1,024 + 512 | 2,048 | 2,560 / 3,072 / 2,048 |
| 64² | 12,288 | 2,048 + 32 | 4,096 + 512 | 8,192 | 4,096 / 6,144 / 8,192 |

The [N64 manual](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro12/12-04.html) describes the indexed-texture split and palette replication. File palette payload and TMEM reservation differ. Studio64G's mksprite reported [126 conversion checks](../docs/neural/sdk.json). We retain 84 sprites that fit a single 4 KiB load. At 64², CI8 and RGBA16 need at least two tiles and appropriate display-list loads, potentially more with filtering borders. The color ablations simulate median-cut palettes followed by RGB555 rounding, or direct RGB555 with opaque alpha. They do not evaluate the SDK's exact palette choices, RDP sampling, display lists or frame rate. No emulator or hardware run was verified.

## Prior work and scope

[Buades, Coll and Morel, CVPR 2005](https://doi.org/10.1109/CVPR.2005.38) average observations by patch affinity. [Wang et al., CVPR 2018](https://openaccess.thecvf.com/content_cvpr_2018/papers/Wang_Non-Local_Neural_Networks_CVPR_2018_paper.pdf) learn non-local relationships. [Vaswani et al., NeurIPS 2017](https://papers.nips.cc/paper/2017/hash/3f5ee243547dee91fbd053c1c4a845aa-Abstract.html) formulate scaled dot-product attention. Normalized exponential averaging is shared. Hand-set patch distances and learned projections generally produce different affinities. [Zhang et al., DnCNN](https://arxiv.org/abs/1608.03981) motivate residual restoration. M3 learns a much smaller correction against rendered appearance. [Zhang et al., CVPR 2018](https://openaccess.thecvf.com/content_cvpr_2018/papers/Zhang_The_Unreasonable_Effectiveness_CVPR_2018_paper.pdf) motivate the additional perceptual metric.

The closest objective is [Pentapati et al., GeoScaler](https://arxiv.org/abs/2311.16581), which already combines geometry and rendered fidelity for texture downsampling. Our study starts from a fixed reprojected low-resolution atlas after a specific 224-triangle collapse, then compares pooled chart-masked residual attention with an area bake, explicit NLM and local CNNs. We have no head-to-head result against GeoScaler. [Li et al., CVPR 2019](https://openaccess.thecvf.com/content_CVPR_2019/papers/Li_Cross-Atlas_Convolution_for_Parameterization_Invariant_Learning_on_Textured_Mesh_Surface_CVPR_2019_paper.pdf) recover surface neighborhoods across atlas cuts. Our mask deliberately sacrifices that capability.

[Hasselgren et al., 2021](https://research.nvidia.com/publication/2021-04_appearance-driven-automatic-3d-model-simplification) use differentiable rendering to preserve appearance during simplification. [Knodt et al., Joint UV Optimization and Texture Baking](https://doi.org/10.1145/3617683) allow UVs to move. Here the training gradient reaches only a texture predictor. [Vaidyanathan et al., 2023](https://research.nvidia.com/publication/2023-08_random-access-neural-compression-material-textures) study neural compression with random-access decoding. Studio64 exports ordinary texture data and needs no neural decoder. This focused review establishes related techniques, not priority for their combination.

## Reproduction

Use Python 3.11 with an OpenGL context, the frozen repository inputs and the pinned dependencies. The LPIPS run downloads public SqueezeNet weights on first use. Regeneration replaces study outputs, so work in a fresh checkout. No Studio64 install is needed to view the results. Only the native captures and sprite rebuild require a local Studio64G installation.

```text
python -m pip install -r research/requirements-neural.txt
python scripts/neural.py
python scripts/benchmark.py
python scripts/interleave.py
python scripts/perception.py
python scripts/neural_sdk.py <path-to-mksprite>
<Studio64G-python> -B scripts/workshop.py <Studio64G-folder>
python scripts/summary_neural.py
python scripts/paper.py
python scripts/site.py
npm ci
npm run neural-viewer
node tests/validate.mjs
python tests/neural_check.py
python -m http.server --directory docs 8364
```

Use the [original protocol](methodology.md) to rebuild the underlying geometry. The neural scripts iterate over all three cases. Keep the checked-in source fields for byte-level comparisons. Raw CPU times and GPU rasterization can vary across machines.
