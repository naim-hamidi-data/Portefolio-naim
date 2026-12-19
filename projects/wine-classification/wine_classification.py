# %% [markdown]
# # Identifying wine cultivars from laboratory measurements
#
# **Question.** Can a chemical profile distinguish three grape cultivars grown in the same Italian region?
# Each row represents one wine. The labels 1, 2 and 3 identify cultivars, with no ranking of quality.
# The workflow compares three classifiers, checks the effect of scaling and investigates the one
# wrong prediction on the held-out wines.
#
# [UCI Wine dataset](https://archive.ics.uci.edu/dataset/109/wine) ·
# [Data notes](data/README.md) · [Portfolio](https://naim-hamidi-data.github.io/Portefolio-naim/#wine-classification)
#
# ## 1. Load and check the data
# Run from the project directory. The script can use the original UCI file or the copy bundled
# with scikit-learn. The last feature is proline. The cultivar column must stay out of the inputs.

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             classification_report, confusion_matrix, recall_score)
from sklearn.model_selection import (GridSearchCV, StratifiedKFold,
                                     cross_val_score, train_test_split)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

SEED = 42
COLORS = ["#79264b", "#147a77", "#c38122"]
sns.set_theme(style="whitegrid", palette=COLORS, font_scale=0.93)
OUTPUT = Path("figures")
OUTPUT.mkdir(exist_ok=True)


def show_plot(figure, filename=None):
    """Keep the two README figures available even when run without a display."""
    if filename:
        figure.savefig(OUTPUT / filename, dpi=145, bbox_inches="tight")
    plt.show()
    plt.close(figure)


# %%
features = [
    "Alcohol", "Malic acid", "Ash", "Alcalinity of ash", "Magnesium",
    "Total phenols", "Flavonoids", "Nonflavonoid phenols", "Proanthocyanins",
    "Colour intensity", "Hue", "OD280/OD315", "Proline",
]
raw = Path("data/wine.data")
if raw.exists():
    df = pd.read_csv(raw, header=None, names=["Cultivar"] + features)
else:
    wine = load_wine()
    df = pd.DataFrame(wine.data, columns=features)
    df.insert(0, "Cultivar", wine.target + 1)  # Restore the original UCI labels.

X = df.drop(columns="Cultivar")
y = df["Cultivar"]
print("Shape:", df.shape, "Missing values:", df.isna().sum().sum(),
      "Duplicates:", df.duplicated().sum())
print(X.describe().T.round(2).to_string())

# %% [markdown]
# ## 2. Explore the chemical profiles
# All 178 rows have complete measurements. Keeping the original row order makes it possible
# to investigate a prediction by its zero-based row index later.

# %%
counts = y.value_counts().sort_index()
fig, ax = plt.subplots(figsize=(6, 2.8), layout="constrained")
bars = ax.bar(counts.index, counts, color=COLORS, width=0.6)
ax.bar_label(bars)
ax.set(xticks=counts.index, ylim=(0, 82), xlabel="Cultivar", ylabel="Wines")
ax.grid(False, axis="x")
show_plot(fig)

# %% [markdown]
# The largest class accounts for 71 of the 178 wines. Always predicting that class
# would be correct about 40% of the time and miss both other cultivars.
#
# ### Which measurements separate the cultivars?
# Each histogram uses 12 equal-width intervals shared by the three cultivars.
# Stacking individual counts preserves the total height of every bar.

# %%
labels = [f"Cultivar {k} (n = {n})" for k, n in counts.items()]
fig, axes = plt.subplots(4, 4, figsize=(13, 9), layout="constrained")
for ax, name in zip(axes.flat, features):
    groups = [X.loc[y == k, name] for k in counts.index]
    ax.hist(groups, bins=12, stacked=True, color=COLORS, label=labels,
            edgecolor="white", linewidth=0.5)
    ax.set_title(name, fontsize=11)
    ax.grid(False, axis="x")
    ax.tick_params(labelsize=9)
for ax in axes.flat[len(features):]:
    ax.set_visible(False)
fig.supylabel("Wines")
fig.legend(*axes.flat[0].get_legend_handles_labels(), loc="lower center",
           bbox_to_anchor=(0.63, 0.075), ncol=3, frameon=False)
show_plot(fig)

# %% [markdown]
# ### Check the change to the proline histogram
# Count each cultivar independently using the original bin edges. An assertion checks
# the total in **every** interval. This is the before/after example in the portfolio.

# %%
totals, edges = np.histogram(X["Proline"], bins=12)
parts = np.stack([np.histogram(X.loc[y == k, "Proline"], bins=edges)[0]
                  for k in counts.index])
np.testing.assert_array_equal(parts.sum(axis=0), totals)
print("Second bin by cultivar:", parts[:, 1], "Total:", totals[1])
fig, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 3.6), layout="constrained")
widths = np.diff(edges) * 0.94
axes[0].bar(edges[:-1], totals, width=widths, align="edge", color="#647e6e")
base = np.zeros_like(totals)
for values, label, colour in zip(parts, labels, COLORS):
    axes[1].bar(edges[:-1], values, width=widths, bottom=base,
                align="edge", color=colour, label=label)
    base += values
for ax, title in zip(axes, ["All wines", "The same wines by cultivar"]):
    ax.set(title=title, xlabel="Proline", ylim=(0, 37))
    ax.grid(False, axis="x")
    ax.text(edges[1] + widths[1] / 2, totals[1] + 0.7, str(totals[1]), ha="center")
axes[0].set_ylabel("Wines")
axes[1].legend(frameon=True, facecolor="white", edgecolor="none", framealpha=1,
               loc="upper right", fontsize=8)
show_plot(fig, "proline.png")

# %% [markdown]
# The second interval contains 25 wines from cultivar 2 and seven from cultivar 3.
# Proline alone cannot distinguish the two groups in that interval.
#
# ### Correlations and within-cultivar differences
# Correlations are calculated only for measured quantities. The numeric cultivar
# codes have no continuous meaning.

# %%
fig, ax = plt.subplots(figsize=(10.5, 8), layout="constrained")
sns.heatmap(X.corr(), cmap="RdBu_r", center=0, vmin=-1, vmax=1, annot=True,
            fmt=".2f", annot_kws={"size": 8}, ax=ax)
ax.set_title("Pearson correlations between wine measurements")
show_plot(fig)

# %%
focus = ["Alcohol", "Proline", "Flavonoids", "Colour intensity"]
print(df.groupby("Cultivar")[focus].median().round(3).to_string())
fig, axes = plt.subplots(2, 2, figsize=(9, 6), layout="constrained")
for ax, name in zip(axes.flat, focus):
    sns.boxplot(data=df, x="Cultivar", y=name, hue="Cultivar", palette=COLORS,
                dodge=False, legend=False, ax=ax)
show_plot(fig)

# %% [markdown]
# Total phenols and flavonoids are strongly correlated (r ≈ 0.86).
# Cultivar 1 has a high median proline value. Cultivar 3 combines high colour
# intensity with low flavonoid content. All 13 features are kept for the comparison.
#
# ## 3. Split the data before fitting or tuning models
# Stratification preserves the approximate cultivar proportions. All three searches use
# identical folds on the training set. Scaling parameters are fitted inside each fold.

# %%
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=SEED
)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
print(pd.DataFrame({"Training": y_train.value_counts(),
                    "Test": y_test.value_counts()}).sort_index())
print("Training:", len(y_train), "Held out:", len(y_test))

# %% [markdown]
# ## 4. Tune and compare three classifiers
# The selection criterion is the highest mean accuracy across the five folds.
# A decision tree uses thresholds. K-nearest neighbours (KNN) compares distances.
# A random forest combines multiple trees.

# %%
def tune(estimator, parameters):
    """Fit the candidate settings using only the training wines."""
    search = GridSearchCV(estimator, parameters, cv=cv, scoring="accuracy")
    search.fit(X_train, y_train)
    print(f"{search.best_score_:.2%}", search.best_params_)
    return search


tree = tune(DecisionTreeClassifier(random_state=SEED), {
    "criterion": ["gini", "entropy"], "max_depth": [None, 5, 10, 15, 20],
    "min_samples_split": [2, 5, 10], "min_samples_leaf": [1, 2, 4],
})

# %%
knn = tune(Pipeline([("scale", StandardScaler()), ("knn", KNeighborsClassifier())]), {
    "knn__n_neighbors": [3, 5, 7, 9, 11, 15],
    "knn__weights": ["uniform", "distance"],
    "knn__p": [1, 2],  # 1 = Manhattan distance, 2 = Euclidean distance
})
# Remove scaling while keeping the selected KNN settings and the same folds.
unscaled = cross_val_score(knn.best_estimator_.named_steps["knn"],
                           X_train, y_train, cv=cv, scoring="accuracy").mean()
print(f"Unscaled: {unscaled:.2%}. Scaled: {knn.best_score_:.2%}.")
print(f"Difference: {100 * (knn.best_score_ - unscaled):.2f} percentage points.")

# %% [markdown]
# Proline ranges from 278 to 1,680, whereas hue ranges from 0.48 to 1.71.
# Raw distances can therefore give proline much more weight. At the selected settings,
# standardisation raises mean validation accuracy by 27.01 percentage points.
# The unscaled model was not tuned separately.

# %%
forest = tune(RandomForestClassifier(random_state=SEED), {
    "n_estimators": [100, 200], "max_depth": [None, 10, 20],
    "min_samples_split": [2, 5], "min_samples_leaf": [1, 2],
    "max_features": ["sqrt", 0.8],
})

# %%
searches = {"Decision tree": tree, "KNN": knn, "Random forest": forest}
scores = pd.DataFrame({
    "Mean accuracy": [s.best_score_ for s in searches.values()],
    "Fold SD": [s.cv_results_["std_test_score"][s.best_index_] for s in searches.values()],
}, index=searches.keys()).sort_values("Mean accuracy", ascending=False)
choice = scores.index[0]
model = searches[choice].best_estimator_
print(scores.round(4))
print("Selected model:", choice)
fig, ax = plt.subplots(figsize=(8, 2.8), layout="constrained")
bars = ax.barh(scores.index, scores["Mean accuracy"] * 100, color=COLORS)
ax.set(xlim=(0, 112), xticks=range(0, 101, 20), xlabel="Mean validation accuracy (%)")
ax.invert_yaxis()
ax.bar_label(bars, fmt="%.2f%%", padding=4)
ax.grid(False, axis="y")
show_plot(fig)

# %% [markdown]
# KNN leads the random forest by 0.74 percentage points. The difference is small
# compared with the fold-to-fold variation. The validation scores were used for
# selection, so performance on the reserved wines is reported separately.
#
# ## 5. Evaluate the selected model on the 45 held-out wines

# %%
predicted = model.predict(X_test)
print("Correct:", (predicted == y_test).sum(), "of", len(y_test))
print(classification_report(y_test, predicted, digits=3))
mistakes = pd.DataFrame({"Actual": y_test, "Predicted": predicted})
print(mistakes.loc[predicted != y_test])
matrix = confusion_matrix(y_test, predicted)
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained")
for ax, norm, fmt, title in zip(axes, [None, "true"], ["d", ".1%"],
                                ["Wine counts", "Share within each actual cultivar"]):
    ConfusionMatrixDisplay.from_predictions(
        y_test, predicted, normalize=norm, values_format=fmt, ax=ax,
        cmap="BuGn", colorbar=False
    )
    ax.set(title=title, xlabel="Predicted cultivar", ylabel="Actual cultivar")
    ax.grid(False)
show_plot(fig, "confusion.png")

# %% [markdown]
# The correct counts were 15/15, 17/18 and 12/12. One wine from cultivar 2
# was assigned to cultivar 3. This gives a recall of 17/18 for cultivar 2 and
# a precision of 12/13 for cultivar 3.
#
# ### Why did the model misclassify one wine?
# Inspect the closest training examples in the same scaled space used for prediction.
# Distances use all 13 measurements, even though only four are printed for readability.

# %%
errors = X_test.loc[predicted != y_test]
if choice == "KNN" and not errors.empty:
    sample = errors.iloc[[0]]
    scaled = model.named_steps["scale"].transform(sample)
    distances, positions = model.named_steps["knn"].kneighbors(scaled)
    neighbours = pd.DataFrame({"Cultivar": y_train.iloc[positions[0]],
                               "Distance": distances[0].round(2)})
    print("Misclassified wine, row", sample.index[0])
    print(sample[focus].T)
    print(neighbours)

# %% [markdown]
# The two nearest wines to row 118 are both from cultivar 3. Three of the five
# neighbours support that prediction, with closer neighbours receiving more weight.
#
# ## 6. Explore feature importance and class balance
# The following checks are descriptive. They do not change the selected model.
# Forest impurity importance and the accuracy loss from permuting a KNN feature
# have different units and should be read separately.

# %%
importance = pd.Series(forest.best_estimator_.feature_importances_, index=features)
print("Forest impurity importance")
print(importance.nlargest(5))
perm = permutation_importance(model, X_test, y_test, n_repeats=30, random_state=SEED)
print("Mean drop in test accuracy after permutation, in percentage points")
print(pd.Series(100 * perm.importances_mean, index=features).nlargest(5).round(2))

# %% [markdown]
# Colour intensity and flavonoids top the forest ranking. For KNN, shuffling
# proline or alcohol reduces accuracy by about 5.9 and 5.7 points respectively.
# Correlated measurements can carry overlapping information.
#
# ### A separate check on the decision tree
# Keep the selected tree settings and change only class weights. This reuses the
# test wines, so it is an exploratory check that would need a new test set for confirmation.

# %%
for weight in [None, "balanced"]:
    candidate = DecisionTreeClassifier(**tree.best_params_, class_weight=weight,
                                       random_state=SEED)
    candidate.fit(X_train, y_train)
    guess = candidate.predict(X_test)
    print("Weights:", weight, "Accuracy:", f"{accuracy_score(y_test, guess):.2%}",
          "Recall by cultivar:", recall_score(y_test, guess, average=None).round(4))

# %% [markdown]
# With balanced weights, the tree recognises one additional wine from cultivar 3.
# A single wine changes recall in that group by 8.33 percentage points.
#
# ## 7. A potential use at a winery
# The selected KNN identified 44 of 45 held-out wines correctly. If a predicted
# cultivar differed from the declared one, staff could check batch records and
# repeat the laboratory analysis. A prediction alone cannot establish mislabelling.
# All samples came from one region. Trials on independent batches and other vintages
# would be needed before relying on such a check in a winery.
