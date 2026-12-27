# Controls

The source subdirectory preserves input widths and the original trajectory indices. The top-level files use consecutive sample indices on the 60 Hz evaluation grid. Missing values are linearly interpolated. The archived preprocessing treats the ordered observations as a series and uses evenly spaced sample positions including both endpoints.

- S11 reverses the 180-row trajectory and resamples 30 Hz to 60 Hz (360 values).
- S12 resamples 115 ordered measurements to 230 values. The source frame IDs have gaps. The historical interpolation uses the observation order.
- S13 is a synthetic constant-velocity control with 159 measured widths. It is not an independently recorded flight.

Control sample indices are distinct from the MP4 frame IDs.
