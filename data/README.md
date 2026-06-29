# Data

This directory contains the simulated magnetic-field measurement data used in the spherical harmonic analysis.

The full dataset is not included in this repository because it is not intended for public distribution.

The analysis code expects the following input file:

* `mapper_df.csv`

The input dataset should contain the following columns:

```text
x, y, z, bx, by, bz
```

where:

* `x`, `y`, `z` are the measurement coordinates (m),
* `bx`, `by`, `bz` are the magnetic-field components (nT).
