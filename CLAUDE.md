# CLAUDE.md — Plugin QGIS GeoJourney

## Règles de travail (pour Claude)

- **Tenir ce fichier à jour** : à la fin de chaque session (ou après chaque étape importante), mettre à jour les sections « Fait » et « À faire » ci-dessous. L'utilisatrice travaille sur plusieurs ordinateurs : ce fichier est la seule mémoire partagée entre les machines.
- Dater les mises à jour (format AAAA-MM-JJ).
- Répondre en français, guider pas à pas, toujours donner le chemin exact dans l'interface (menu → onglet → section → champ).
- L'utilisatrice est à l'aise en Python et SIG, débutante en plugins QGIS / Qt.

## Le projet

Plugin QGIS qui génère des routes à partir de points (CSV d'un voyage) et produit une carte de voyage.
Principe : une fenêtre Qt (`geo_journey_dialog_base.ui`) récupère le fichier et les champs, puis `run()` lance le modèle `model/geo_journey.model3` via `processing.run`.

Fichiers clés :
- [geo_journey.py](geo_journey.py) — classe du plugin, `run()`, `load_model()`, chemins des styles
- [geo_journey_dialog.py](geo_journey_dialog.py) — lecture du fichier (CSV → `delimitedtext`, sinon `ogr`), remplissage des combos de champs
- [geo_journey_dialog_base.ui](geo_journey_dialog_base.ui) — interface (Qt Designer) : `inputmQgsFileWidget`, `stepmFieldComboBox`, `movementmFieldComboBox`
- [model/geo_journey.model3](model/geo_journey.model3) — modèle Processing. Paramètres : `journey_csv_file`, `ordered_field_name_of_a_journey`, `booleen_field_name_for_movement` ; sorties : `routes`, `stops`
- [styles/](styles/) — `arrows_routes_model_geojourney.qml`, `label_yellow_stops_model_geojourney.qml`, `label_blue_stops_model_geojourney.qml`
- [donnees_tests/data_1.csv](donnees_tests/data_1.csv) — données de test

Branche de travail : `feature/modeleur` (→ `develop` → `main`).

## Environnement (à refaire sur chaque nouvelle machine)

1. QGIS 3.44 : *Préférences → Options… → Système → Environnement* : cocher « Utiliser des variables personnalisées », ajouter `QGIS_PLUGINPATH` = dossier **parent** du dépôt (ex. `D:\REPO`). Redémarrer QGIS.
2. Activer le plugin : *Extensions → Installer/Gérer les extensions → Installées* → cocher « Geo Journey ».
3. Installer **Plugin Reloader** (même menu, onglet « Toutes »).
4. MCP QGIS (optionnel, pour que Claude pilote QGIS) : extension `nkarasiak/qgis-mcp`, déclarée dans `~/.claude.json` (`mcpServers.qgis`, lancée avec `uvx`). Dans QGIS, démarrer le serveur avec le bouton « Run MCP ».
5. Si Git refuse le dépôt (« dubious ownership ») : `git config --global --add safe.directory D:/REPO/geo_journey`.

## Avancement

### Fait (au 2026-11-26)
- Plugin généré avec Plugin Builder, chargé dans QGIS via `QGIS_PLUGINPATH`.
- Interface : choix du fichier et combos des champs « étape » et « mouvement », remplies automatiquement à la sélection du fichier.
- `run()` : chargement du modèle (`QgsProcessingModelAlgorithm.fromFile`), construction des paramètres, `processing.run(model, params)` avec `routes`/`stops` = `'TEMPORARY_OUTPUT'`, puis `print(result)`.
- Chemins des styles corrigés (`arrows_routes…` pour les routes, `label_yellow_stops…` pour les arrêts).
- MCP QGIS configuré et testé : connexion OK (QGIS 3.44.8).

### À faire
1. **Tester `processing.run`** avec `donnees_tests/data_1.csv` et noter les clés du dictionnaire `result`.
2. Ajouter les couches résultats au projet (`QgsProject.instance().addMapLayer(...)`) et leur appliquer les styles (`layer.loadNamedStyle(...)`, puis `layer.triggerRepaint()`).
3. Ajouter dans Qt Designer une combo pour le champ d'étiquette (`label_field`), et éventuellement un choix de style (jaune / bleu).
4. Supprimer le code de débogage (`print` des paramètres du modèle) une fois que tout fonctionne.
5. `pb_tool.cfg` : renseigner `extra_dirs: model styles`.
6. `metadata.txt` ligne 42 : « Category of the plugin… » n'est pas commentée → ajouter `#` devant.
7. Supprimer les fichiers vides `git` et `FETCH_HEAD` à la racine (créés par erreur).
8. Ajouter `__pycache__/` et `.vscode/` au `.gitignore`.

### Points de vigilance
- Le CSV est en lat/lon WGS84 (EPSG:4326), le modèle travaille en Lambert-93 (EPSG:2154) : vérifier la reprojection.
- La lecture CSV utilise `delimiter=,` : un CSV à `;` ne sera pas lu correctement.
