# Reconnaître des fruits à partir de leurs mesures

Un projet de machine learning supervisé par Abdelnaïm Hamidi. L'objectif est de développer et de comparer des modèles capables d'identifier une pomme, une mandarine, une orange ou un citron à partir de sa masse, de sa largeur, de sa hauteur et de son indice de couleur.

## Ce que j'ai fait

1. J'ai exploré les mesures de 59 fruits et écarté le code et la variété de fruit des variables utilisées par le modèle, car ils peuvent révéler la réponse.
2. J'ai comparé six classificateurs sur les mêmes découpages stratifiés. J'ai gardé 12 fruits réels pour le test et utilisé les 47 autres pour l'entraînement et la validation croisée.
3. J'ai réglé un arbre de décision et testé deux façons d'ajouter 10 000 observations simulées à l'entraînement. La première génère les mesures séparément et fait attribuer les classes par un SVM. La seconde génère les mesures ensemble, par type de fruit, pour mieux conserver leurs relations.
4. J'ai comparé les taux de bonnes réponses, le score F1 macro et les confusions entre les quatre classes. Les fruits utilisés pour la validation et le test sont toujours réels.

## Résultats

KNN a obtenu 85,4 % de bonnes réponses en moyenne en validation croisée, avec des résultats qui varient selon le découpage. KNN et SVM ont identifié les 12 fruits du test. Ce test ne contenait qu'une mandarine. Une seule erreur aurait fait baisser le taux de réussite de 8,3 points.

La simulation par classe a mieux reproduit la relation entre la masse et la largeur. Le nombre de bonnes réponses des arbres sans limite de profondeur est resté à 11 sur 12 avec les trois jeux d'entraînement. La comparaison de la simulation est exploratoire et demanderait une confirmation sur de nouveaux lots.

## Applications possibles en entreprise

- **Tri en station de conditionnement.** Une balance et des capteurs optiques peuvent fournir les mesures. Un modèle testé sur des lots représentatifs pourrait aider à orienter les produits par type ou par calibre.
- **Contrôle qualité à la réception.** Une variante du modèle, entraînée sur des mesures et des critères de qualité définis pour l'entreprise, pourrait signaler les produits à vérifier manuellement.
- **Orientation vers différents débouchés.** Avec des exemples annotés selon le cahier des charges, la même démarche pourrait aider à distinguer les fruits destinés à la vente en frais de ceux qui conviennent à la transformation.

Le choix dépend du coût des erreurs et de la capacité à expliquer les décisions. Avant un essai en production, je vérifierais les performances sur de nouveaux lots et le comportement du modèle quand les capteurs ou les variétés changent.

## Source des données

Les mesures d'origine sont documentées par [Iain Murray, University of Edinburgh](https://homepages.inf.ed.ac.uk/imurray2/teaching/oranges_and_lemons/). Le projet reprend les 59 lignes de [`fruit_data_with_colors.txt`, version publiée par Susan Li](https://github.com/susanli2016/Machine-Learning-with-Python/blob/d1331bbbb005d5e216be556535f412bb5e4520d2/fruit_data_with_colors.txt). Le tableau est intégré au notebook et au script pour permettre une exécution hors ligne après l'installation des dépendances.

## Relancer l'analyse

Le [notebook Jupyter](fruit_classification.ipynb) contient les graphiques et les interprétations. Le [script Python](fruit_classification.py) exécute la même analyse et peut s'ouvrir dans Spyder. Les commentaires du code sont en espagnol.

```bash
python -m pip install numpy pandas scikit-learn matplotlib seaborn notebook
python -m notebook fruit_classification.ipynb
```

Dans Jupyter, exécuter les cellules dans l'ordre. Pour lancer le script depuis ce dossier, utiliser `python fruit_classification.py`.
