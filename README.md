# Brick-kiln-embeddings

Data and code for the paper "Foundation Models for Brick Kiln Detection"
by T. H. Butt, M. Ahmad, H. M. Abubakar, U. Nazir, and S. Khalid.

## Overview
We test frozen foundation-model embeddings for brick kiln screening and
oriented detection on SentinelKilnDB (114,289 Sentinel-2 patches from
India, Bangladesh, Pakistan, and Afghanistan).

## Embeddings
| Name | Dimensions | Spatial support |
|---|---|---|
| DINOv3-SAT | 1024 | whole 1.28 × 1.28 km patch |
| TESSERA (2024) | 128 | patch-center pixel |
| AlphaEarth (2024) | 64 | patch-center pixel |

## Contents
Available now:
- `data/`: test-set embeddings with coordinates and class labels, for the
  official split and the 25 km spatially blocked split. Files over 100 MB
  are split into parts (`*_partNofM.xlsx`); stack the parts in order to
  rebuild the full table.
- `Paper_Visualizations/`: figures from the paper

To be released after the paper is accepted:
- `splits/`: official and 25 km spatially blocked splits
- `scripts/`: extraction, training, and evaluation
- `weights/`: trained models or download links

## Note on the official split
84.3% of official test patches overlap a training or validation patch.
Use the spatially blocked split to avoid this overlap.

## License and attribution
Derived from SentinelKilnDB (CC BY-NC 4.0). Changes: added embeddings
and a spatially blocked split. The embedding models and products remain
subject to their own terms.

## Citation
Manuscript in preparation.
