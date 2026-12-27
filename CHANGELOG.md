# Release history

## 1.1.0

- Separate MP4 frames, annotation rows, verified rows and analysis samples. Correct the original mixed count of 7,155 and the S3 verification count.
- Restore the unsmoothed recorded tracks, preserve the earlier smoothed series as extras, and include full-precision controls with source widths.
- Separate the withdrawn S3 endpoint from current tracks. Supply both the original replication and a sensitivity run excluding that endpoint.
- Include 14 sets of annotation-centred detections, gate and window indices, a common-target check, evaluation code, fold scores and per-seed noise results.
- Remove machine-local paths from release manifests and record the different lateral scale conventions.
- Retain all 26 video files unchanged.

## 1.0.0

[Original archive](https://doi.org/10.5281/zenodo.25664421). Its tracks directory contained smoothed trajectories. Use the current protocol to replicate the paper.
