# CLAUDE.md — Plugin QGIS GeoJourney

## Règles de travail (pour Claude)

- **Tenir ce fichier à jour** : à la fin de chaque session (ou après chaque étape importante), mettre à jour les sections « Fait » et « À faire » ci-dessous. L'utilisatrice travaille sur plusieurs ordinateurs : ce fichier est la seule mémoire partagée entre les machines.
- Dater les mises à jour (format AAAA-MM-JJ).
- Git : commits au fil de l'eau, mais **`git push` seulement en fin de session** (le proposer à ce moment-là).
- Répondre en français, guider pas à pas, toujours donner le chemin exact dans l'interface (menu → onglet → section → champ).
- L'utilisatrice est à l'aise en Python et SIG, débutante en plugins QGIS / Qt.

## À rappeler à l'utilisatrice en début de prochaine session

- **(noté le 2026-11-26) Étiquettes numérotant les étapes des routes.** Lors de ses premiers essais de mise en forme, elle avait des étiquettes qui numérotaient chaque étape (route) entre deux points. Elle aimerait que le plugin applique directement ce genre de mise en forme. À étudier ensemble.
  - Piste : c'est faisable. Les routes ont déjà un champ `step` (calculé par le modèle, `@row_number + 1`). Deux options : (1) ajouter l'étiquetage sur `step` dans `styles/arrows_routes_model_geojourney.qml` (le plus simple, rien à coder) ; (2) le régler en Python après `processing.run` (`QgsPalLayerSettings` + `QgsVectorLayerSimpleLabeling`), avec une case à cocher dans la fenêtre pour l'activer ou non.
  - Lui demander si elle a encore son projet / style d'essai, pour reprendre son rendu.
  - Une fois traité, retirer ce point de cette section.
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
- [test/](test/) — tests : `test_crs_utils.py`, `test_model.py` (intégration du modèle avec `data_1.csv`), `qgis_setup.py` (démarrage de QGIS)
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
& "C:\Program Files\QGIS 3.44.8in\python-qgis-ltr.bat" -m unittest geo_journey.test.test_crs_utils geo_journey.test.test_model -v
```
(22 tests OK au 2026-11-26. Les messages `ERROR 1: sqlite3_get_table...` viennent de l'étape Packaging du modèle, sans conséquence.)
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

### À faire
1. Tester le plugin depuis l'interface QGIS (SRC, styles, position des points).
2. 2 segments non joignables sur 8 dans la jointure avec `data_1.csv` (6 routes) : comprendre si c'est voulu (lignes `mouvement = 0` ?).
3. La combo « Movement » sélectionne par défaut le 1er champ (`ordre`) : présélectionner `mouvement` si le champ existe.
3b. Les colonnes `x`/`y` sont figées dans le modèle : éventuellement les rendre paramétrables (combos X / Y).
3c. Ajouter dans Qt Designer une combo pour le champ d'étiquette (`label_field`), et éventuellement un choix de style (jaune / bleu).
4. Supprimer le code de débogage (`print` des paramètres du modèle) une fois que tout fonctionne.
5. `pb_tool.cfg` (avant de déployer ou de créer un zip) : renseigner `extra_dirs: model styles` et ajouter `crs_utils.py` à `python_files` (constaté le 2026-11-30).
6. `metadata.txt` ligne 42 : « Category of the plugin… » n'est pas commentée → ajouter `#` devant.

### Points de vigilance
- Le SRC d'un CSV est celui de ses coordonnées, pas celui du projet : ne jamais utiliser le SRC du projet par défaut (cas réel : projet en 2154, CSV en degrés).
- La lecture CSV utilise `delimiter=,` : un CSV à `;` ne sera pas lu correctement.
