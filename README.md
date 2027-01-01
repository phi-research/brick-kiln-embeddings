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
  official split and the 25 km spatially blocked split. Each file is
  stored in three parts (`*_part1of3.xlsx` to `*_part3of3.xlsx`) to stay
  under GitHub's 100 MB file limit.
- `scripts/split_xlsx.py` and `scripts/merge_xlsx.py`: split a large
  spreadsheet into parts, and rebuild it from them (need `openpyxl`)
- `Paper_Visualizations/`: figures from the paper

To rebuild a full file from its parts:
```
python scripts/merge_xlsx.py data/test_dataset_spatial_split_part1of3.xlsx
```
This writes `data/test_dataset_spatial_split.xlsx`.

To be released after the paper is accepted:
- `splits/`: official and 25 km spatially blocked splits
- `scripts/`: extraction, training, and evaluation code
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
