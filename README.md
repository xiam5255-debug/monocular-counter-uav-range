# Monocular Counter-UAV Range Prediction Dataset

**Version 1.1.0** · [Video archive and all versions](https://doi.org/10.5281/zenodo.25664420) · [Evaluation protocol](PROTOCOL.md)

This release connects each result to the box-width series, video frame indices and evaluation protocol used for the paper. It covers short-horizon prediction from monocular video of an approaching UAV. The MP4 files remain byte-identical to the original video release. The annotation and evaluation files in this version supersede the original snapshot.

## Data coverage

| Group | Videos | MP4 frames | Analysis samples | Purpose |
|---|---:|---:|---:|---|
| S1–S10 | 10 | 2,523 | 2,381 | Recorded tracks for leave-one-sequence-out (LOO) evaluation |
| S11–S13 | 3 | 550 | 749 | Two resampled trajectories and a synthetic control |
| 44, 45, 46 and a-1 through j-1 | 13 | 7,169 | 3,883 | Range analysis on manual boxes |
| Total | 26 | 10,242 | 7,013 | See [sequence counts](metadata/sequence_summary.csv) |

Samples include resampled widths. They must not be interpreted as distinct source frames, independent trials or a count of verified labels. The 2,381 recorded-track samples include one flagged historical S3 endpoint. The 13 manual sequences contain 3,941 annotation rows before width filtering. Seven yield 511 same-frame windows. All windows overlap by design.

## Run the checks

Use Python 3.12 with NumPy. No videos, detector weights, network connection or GPU are needed for the numerical checks.

```sh
python -m pip install numpy
python scripts/evaluate.py --out ../recomputed
```

To check downloaded MP4 files, add `--videos PATH_TO_VIDEO_DIRECTORY`. The video manifest uses relative names. If using the original video ZIP, point to its extracted `videos` directory. The smaller repository bundle is sufficient for all trajectory experiments.

```sh
python -m pip install -r requirements.txt
python scripts/train.py loo --out ../loo.csv
python scripts/train.py noise --out ../noise.csv
python scripts/train.py loo --corrected --out ../loo_without_s3_endpoint.csv
```

The first check recomputes the deterministic metrics, inspects the recorded model outputs and checks file hashes. The training commands rerun the neural models. Their results can vary across numeric libraries and hardware. See [training details](scripts/README.md).

## Paper to files

| Paper result | Files | Reproduced values |
|---|---|---|
| Fig. 1 | `annotations/manual/g-1.csv` | First width over 117 px in frames 175–210 at frame 205 |
| Fig. 2(c) | `tracks/`, `controls/`, `extras/S3_archived_endpoint.csv`, `results/loo.csv` | Constant 30.5%, reciprocal 14.6%, MLP 14.4% |
| Fig. 2(d), Table 4 | `detections/`, `splits/paired_windows.csv` | 511 windows, 10.5% and 3.6% median errors |
| Figs. 3–4 | `detections/S2.csv`, `splits/s2_gate.csv` | Frames 56–91 predict 191.2 px at frame 151, or 6.88 m |
| Fig. 5 | `tracks/S5.csv` through `S8.csv`, `results/speed.csv` | Time compression by factors 1, 2, 3 |
| Fig. 6 | `splits/manual_windows.csv`, `results/range_bins.csv`, `results/tolerance.csv` | 2,532 windows, 55.2% and 14.9% within 10% |
| Table 3 | `results/noise.csv` | Separate MLP and GRU experiment at three test noise levels |

## Scope and reuse

The sample is a controlled selection of clips with usable observation intervals. Full acquisition recordings and discarded clips are outside the release. The original source-to-clip editing log is incomplete. The results describe the evaluated sequences and should not be interpreted as an unbiased field detection rate. The scope is trajectory-level evaluation. Detector training, detector weights, independent laser range truth and camera-specific timing tests are outside this package.

Data and released videos are under [CC BY 4.0](LICENSE-DATA.md). Evaluation code is under [MIT](LICENSE). Cite the dataset version and the [persistent record](https://doi.org/10.5281/zenodo.25664420). See [changes since v1.0.0](CHANGELOG.md).
