# Monocular Counter-UAV Range Prediction Dataset

A controlled 4K visible-light benchmark for short-horizon UAV range prediction from box-width trajectories. The dataset was assembled to evaluate the box-width criterion and the lightweight monocular prediction framework in the accompanying ICME 2027 paper.

## At a glance

- **26 evaluation sequences, 7,155 frames**
- **13 detector-track sequences**: S1-S10 (2,523 frames; 2,103 manually verified) plus controls S11-S13 (749 frames)
- **13 manual-annotation sequences**: 44, 45, 46 and a-1 ... j-1 (3,883 frames after the w > 2 px filter; 3,941 frames before filtering)
- **4K 60 fps** for the main sequences; S11/S12 are legacy control clips resampled to 60 fps for width-sequence evaluation
- **511 same-frame paired windows** from b-1, d-1, h-1, g-1, f-1, 44 and c-1
- Only a monocular visible-light camera is required; no radar or LiDAR

## Repository layout

```text
annotations/
  manual/        44, 45, 46, a-1 ... j-1   (manual per-frame boxes)
  detector/      S1 ... S10                 (detector boxes after manual verification)
tracks/          S1 ... S10                 (verified width/track sequences)
controls/        S11, S12, S13              (width trajectories for controls)
metadata/        calibration.json, stats_s1_s10.json, sequence_summary.csv
splits/          loo13.json, paired7.json
videos/          VIDEO_MANIFEST.csv         (videos are hosted on Zenodo, not Git)
```

The 26 MP4 videos (about 1.74 GB) are **not stored in this Git repository** because GitHub rejects files over 100 MiB and the full video set exceeds the ordinary repository budget. The released dataset, including the videos, repository snapshot, annotations, and metadata, is available at **https://doi.org/10.5281/zenodo.25664421**. See `videos/VIDEO_MANIFEST.csv` for the file mapping.

## Annotation format

`annotations/manual/*.csv` and `annotations/detector/*.csv` use:

```text
frame,x1,y1,x2,y2,verified
```

- `frame` is zero-based within its sequence;
- `x1,y1,x2,y2` are pixel coordinates in the 4K frame;
- `verified=1` denotes a manually verified box;
- one manual sequence contains 3,941 rows; the paper reports 3,883 after retaining widths greater than 2 px.

`tracks/*.csv` and `controls/*.csv` are width sequences:

```text
frame,w
```

or the native `frame,x,y,w,h,...` form documented in the corresponding files. S11 is the mountain control (from the legacy `1无人机` recording, reversed and resampled), S12 is the terrace control (from the `v3_field` sequence, resampled), and S13 is the synthetic constant-speed sequence.

## Evaluation protocol

- Input: a 36-frame (0.6 s) box-width window;
- Lead: 60 frames (1 s);
- Thirteen-fold leave-one-sequence-out protocol over S1-S13 as listed in `splits/loo13.json`;
- Prediction branches: constant width, reciprocal-width extrapolation, and the learned width-sequence predictor;
- The same-frame control uses 511 paired detector/manual windows over the seven sequences listed in `splits/paired7.json`;
- Valid width windows require positive box widths; manual-sequence analysis filters out widths <= 2 px.

## Videos

The released benchmark contains exactly the 26 evaluated sequence videos. Full-length acquisition recordings are not part of this release. The Zenodo record at **https://doi.org/10.5281/zenodo.25664421** contains the video archive and a snapshot of this repository.

Suggested sequence-video names: `S1.mp4` ... `S13.mp4`, `44.mp4`, `45.mp4`, `46.mp4`, and `a-1.mp4` ... `j-1.mp4`.

## Citation

If you use this dataset, please cite the accompanying ICME 2027 paper and the Zenodo dataset record (DOI: 10.5281/zenodo.25664421).

## License

- Code: MIT (`LICENSE`)
- Dataset annotations and released sequence videos: CC BY 4.0 (`LICENSE-DATA.md`)
- Third-party datasets used during development are not included and keep their own licenses.

## Version

v1.0.0 — initial release aligned with the ICME 2027 paper.
