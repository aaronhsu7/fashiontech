# Adult mannequin controls

The installed native model exposes six active phenotype controls and 254 local changes in the selected preset. The viewer exposes only the three local changes below. All other local offsets are zero. Every control is dimensionless. Viewer step is 0.01. Invalid keys, nonfinite values and out-of-range requests fail before model evaluation.

| Viewer control | Anny key | Allowed here | Baseline | Interpretation |
|---|---|---:|---:|---|
| Stature | height | 0–1 | 0.50 | Relative height with changes to other dimensions |
| Body fullness | weight | 0–1 | 0.50 | Artist-defined mass distribution, no kilogram calibration |
| Muscularity | muscle | 0–1 | 0.50 | Relative muscular appearance |
| Proportions | proportions | 0–1 | 0.50 | Blend between authored proportion targets |
| Morphology blend | gender | 0–1 | 0.50 | Model's male to female shape anchors, no inference of personal identity |
| Adult age blend | age | 0.67–1 | 0.75 | Young to older anchor interval, no calendar age mapping |
| Shoulder spacing | measure-shoulder-dist-incr | −1–1 | 0 | Local shoulder distance offset |
| Upper arm length | measure-upperarm-length-incr | −1–1 | 0 | Local length offset |
| Upper arm fullness | measure-upperarm-circ-incr | −1–1 | 0 | Local circumference offset |

The upstream [phenotype implementation](https://github.com/naver/anny/blob/main/src/anny/models/phenotype.py) spaces five [age anchors](https://github.com/naver/anny/blob/main/src/anny/models/model_data.py) from −1/3 through 1. The young anchor is at 2/3. Starting at 0.67 avoids interpolation with the child anchor. These are artistic categories with no verified age equivalence. Anny's broader [shape documentation](https://naver.github.io/anny/build/shape_parameterization.html) includes additional phenotypes. The installed default profile keeps those inactive values at 0.5 internally, with equal normalized ancestry weights. No demographic attributes are inferred.

The local labels describe the intended deformation. They neither locate a tape path nor prescribe a change in cm. Extreme settings can produce implausible bodies even within the supported numeric range. The automated tests exercise individual endpoints, not every combined setting. The three independent section sliders use 1–99% of measured height in one percentage point steps. They change observations only.
