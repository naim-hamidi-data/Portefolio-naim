# Identifying wine cultivars from laboratory measurements

Can a wine’s chemical profile distinguish three grape cultivars grown in the same region of Italy? This project compares three classifiers and examines when their predictions could warrant a second look at a batch record.

[Interactive portfolio](https://naim-hamidi-data.github.io/Portefolio-naim/#wine-classification) · [Executed notebook](wine_classification.ipynb) · [Python script](wine_classification.py) · [Data and attribution](data/README.md)

## Result on held-out wines

The selected model correctly identified **44 of 45 wines (97.78%)**. It identified 15 of 15 wines from cultivar 1, 17 of 18 from cultivar 2 and 12 of 12 from cultivar 3.

![Confusion matrix for the final test. One wine from cultivar 2 was assigned to cultivar 3.](figures/confusion.png)

**What happened to the remaining wine?** The model compares the 13 measurements of a wine with those of five nearby training wines. For row 118, the five closest neighbours belonged to cultivars 3, 3, 2, 2 and 3, in that order. The two nearest neighbours both favoured cultivar 3, and nearer wines had more weight in the vote. The actual cultivar was 2.

## From 178 samples to one model

- Checked missing values, duplicates and class proportions. Compared chemical profiles with histograms, correlations and box plots.
- Separated the cultivar label from the 13 input measurements. Reserved 45 wines for testing with a stratified split and used the remaining 133 for model selection.
- Tuned each classifier with GridSearchCV using the same five stratified folds. The KNN pipeline estimated scaling parameters within each training fold.
- Evaluated the selected model on the held-out wines and examined errors by cultivar. The final sections of the notebook explore feature importance and class weighting without changing the model choice.

| Classifier | Mean validation accuracy | Standard deviation across folds |
| --- | ---: | ---: |
| K-nearest neighbours (KNN) | 99.26% | 1.48 pp |
| Random forest | 98.52% | 2.96 pp |
| Decision tree | 93.25% | 4.91 pp |

The gap between the top two models was just 0.74 percentage points. The ranking may change on another split.

**Why scaling mattered.** Proline ranged from 278 to 1,680, while hue ranged from 0.48 to 1.71. Large numerical ranges can dominate a distance calculation. Standardisation raised mean KNN accuracy from 72.25% to 99.26%. Both runs used the same validation folds and the settings selected for the scaled model (k = 5, distance-weighted voting and Manhattan distance).

## A potential use at a winery

A mismatch between the predicted and declared cultivars could prompt a check of batch records and a repeat laboratory analysis. The model cannot establish mislabelling, authenticate an origin or grade wine quality. The samples come from one region and cover three cultivars. Independent lots and additional vintages would be needed to evaluate this workflow before use in a winery.

## Prompt engineering

[Explore five prompting practices in the portfolio](https://naim-hamidi-data.github.io/Portefolio-naim/#prompt-engineering)

Generative AI helped adapt the Python analysis and refine the explanations. The classifiers use measured chemical profiles for prediction. The examples below paraphrase the prompts and pair each one with a check in the notebook.

| Practice | Example instruction | Check |
| --- | --- | --- |
| Define the goal | Adapt the bean classification notebook to predict wine cultivars. Compare three classifiers for an agronomy audience. | The comparison table uses the same metric for all three models. |
| Describe the data | Separate the first column, cultivar, from the 13 laboratory measurements. | Inspect the feature columns to rule out giving the model its target. |
| Specify constraints | Reserve a quarter of the wines and reuse the same five folds for all searches. | The split contains 133 training wines and 45 held-out wines. |
| Refine the chart | Preserve the 12 intervals and their heights. Stack the counts by cultivar. | Recompute all 12 totals independently. The second bin still contains 32 wines, split into 25 and 7. |
| Check the interpretation | Separate the observation, its explanation and the conclusion. | A perfect score on cultivar 3 represents just 12 wines. One error would change recall by 8.33 points. |

![The same 12 proline intervals before and after splitting each bar by cultivar.](figures/proline.png)

## Reproduce the analysis

From this directory, in a Python 3.12 virtual environment, run

```bash
python -m pip install -r requirements.txt
python wine_classification.py
```

To explore the notebook, install JupyterLab in that environment and open the notebook from this directory.

```bash
python -m pip install jupyterlab
python -m jupyterlab wine_classification.ipynb
```

The Python script contains the same analysis in cells that can also be run in Spyder. Both entry points use seed 42 and regenerate the two figures above. The dataset is available offline with scikit-learn.
