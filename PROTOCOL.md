# Evaluation protocol

## Reading the files

All CSV files are UTF-8. Indices start at zero. For on-video windows, `start`, `last` and `target` are inclusive frame IDs. A 36-sample input ends at start + 35 and predicts start + 95, a 60-frame lead. The nominal time base is 60 Hz. The two resampled controls use evaluation indices. See [control mappings](controls/README.md).

- `annotations/detector/` contains detector-initialized annotations for S1–S10. Columns x1, y1, x2, y2 are box corners in pixels. The export contains 2,103 rows, of which 2,102 carry verified=1. Verification can include a no-target row. These sparse annotations and the 2,381 recorded-track widths are different quantities.
- `annotations/manual/` contains the 13 other sequences with the same corner convention. Use verified=1 and x2 − x1 > 2 px. Never join across gaps in frame IDs.
- `tracks/` contains unsmoothed track exports (frame, cx, cy, w, h) for S1–S10. Some track values are interpolated or unverified. They are not all independently annotated. `extras/smoothed/` preserves the earlier smoothed files for comparison only.
- `detections/` stores annotation-centred re-detections for all 13 manual sequences plus S2. Columns x, y are the detected top-left corner, w and h are dimensions in pixels, conf is confidence, w_manual is the annotated width, ratio is w / w_manual, and ok is the archived validity flag. Missing detections have empty fields. Use the stored flag because displayed measurements are rounded. The archived detector used 960 px crops with the manual centre and a width ratio gate (0.5 to 2). This conditional experiment does not measure autonomous detection recall.

## Leave-one-sequence-out evaluation

Hold out S1 through S13 one sequence at a time. Fit only on the other twelve sequences. Each example uses its last input width to normalize all 36 observations and the targets at horizons 12, 30 and 60. The historic experiment used a continuous S3 track through frame 144. Subsequent review withdrew verification of its final 45.6 px box. We separate that point in `extras/S3_archived_endpoint.csv`, explicitly flagged as unverified. Paper replication appends it to the 144 current widths. The alternative run omits it and retrains all folds. The number of LOO width samples then drops from 3,130 to 3,129. Median errors for constant, reciprocal and MLP change from 30.5%, 14.6%, 14.4% to 30.5%, 14.6%, 14.1%. Changes to training example counts also affect the random training stream. See `results/loo_without_s3_endpoint.csv`.

For the reciprocal model, regress 1/w on frame offset 0 through 35 and evaluate the fit at 95. Use the last width if the extrapolated reciprocal is nonpositive in the LOO experiment. Hold the last width when the absolute relative change is below 8%. Otherwise use the reciprocal fit if R² ≥ 0.9 and the MLP if it is lower. Gate2 uses the MLP whenever the change threshold is met. The main metric is median absolute relative width error per fold followed by a median across folds. Stored model errors are percentages.

## Conditional detector comparison and S2 example

Retain runs with the archived ok flag on every frame. Each length-L run contributes max(0,L−95) overlapping windows. Seven of the thirteen manual sequences qualify. Window IDs and measurements are in `splits/paired_windows.csv`. There are no qualifying windows in 45, 46, a-1, e-1, i-1 or j-1. Use inverse-width extrapolation separately for the two sources. Each prediction is compared to its own source at the future frame. This measures consistency within each source. A separate common-target check uses the manual future width for both. Median errors on that check are 9.8% and 3.6%.

The equivalent pixel residual is (1/w − fitted reciprocal) × w². Relative noise is 100 times its population standard deviation divided by mean width in the input window. Median noise is 2.74% for detector boxes and 1.52% for manual boxes. Median R² values are 0.62 and 0.84.

S2 illustrates predictor selection on annotation-centred crops, independently of the S2 LOO track. All 85 windows have valid inputs. Eight lack a valid detector target and are counted only for gate decisions. The 85 choices comprise 4 constant, 10 reciprocal and 71 MLP windows. The example starts at frame 56 and ends at 91. Its 24.9% change and R² of 0.919 select reciprocal extrapolation. Frame 151 has a manual width of 175.2 px. The predicted width is 191.2 px.

## Distance and spatial estimates

Range estimates use Z = 1315 / w in metres. The scale product is calibrated directly. Width definitions, viewing angle and stabilization can change the effective scale. The distance-bin experiment retains continuous input-to-target runs with a positive extrapolated reciprocal. Bin membership uses the last input width. Bins include the lower edge and exclude the upper edge. The cumulative distribution pools all valid windows, including those outside plotted bins. In `manual_windows.csv` the errors are fractions. Other result tables use percentages unless units are given. The published plot interpolates rounded bin centres and errors (30.9 m at 10%). Full-precision interpolation gives 30.994 m.

The spatial estimates in the text use the nominal guarded span (0.28 m) for lateral motion and the median of the per-clip MLP width-error percentages multiplied by each clip's median estimated range for the radial component. These are approximations. Their rounded components are combined in quadrature. The separate speed experiment uses the original 0.19 m body-width convention for lateral displacement. Absolute lateral values from the two conventions are not directly comparable. The speed test uses S5–S8, a centred seven-sample median filter, and strides 1, 2 and 3. Its historical grid begins at frame zero and holds the first value before the first available observation in S6. Speed labels are simulated. This offline experiment is not a latency measurement.
