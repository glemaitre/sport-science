# Notes de science du sport

Des notes pour y revenir. La première série porte sur la physiologie du cyclisme : comment le muscle refait l'ATP, puis la mitochondrie qui fait l'essentiel du travail dès qu'un effort dure plus d'une minute, et enfin comment construire et interpréter une courbe de lactate.

## Physiologie du cyclisme

1. [Comment un cycliste produit l'énergie](cycling-physiology/01-energy-systems.md). Les trois voies qui refont l'ATP, pourquoi elles tournent ensemble, et comment leur part change d'un sprint à une étape.
2. [Dans la mitochondrie](cycling-physiology/02-mitochondria.md). La membrane, le circuit de protons, les deux portes des substrats, et la navette de la créatine qui relie cette machine au premier cours.
3. [Construire et interpréter une courbe de lactate](cycling-physiology/03-lactate-curve.md). Construire une courbe de lactate cycliste à partir de paliers standardisés et de prélèvements sanguins bruts, puis interpréter LT1, LT2, V4, MLSS, CP, VO2max et VLamax sans les traiter comme interchangeables.

Les nouvelles notes vont dans `lectures/`, puis dans la navigation de `mkdocs.yml`. Depuis la racine, `pixi run serve` ouvre le site sur <http://127.0.0.1:8765/sport-science/>, et `pixi run build` écrit les pages dans `site/`. Le sélecteur de langue passe à la version anglaise.
