# Wine data

**Source**  
Aeberhard, S. & Forina, M. (1992). [Wine](https://archive.ics.uci.edu/dataset/109/wine) [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5PC7J](https://doi.org/10.24432/C5PC7J). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The analysis uses 178 wines from three grape cultivars grown in the same Italian region. The labels identify cultivar groups. They convey no ranking or named variety.

| Cultivar code | Wines | Training | Test |
| --- | ---: | ---: | ---: |
| 1 | 59 | 44 | 15 |
| 2 | 71 | 53 | 18 |
| 3 | 48 | 36 | 12 |
| **Total** | **178** | **133** | **45** |

## Input measurements

Alcohol, malic acid, ash, alcalinity of ash, magnesium, total phenols, flavonoids, nonflavonoid phenols, proanthocyanins, colour intensity, hue, OD280/OD315 of diluted wines and proline. The 13 numeric columns are kept in UCI order. The cultivar code is excluded from the input features.

## Loading the data

Both entry points default to the [copy bundled with scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html). Its target codes 0, 1 and 2 are shifted to the original UCI codes 1, 2 and 3. For the original distribution, extract the unmodified, headerless file `wine.data` into this directory. The script and notebook then read that file with pandas. Run them from the parent directory.

The portfolio histogram uses 12 equal-width proline intervals over the full sample, with the same edges for all three cultivars. Only the illustrative charts use these bins. The KNN model uses all 13 standardised measurements.
