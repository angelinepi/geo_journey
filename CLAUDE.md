# CLAUDE.md — Plugin QGIS GeoJourney

## Règles de travail (pour Claude)

- **Tenir ce fichier à jour** : à la fin de chaque session (ou après chaque étape importante), mettre à jour les sections « Fait » et « À faire » ci-dessous. L'utilisatrice travaille sur plusieurs ordinateurs : ce fichier est la seule mémoire partagée entre les machines.
- Dater les mises à jour (format AAAA-MM-JJ).
- Git : commits au fil de l'eau, mais **`git push` seulement en fin de session** (le proposer à ce moment-là).
- Répondre en français, guider pas à pas, toujours donner le chemin exact dans l'interface (menu → onglet → section → champ).
- L'utilisatrice est à l'aise en Python et SIG, débutante en plugins QGIS / Qt.

## À rappeler à l'utilisatrice en début de prochaine session

- **(noté le 2026-11-26) Vérifier le connecteur Notion** (`/mcp` → « claude.ai Notion »), lire la page Notion de référence, puis y ajouter :
  - la **méthode de création** de ce plugin, retrouvée dans l'historique Git : 1) chaîne de traitement dans le modeleur graphique ; 2) squelette généré par l'extension **Plugin Builder 3** (*Extensions → Plugin Builder → Plugin Builder 3*, 15/08, commit `5b2c5a7`) ; 3) copie du `.model3` dans `model/` ; 4) chargement direct du modèle avec `QgsProcessingModelAlgorithm().fromFile()` (pas d'export Python du modèle) ; 5) interface et `processing.run`.
  - les fichiers générés par Plugin Builder et leur utilité : `Makefile` et `pb_tool.cfg` (déploiement / zip, doublons, à mettre à jour le jour du partage, garder un seul outil, plutôt pb_tool), `pylintrc` (réglages de Pylint, facultatif et ancien ; non versionné depuis le 2026-11-30), `test/`, `i18n/`, `help/`, `scripts/` (exemples types).

## Le projet

Plugin QGIS qui génère des routes à partir de points (CSV d'un voyage) et produit une carte de voyage.
Principe : une fenêtre Qt (`geo_journey_dialog_base.ui`) récupère le fichier et les champs, puis `run()` lance le modèle `model/geo_journey.model3` via `processing.run`.

Fichiers clés :
- [geo_journey.py](geo_journey.py) — classe du plugin, `run()`, `load_model()`, chemins des styles
- [geo_journey_dialog.py](geo_journey_dialog.py) — lecture du fichier (CSV → `delimitedtext`, sinon `ogr`), remplissage des combos de champs, SRC proposé
- [geo_journey_dialog_base.ui](geo_journey_dialog_base.ui) — interface (Qt Designer) : `inputmQgsFileWidget`, `stepmFieldComboBox`, `movementmFieldComboBox`, `crsmQgsProjectionSelectionWidget`
- [crs_utils.py](crs_utils.py) — `suggest_crs()` : SRC de la couche > EPSG:4326 si x/y ressemblent à des degrés > SRC du projet > EPSG:4326
- [model/geo_journey.model3](model/geo_journey.model3) — modèle Processing. Paramètres : `journey_csv_file`, `ordered_field_name_of_a_journey`, `booleen_field_name_for_movement`, `label_field`, `input_crs` (SRC des colonnes x/y, défaut EPSG:4326), `routes_qml_style_file`, `stops_qml_style_file` ; sorties : `routes`, `stops` (toujours en EPSG:2154). Les noms de colonnes `x`/`y` sont figés dans le modèle.
- [test/](test/) — tests : `test_crs_utils.py`, `test_model.py` (intégration du modèle avec `data_1.csv`), `test_model_steps.py` (numérotation des étapes, sans fichier de données), `test_dialog_fields.py` (fenêtre, avec des CSV temporaires), `qgis_setup.py` (démarrage de QGIS)
- [styles/](styles/) — `arrows_routes_model_geojourney.qml`, `label_yellow_stops_model_geojourney.qml`, `label_blue_stops_model_geojourney.qml`
- [donnees_tests/data_1.csv](donnees_tests/data_1.csv) — données de test

Branche de travail : `feature/modeleur` (→ `develop` → `main`).

Document d'apprentissage (fonctionnement des plugins, leçons des bugs, check-list) :
- **Version de référence : Notion** → https://app.notion.com/p/angeline-pinilo/Comprendre-les-plugins-QGIS-en-Python-exemple-avec-GeoJourney-424e7f2892d580b2a79cf601d9311f58 (connecteur Notion de claude.ai). Le mettre à jour quand on apprend quelque chose de nouveau (nouveau bug, nouvelle notion).

## Environnement (à refaire sur chaque nouvelle machine)

1. QGIS 3.44 : *Préférences → Options… → Système → Environnement* : cocher « Utiliser des variables personnalisées », ajouter `QGIS_PLUGINPATH` = dossier **parent** du dépôt (ex. `D:\REPO`). Redémarrer QGIS.
2. Activer le plugin : *Extensions → Installer/Gérer les extensions → Installées* → cocher « Geo Journey ».
3. Installer **Plugin Reloader** (même menu, onglet « Toutes »).
4. MCP QGIS (optionnel, pour que Claude pilote QGIS) : extension `nkarasiak/qgis-mcp`, déclarée dans `~/.claude.json` (`mcpServers.qgis`, lancée avec `uvx`). Dans QGIS, démarrer le serveur avec le bouton « Run MCP ».
5. Après création d'un **nouveau fichier .py**, Plugin Reloader peut afficher `No module named ...` → redémarrer QGIS une fois.
6. Si Git refuse le dépôt (« dubious ownership ») : `git config --global --add safe.directory D:/REPO/geo_journey`.

## Lancer les tests

Depuis le dossier **parent** du plugin (`D:\REPO`), avec le Python de QGIS (PowerShell) :
```
& "C:\Program Files\QGIS 3.44.8\bin\python-qgis-ltr.bat" -m unittest geo_journey.test.test_crs_utils geo_journey.test.test_model geo_journey.test.test_model_steps geo_journey.test.test_dialog_fields -v
```
(35 tests OK au 2026-11-30. Les messages `ERROR 1: sqlite3_get_table...` viennent de l'étape Packaging du modèle, sans conséquence.)
`test_model.py` et `test_data_1_csv` ont besoin de `donnees_tests/data_1.csv`, qui n'est **pas versionné** (choix de l'utilisatrice) : sur une autre machine, copier le fichier ou ces tests échoueront.
Les anciens tests générés par Plugin Builder (`test_geo_journey_dialog.py`, `test_init.py`...) n'ont pas été adaptés.

## Avancement

### Fait (au 2026-11-30)
- Plugin généré avec Plugin Builder, chargé dans QGIS via `QGIS_PLUGINPATH`.
- Interface : choix du fichier et combos des champs « étape » et « mouvement », remplies automatiquement à la sélection du fichier.
- `run()` : chargement du modèle (`QgsProcessingModelAlgorithm.fromFile`), construction des paramètres, `processing.run(model, params)` avec `routes`/`stops` = `'TEMPORARY_OUTPUT'`, puis `print(result)`.
- Chemins des styles corrigés (`arrows_routes…` pour les routes, `label_yellow_stops…` pour les arrêts).
- MCP QGIS configuré et testé : connexion OK (QGIS 3.44.8).
- 2026-11-26 : corrigé l'erreur « Erreur lors de l'exécution de Apply stops style ». Cause : `run()` ne transmettait pas `routes_qml_style_file` et `stops_qml_style_file`, donc le modèle prenait ses valeurs par défaut (`stop_style.qml` / `stops_style.qml`, qui n'existent pas). Ces deux paramètres sont maintenant passés.
- Modèle testé via MCP avec `data_1.csv` : OK. `result['routes']` et `result['stops']` sont directement des objets `QgsVectorLayer` (couches mémoire : 6 routes, 9 arrêts). `label_field` n'est pas encore transmis : la valeur par défaut `etiquette` est utilisée.

- Couches `stops` et `routes` ajoutées au projet (`QgsProject.instance().addMapLayer`) — fait par l'utilisatrice.
- **SRC des coordonnées** : le modèle avait le SRC cible de « Create points layer XY columns » figé en EPSG:2154, donc les degrés étaient lus comme des mètres (points dans l'océan). Ajout du paramètre de modèle `input_crs` branché sur `TARGET_CRS` ; la reprojection en Lambert-93 est faite par « Reproject layer input ». Dans la fenêtre : sélecteur de SRC pré-rempli par `suggest_crs()`, modifiable par l'utilisatrice.
- Modèle : « Apply routes style » prenait la sortie `NON_MATCHING` de la jointure au lieu de `OUTPUT` → corrigé (le style flèches s'applique bien aux routes).
- Fichiers vides `git` et `FETCH_HEAD` supprimés (résidus d'une commande mal tapée) ; `.gitignore` : `__pycache__/`, `.vscode/`.
- Tests unitaires et d'intégration ajoutés (voir « Lancer les tests »).
- Modifications du modèle faites en PyQGIS (`model.toFile`) : QGIS réécrit tout le fichier .model3 (ordre des attributs XML), d'où un gros diff.
- 2026-11-30 : `pylintrc` retiré du suivi Git (`git rm --cached`) et ajouté au `.gitignore`, sans être supprimé du disque. Attention : sur les autres machines, le prochain `git pull` supprimera leur copie locale (en faire une copie avant si besoin). Il reste dans l'historique Git.
- 2026-11-30 (utilisatrice) : `Makefile` et `pb_tool.cfg` retirés du suivi Git, `category=Vector` dans `metadata.txt`, nouvelle icône.
- 2026-11-30 : 6 routes sur 8 segments avec `data_1.csv`, c'est le résultat attendu : les trajets vers Birmingham et Annecy ont `mouvement = 0`.
- 2026-11-30 : commande des tests réparée dans ce fichier (`\b` y était devenu un caractère invisible) ; 22 tests OK.
- 2026-11-30 : **étiquettes numérotant les routes**. Elles existaient dans le style, mais utilisaient `order`, un champ absent des routes ; remplacé par `step` dans `styles/arrows_routes_model_geojourney.qml`. Test ajouté (23 tests OK). Rendu vérifié sur une image générée hors de l'interface QGIS : numéros 1 à 6 visibles.
- 2026-11-30 : **bug des étapes corrigé dans le modeleur par l'utilisatrice** (commit `18c70fe`). La jointure comparait `step` (numéro du segment) à `ordre - 1` : 0 route avec 10, 20, 30…, et routes associées au mauvais point avec un départ à 0 ou une étape manquante. Le bloc « Calculate rank » calcule maintenant `rank` (position du point dans le voyage) avant le filtre, avec `array_find(array_sort(array_agg(...)), ...) + 1` ; « points to path » trie sur `"rank"` et « reorder_1 » utilise `"rank" - 1`. Tests ajoutés dans `test/test_model_steps.py` (31 tests OK) ; ils échouent bien avec l'ancien modèle.
- 2026-11-30 : « Movement » présélectionne `mouvement` si le champ existe (majuscules ignorées), dans `update_fields()`. Tests de la fenêtre dans `test/test_dialog_fields.py` (35 tests OK au total). Pas encore vérifié dans QGIS.
- 2026-11-30 (utilisatrice) : ligne « Category of the plugin… » de `metadata.txt` commentée.

### À faire
(liste revue le 2026-11-30)
1. Tests dans l'interface QGIS : `data_10.csv` (étapes 10, 20, 30…) fonctionne, confirmé par l'utilisatrice le 2026-11-30. Reste à confirmer : `data_1.csv`, position des points sur un fond de carte, nouvelle icône.
2. Étiquettes des routes (facultatif) : ajuster leur position (avec `data_1.csv`, le 3 est sur un croisement et le 4 près d'autres flèches) ; case à cocher pour les afficher ou non.
3. Étapes en double : deux points qui ont la même étape ont le même rang, et les routes peuvent être fausses → afficher un avertissement.
4. Vérifier dans QGIS que « Movement » propose `mouvement` (après Plugin Reloader).
5. Fichier illisible : `run()` vérifie le chemin, mais pas `input_layer` (qui peut être `None`) → afficher un message. Faire de même s'il manque `x` ou `y`, et gérer les CSV à `;` (testé : erreur « X field "x" does not exist »).
6. Champ d'étiquette : ajouter une combo ne suffit pas, car les styles des arrêts utilisent directement `etiquette` et `show_label` → à adapter aussi. Éventuellement, choix du style jaune / bleu.
7. Noms des couches : le modèle renvoie « Joined layer » et « Reprojected » → les renommer. Ce sont des couches temporaires : décider s'il faut proposer de les enregistrer.
8. Éventuellement, rendre les colonnes `x`/`y` paramétrables (combos X / Y).
9. Supprimer les `print` de débogage (`geo_journey.py`, `geo_journey_dialog.py`).
10. Fichiers locaux (`Makefile` et `pb_tool.cfg` : réglé, non suivis et dans le `.gitignore`) : `i18n/en.qm` est vide (0 octet, pas une traduction) → à supprimer. `icon_color.png` : décider s'il faut l'ajouter à Git.
11. Avant de partager : choisir zip manuel ou `pb_tool` (dans ce cas, `extra_dirs: model styles` et `crs_utils.py` dans `python_files`), puis tester le zip sans `QGIS_PLUGINPATH`. Compléter le README, puis fusionner `feature/modeleur` → `develop` → `main`.

### Points de vigilance
- Le SRC d'un CSV est celui de ses coordonnées, pas celui du projet : ne jamais utiliser le SRC du projet par défaut (cas réel : projet en 2154, CSV en degrés).
- La lecture CSV utilise `delimiter=,` : un CSV à `;` ne sera pas lu correctement.
- Modeleur, bloc filtre : garder **Sortie finale** décochée pour `moveTrue`. Sinon, valider le bloc peut ajouter une sortie au modèle, que `run()` ne fournit pas (erreur « Impossible de créer la couche de destination pour output_movetrue »).
- Expressions : `"rank"` donne la valeur du champ. `attribute("rank")` cherche un champ dont le nom est cette valeur → `NULL`, donc pas de tri et aucune erreur. « Valider le modèle » ne détecte pas ce problème : tester avec des lignes mélangées.
- Ne pas remplacer le calcul de `rank` par « Ordonner par expression » avec `attribute(@...)` puis `@row_number` : numéros inversés quand les lignes du CSV étaient inversées.
- PyQGIS : garder le modèle dans une variable quand on lit ses paramètres (`load_model().destinationParameterDefinitions()` faisait planter Python pendant les tests).
