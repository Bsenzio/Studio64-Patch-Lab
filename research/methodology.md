# Experimental protocol and limits

## Fixed-window patch study

Page 15 of M. R. Asharif’s November 23 teaching note suggests a 21 × 21 search region and square patch widths of 3, 5, 7 and 9. We apply the suggestion to a texture remapping problem. The original 11 × 11 data remain separate. We introduce no noise, keep h = 18 in byte units and preserve the exact same baked fields and RGB8 controls. At most 441 candidate centers contribute. UV and boundary rejection also limit paired offsets. Patch size describes the nominal support before clipping.

- Conventional compares color only. Its patch width is fixed.
- Adaptive uses both geometry and the width rule below, capped at the selected size. The histogram in each sweep JSON counts requested widths before clipping for valid texels.
- Fixed + geometry keeps the geometric terms but disables the width rule. At 3 × 3 it is exactly the adaptive calculation. Both labels refer to one output and timing record.

There are 192 conventional and adaptive scores (three objects × four widths × two methods × eight views). Nine additional fixed-width geometry configurations contribute 72 scores and three plain controls contribute 24. The CSV contains 288 angle rows and 36 means. In the CSV, guided denotes the additional fixed-width control. Use adaptive at size 3 for the common case. Blank filter fields for low indicate no filtering. Median time is a configuration measurement repeated on each corresponding view row, never a render time. Node uses two warm-up rounds followed by five rounds interleaved across the 33 distinct filter configurations. The exported PNGs and GLBs use the same JavaScript kernel as the worker.

Edge MAE compares horizontal and vertical signed first differences of rendered RGB. Include a pair only if both endpoints lie within both silhouettes. Pool channel errors over all included pairs for a view before averaging the eight view values. The saved common and union masks permit independent recalculation. The metric may reward smoothing misplaced detail. A smaller gradient error cannot establish recovered legibility.

The 21 × 21 study found lower edge MAE than plain on all conventional configurations, even though mean PSNR, SSIM and foreground MAE favored plain. Differences in one study cannot be attributed to window size if patch width or method also differs. Treat the ranking as exploratory, with correlated views and a single strength.

## Additional models and controls

The root assets and their recorded scores remain unchanged. The same programs run in docs/electrician and docs/sunscreen. All eight angles and all three low variants use the original study settings. The 256² correspondence field, 64² footprint averaging, patch rule, h, search window, RGB8 budget, framing per object and evaluation code are fixed across the methods. Matching is within one object. Views are correlated and three objects do not establish generality.

### Electrician

Meshy_AI_Mexican_electrician_in_Queretaro_wiry_20261206_texture.glb has SHA-256 `7f9d36dd05e2f7af58c8d91dd529a7fa399dcf739085ae24cce6dd8d2c8e475b`. The three RGB maps decode to 36 MiB. A direct simplification left open edges. On the working copy only, remove components with bounding-box diagonal below 0.065 source units after welding and duplicate removal. Close holes up to 24 edges with the self-intersection guard off, then apply the original decimator. This is a case-specific adjustment. It discards small detached features and does not guarantee the absence of self-intersections. Four closed components, 120 positions and 36 charts remain. Multiply positions by two at render time for all four variants because the source extents are about half the other models. Stored positions are unchanged by this display scale.

The original contains zero-length normals at indices 3470 and 3706. The high.glb comparison and color projection retain the original bytes. scripts/repair_normals.py separately writes repaired.glb by replacing only these two normals with the normalized cross products of their respective incident triangles. It is excluded from all measurements.

### Sunscreen

Meshy_AI_surreal_sunscreen_3d_20261022_image-to-3d-texture.glb has SHA-256 `0439e5e6491c4b8e62b031121b6630e40f54dcbf2810bb4efe3cfe1deeeb2889`. The 4096² base color and normal maps plus a 2048² metallic-roughness map decode to 108 MiB. The reduction has one closed component, 102 positions and 42 charts. All variants retain the original display scale. The label becomes unreadable and the umbrella changes shape. Adaptive SSIM exceeded plain reprojection in five views, yet its mean was lower by 0.000014. Plain reprojection had higher PSNR and lower foreground MAE in every view.

## Seashell provenance and geometry

The prior repository contained one HTML prototype. The named Studio64_Seashell_Lab.zip was unavailable. The similarly named Meshy ZIP contained an FBX and texture maps. The reference is the separate original GLB, with one indexed primitive, an identity node and four embedded 2048² RGB JPEGs. Counts use indexed triangles and POSITION accessor entries, including chart seams. Decoded RGB8 byte counts exclude mipmaps, driver padding and container compression. A has 50,331,648 bytes across four maps. Each reduced variant has one 12,288-byte base color.

On a copy, PyMeshLab welds identical positions, removes duplicate faces, repairs nonmanifold edges and vertices, and closes holes with at most 24 edges before quadric collapse. The accepted mesh has two closed components and 114 vertices before chart splits. The code checks for a two-manifold mesh with no boundary edges. A first unconstrained decimation produced duplicates and was discarded. xatlas packs 18 charts with a one-pixel padding request at nominal resolution 64. Coordinates are additionally remapped into [0.02, 0.98]. Coarse sampling can still shrink gutters. Normal interpolation uses vertex normals computed before splitting.

The original Studio64 texture_baking.py uses Blender atlases, padding and coverage checks. prepare_glb.py probes mksprite and budgets 4,096 bytes. This independent experiment uses closest-point barycentrics in libigl for an inspectable correspondence field. No Studio64 project files were changed.

## Surface samples and support

For a covered 256² texel center, interpolate the reduced position. Project it onto the nearest original triangle and use its barycentric UVs to bilinearly sample wrapped base color in encoded RGB space. Mean nearest-point distance was 0.589% of the bounding-box diagonal. This proxy does not guarantee a correct match on a thin wall. The box reduction chooses the most frequent nonempty chart per footprint (lowest ID on ties) and averages only samples on it. Round colors to bytes and renormalize normals. Uncovered samples are copied from the nearest covered texel by Euclidean distance transform. Only covered samples enter filtering. Padding is regenerated after filtering.

Each little-endian field-N.bin row contains 11 float32 values per texel in row-major order. These are chart ID (zero outside), three RGB values, three normal components, bend, distortion, projection gap and nearest valid flat index. Weighted per-footprint averages follow normalization. The 64² field has 1,993 supported footprints. Occupancy instead counts covered texel centers in a native-resolution OpenGL UV pass, including each covered texel once. UV components in the figures use shared exported vertex indices. The displayed bleed diagnostic compares a 3 × 3 box on zero-filled and nearest-padded colors, masked after filtering.

## Patch reconstruction

The conventional baseline uses the normalized weighted sum from [Buades, Coll & Morel](https://csc320.yani.ai/readings/Buades_CVPR2005.pdf). M. R. Asharif's teaching note of November 23, 2026 explains this established method. It does not establish the proposed geometry extension. There is no independent additive noise injected here.

For both filters, the search is clipped to bounds, includes self, and rejects other chart IDs. Patch distance uses only offsets where both samples belong to the center chart. Conventional NLM uses equal-weight RGB MSE on [0,1], weight exp(-MSE / (18/255)²), and divides the weighted central colors by total weight. The shell baseline has a fixed 9 × 9 patch and 11 × 11 search. Uploads use unmasked conventional NLM only, with browser resizing to a square and white background for transparency.

The experimental distance adds the following terms to color MSE. All scalar features are clipped to [0,1].

| Coefficient | Dissimilarity |
|---:|---|
| 0.12 | Half of one minus the dot product of unit normals |
| 0.03 | Squared difference in bend, estimated as (1 minus length of mean face-corner normal) / 0.14 |
| 0.02 | Squared difference in absolute relative log2 area change divided by 3 |
| 0.04 | Squared difference in nearest-point distance divided by 3% of source diagonal |

Relative area change is the ratio of fractional UV triangle area to fractional surface triangle area. The reported distortion is the surface-area-weighted mean absolute log2 ratio before clipping. For adaptive patches the maximum of normalized bend and distortion selects size 9, 7, 5 or 3 in increasing quartiles, capped by the chosen patch size. The coefficients and thresholds are heuristics. The worker and Node share docs/js/nlm.mjs. Worst-case work scales with texel count times search area times patch area. Timing excludes field load, image decoding and writing, using five sequential Node runs after two warm-ups per method. Timing order and load were uncontrolled. Mesh time includes atlas generation. Bake time includes all four reductions and field output.

## Evaluation

The metric pass is independent of the interactive Three.js preview. Render the actual exported geometry and base colors in an origin-centered orthographic frame of width 2.28, 512², yaw 0 to 315° in 45° steps, no culling or multisampling. Use clamp-to-edge bilinear RGB with no mipmaps, a common dark background and diffuse multiplier 0.54 + 0.46 max(0, n · L), with camera-space L proportional to (-0.45, 0.72, 1). Compute per-view PSNR (peak 255), [SSIM](https://www.ece.uwaterloo.ca/~z70wang/research/ssim/) with scikit-image defaults (7 × 7, channel average) and mean absolute channel error over the union of rendered silhouettes. Average the eight view scores arithmetically. The stored PNGs show the RGB inputs. The render pass keeps alpha internally for the MAE mask.

These are same-view image metrics. No UV-to-UV image metric is valid between A and B. The scores include silhouette errors, and background affects PSNR and SSIM. No LPIPS model was used. This study does not test generalization, novelty, performance on real games, palette fidelity, emissive or normal-map reconstruction. Next steps include separate geometry-weight and patch-size ablations, more shapes, elevations, prefilter reconstruction and CI4 renders.

## Hardware check

Each reduced asset has a single opaque, double-sided material. A native renderer would need to replace PBR material state with explicit combiner, lighting and culling choices. For the electrician the cache estimate below gives 41 batches and 622 loads with a maximum S10.5 rounding error of 0.015621 texel. For sunscreen it gives 36 batches and 548 loads with 0.015614 texel. The same SDK byte counts below were measured for all nine reductions.

The classic [Fast3D vertex interface](https://ultra64.ca/files/documentation/online-manuals/functions_reference_manual_2.0i/gsp/gSPVertex.html) has a 16-entry cache and S10.5 texture coordinates. For the shell, using original triangle order and flushing before a triangle would exceed 16 distinct indices gives 37 batches and 549 vertex loads with no reuse between batches. This is an estimate, not an optimized command stream. Rounding UV × 64 to 1/32 texel produces a maximum coordinate error of 0.015610 texel before applying any runtime texture scaling.

| Format | Texel payload | Logical RGBA16 palette | mksprite TMEM | Consequence |
|---|---:|---:|---:|---|
| RGBA16 | 8,192 B | none | 8,192 B | e.g. 64 × 32 tiles |
| CI8 | 4,096 B | 512 B | 6,144 B | e.g. 64 × 32 index tiles plus TLUT |
| CI4 | 2,048 B | 32 B | 4,096 B | single 16-color atlas |

The [RDP texture memory rules](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro12/12-04.html) place CI indices in lower TMEM and reserve the upper half for palette lookups. Example tiles specify capacity only. Filter borders may need smaller tiles with overlap and triangle clipping or adjusted coordinates. SDK numbers use mksprite -v -c 0 -f FORMAT with no mipmaps. The CI4 sprites are libdragon conversions. They are not display lists. Hardware and emulator appearance remain untested.

Related geometry work: [Garland and Heckbert, Surface Simplification Using Quadric Error Metrics](https://publications.ri.cmu.edu/surface-simplification-using-quadric-error-metrics).
