# Identifying Fruit from Measurements

A supervised machine learning project by Abdelnaïm Hamidi. I developed and compared models that identify apples, mandarins, oranges and lemons from their mass, width, height and colour score.

## What I did

1. I explored measurements from 59 fruits. I excluded the fruit code and variety from the model inputs because they could reveal the answer.
2. I compared six classifiers on the same stratified splits. I used 47 fruits for training and cross-validation and held out 12 for the final test.
3. I tuned a decision tree and tested two ways of adding 10,000 simulated observations to training. The first generated each measurement independently and used a support vector machine (SVM) to assign labels. The second generated the measurements together for each fruit type to better preserve the relationships between them.
4. I compared accuracy, macro F1 and the mistakes each model made across the four classes. The validation and test sets contained only real fruits.

## Results

K-nearest neighbours (KNN) achieved a mean cross-validation accuracy of 85.4%, with scores varying across splits. KNN and SVM correctly identified all 12 fruits in the test set. That set contained only one mandarin, and one error would have reduced accuracy by 8.3 percentage points.

Simulating measurements jointly by fruit type better preserved the relationship between mass and width. The decision trees with unrestricted depth still classified 11 of the 12 test fruits correctly under all three training strategies. This was an exploratory comparison and would need to be checked on new batches.

## Potential business applications

- **Sorting at a packing facility.** Scales and optical sensors could supply measurements to a model tested on representative batches, helping sort produce by type or size grade.
- **Quality checks on incoming produce.** A model trained on measurements and the company's quality criteria could flag items for manual inspection.
- **Routing produce by intended use.** With examples labelled according to product specifications, the same approach could help separate fruit for fresh sale from fruit suitable for processing.

The model choice depends on the cost of errors and how easily staff can explain its decisions. Before a production trial, I would check performance on new batches and see how it changes with different sensors or fruit varieties.

## Data source

The original measurements are documented by [Iain Murray, University of Edinburgh](https://homepages.inf.ed.ac.uk/imurray2/teaching/oranges_and_lemons/). This project uses the 59 rows in [`fruit_data_with_colors.txt`, as published by Susan Li](https://github.com/susanli2016/Machine-Learning-with-Python/blob/d1331bbbb005d5e216be556535f412bb5e4520d2/fruit_data_with_colors.txt). The data are embedded in the notebook and script so both can run offline after the dependencies are installed.

## Run the analysis

The [Jupyter notebook](fruit_classification.ipynb) includes the plots and interpretation. The [Python script](fruit_classification.py) runs the same analysis and can also be opened in Spyder. The code comments are in Spanish.

```bash
python -m pip install numpy pandas scikit-learn matplotlib seaborn notebook
python -m notebook fruit_classification.ipynb
```

Run the notebook cells in order. To run the script from this directory, use `python fruit_classification.py`.
