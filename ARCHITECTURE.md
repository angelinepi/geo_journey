# GeoJourney : architecture du dépôt

Ce document s'adresse aux **développeurs** qui lisent ou modifient le code : organisation du dépôt et rôle de chaque fichier. Pour installer et utiliser l'extension, voir le [README](README.md) ; pour l'avancement et ce qui reste à faire, voir [PLAN.md](PLAN.md).

## Principe

1. L'utilisateur ouvre la fenêtre de l'extension et choisit un fichier CSV, ses champs et deux SRC.
2. La fenêtre lit le fichier et remplit les listes de champs.
3. Au clic sur « OK », `run()` charge le modèle `model/geo_journey.model3` (créé dans le modeleur graphique de QGIS).
4. `processing.run` exécute le modèle avec les choix de l'utilisateur et les chemins des styles.
5. Le modèle renvoie deux couches temporaires déjà stylées, `routes` et `stops`, que `run()` ajoute au projet.

Tout le traitement géographique est dans le modèle ; le code Python ne fait que l'interface et l'appel.

## Schéma du dépôt

Repères : **[zip]** fichier livré avec l'extension (liste dans `pb_tool.cfg`) ; **[dev]** versionné, utile au développement seulement ; **[local]** présent sur le poste du développeur, non versionné.

```
geo_journey/
│
├── __init__.py                       [zip]   point d'entrée lu par QGIS
├── geo_journey.py                    [zip]   classe de l'extension : menu, run()
├── geo_journey_dialog.py             [zip]   logique de la fenêtre
├── geo_journey_dialog_base.ui        [zip]   dessin de la fenêtre (Qt Designer)
├── crs_utils.py                      [zip]   SRC proposés dans la fenêtre
├── metadata.txt                      [zip]   fiche d'identité de l'extension
├── icon.png                          [zip]   icône du menu et de la barre d'outils
│
├── model/
│   └── geo_journey.model3            [zip]   modèle Processing : tout le traitement
│
├── styles/
│   ├── arrows_routes_model_geojourney.qml        [zip]   routes : flèches numérotées
│   ├── label_yellow_stops_model_geojourney.qml   [zip]   arrêts : étiquettes jaunes (utilisé)
│   └── label_blue_stops_model_geojourney.qml     [zip]   arrêts : étiquettes bleues (inutilisé)
│
├── test/
│   ├── __init__.py                   [dev]   fait de test/ un paquet Python
│   ├── qgis_setup.py                 [dev]   démarre QGIS et Processing pour les tests
│   ├── test_crs_utils.py             [dev]   SRC proposés
│   ├── test_model.py                 [dev]   modèle complet sur donnees_tests/data_1.csv
│   ├── test_model_steps.py           [dev]   numérotation des étapes
│   ├── test_dialog_fields.py         [dev]   fenêtre : listes de champs, SRC cible
│   ├── test_geo_journey_dialog.py    [dev]   ancien test de Plugin Builder (cassé)
│   └── test_resources.py             [dev]   ancien test de Plugin Builder (cassé)
│
├── help/                             [dev]   documentation Sphinx générée, vide
│   ├── Makefile, make.bat
│   └── source/ (conf.py, index.rst)
├── i18n/
│   └── af.ts                         [dev]   exemple de fichier de traduction
├── scripts/                          [dev]   scripts générés (traductions, Linux)
│   ├── compile-strings.sh
│   ├── update-strings.sh
│   └── run-env-linux.sh
│
├── pb_tool.cfg                       [dev]   contenu du zip et dossier de construction
├── README.md                         [dev]   guide d'utilisation
├── ARCHITECTURE.md                   [dev]   ce document
├── PLAN.md                           [dev]   objectif, avancement, à faire
├── .gitignore                        [dev]   fichiers ignorés par Git
│
└── (non versionnés)
    ├── donnees_tests/                [local] CSV d'exemple, nécessaires aux tests
    ├── archives/                     [local] anciens fichiers de Plugin Builder
    ├── basemap/                      [local] dossier vide
    ├── CLAUDE.md, .claude/           [local] notes et réglages de l'assistant IA
    ├── .vscode/                      [local] réglages de l'éditeur
    └── __pycache__/                  [local] cache Python
```

## Rôle de chaque fichier

### Racine : le code de l'extension

**`__init__.py`**
QGIS appelle sa fonction `classFactory(iface)` au chargement de l'extension. Elle renvoie une instance de `GeoJourney` (dans `geo_journey.py`). Ne contient rien d'autre.

**`geo_journey.py`**
La classe `GeoJourney`, chef d'orchestre de l'extension :
- `__init__` : prépare la traduction (cherche un fichier dans `i18n/`, sans effet aujourd'hui), calcule les chemins du modèle et des deux styles utilisés (`arrows_routes…` pour les routes, `label_yellow_stops…` pour les arrêts).
- `initGui` / `unload` : ajoutent puis retirent l'entrée du menu *Extensions → Geo Journey* et l'icône de la barre d'outils.
- `load_model()` : charge `model/geo_journey.model3` avec `QgsProcessingModelAlgorithm.fromFile()`. Le modèle n'est pas exporté en Python : le fichier `.model3` est lu tel quel.
- `run()` : ouvre la fenêtre (créée une seule fois par session), vérifie qu'un fichier est choisi, construit le dictionnaire de paramètres du modèle, lance `processing.run`, puis ajoute `result['stops']` et `result['routes']` au projet.

**`geo_journey_dialog.py`**
La classe `GeoJourneyDialog`, logique de la fenêtre :
- au démarrage : SRC des coordonnées réglé sur EPSG:4326 ; SRC cible réglé sur celui du projet (`default_target_crs()`) ;
- `read_file()` : ouvre le fichier choisi. Un `.csv` est lu avec le fournisseur `delimitedtext` (séparateur virgule, détection des types) ; les autres formats avec `ogr`. Renvoie `None` si la couche est invalide ;
- `update_fields()` : appelée à chaque changement de fichier. Remplit les listes « Step » et « Movement », présélectionne un champ `mouvement` s'il existe (majuscules ignorées), propose le SRC des coordonnées avec `suggest_crs()`.

**`geo_journey_dialog_base.ui`**
Le dessin de la fenêtre, à ouvrir avec Qt Designer (fourni avec QGIS). Il est chargé à l'exécution par `uic.loadUiType`, sans compilation. Noms des widgets utilisés dans le code :
- `inputmQgsFileWidget` : choix du fichier (« Source ») ;
- `stepmFieldComboBox` : champ d'étape (« Step ») ;
- `movementmFieldComboBox` : champ de mouvement (« Movement ») ;
- `crsmQgsProjectionSelectionWidget` : SRC des colonnes x/y (« Coordinates CRS ») ;
- `targetCrsmQgsProjectionSelectionWidget` : SRC des couches produites (« Target CRS »).

**`crs_utils.py`**
Fonctions sans interface, faciles à tester :
- `coordinates_look_geographic()` : vrai si toutes les valeurs x/y tiennent dans [-180, 180] / [-90, 90] ;
- `suggest_crs()` : SRC proposé pour les coordonnées. Ordre : SRC déclaré par la couche, puis EPSG:4326 si les valeurs ressemblent à des degrés, puis SRC du projet, puis EPSG:4326 ;
- `default_target_crs()` : SRC cible proposé : celui du projet, sinon EPSG:2154.

**`metadata.txt`**
Lu par QGIS et par le dépôt officiel des extensions : nom, description, version, auteur, version minimale de QGIS, catégorie, icône, drapeau `experimental`. Obligatoire.

**`icon.png`**
Icône affichée dans le menu et la barre d'outils. Lue directement par son chemin (pas de fichier de ressources Qt compilé).

### `model/` : le traitement

**`geo_journey.model3`**
Modèle Processing créé dans le modeleur graphique. À modifier **dans le modeleur** (*Traitement → Modeleur graphique…*) : un enregistrement réécrit tout le fichier XML, ce qui donne de gros diffs.

Entrées :
- `journey_csv_file` : la couche lue par la fenêtre ;
- `ordered_field_name_of_a_journey` : champ d'étape ;
- `booleen_field_name_for_movement` : champ de mouvement ;
- `label_field` : champ recopié des arrêts vers les routes par la jointure (non transmis par `run()` : valeur par défaut `etiquette`) ;
- `input_crs` : SRC des colonnes x/y ;
- `target_crs` : SRC des couches produites ;
- `routes_qml_style_file`, `stops_qml_style_file` : chemins des styles.

Sorties : `routes` et `stops`.

Étapes, dans l'ordre :
1. « Create points layer XY columns » : points à partir des colonnes `x` et `y` (noms figés), lus dans `input_crs` ;
2. « Reproject layer input » : reprojection dans `target_crs`. Toute la suite travaille dans ce SRC ;
3. « Spatial index on input » ;
4. « Calculate rank » : champ `rank`, position de chaque point dans le voyage (fonctionne avec des étapes 1, 2, 3… comme 10, 20, 30…) ;
5. « points to path » : une ligne qui relie les points triés sur `"rank"` ;
6. « explode lines » : une ligne par segment ; puis index spatial et « Add field ordrer of segments » (champ `step`, numéro du segment) ;
7. en parallèle, « filter_movement_is_true » garde les points dont le mouvement vaut vrai, et « reorder_1 » leur donne `step_2 = rank - 1` ;
8. « Join_attributes_to_lines » : jointure `step` = `step_2`. Seuls les segments qui arrivent sur un point « en mouvement » sont gardés ;
9. « Apply routes style » / « Apply stops style », puis « Packaging » des deux couches.

### `styles/` : la mise en forme

- **`arrows_routes_model_geojourney.qml`** : routes en flèches courbes, étiquetées avec le champ `step`. La courbe est calculée avec `length($geometry)`, qui travaille dans les unités de la couche ; ne pas utiliser `$length` (mètres sur l'ellipsoïde), qui casse la courbe dès que le SRC cible est en degrés.
- **`label_yellow_stops_model_geojourney.qml`** : arrêts avec étiquettes jaunes ; lit les champs `etiquette` (texte) et `show_label` (1/0). C'est le style utilisé.
- **`label_blue_stops_model_geojourney.qml`** : variante bleue, mêmes champs. Pas encore utilisée.

Les chemins de ces fichiers sont calculés dans `geo_journey.py` et passés au modèle.

### `test/` : les tests

- **`qgis_setup.py`** : `start_qgis()` démarre QGIS sans interface (ou réutilise l'instance ouverte) et initialise Processing ; définit `PLUGIN_DIR` et `TEST_DATA_DIR` (`donnees_tests/`).
- **`test_crs_utils.py`** : `coordinates_look_geographic()`, `suggest_crs()`, `default_target_crs()`.
- **`test_model.py`** : lance le modèle sur `donnees_tests/data_1.csv`. Vérifie les sorties en EPSG:2154 (position de Paris, nombre d'arrêts, style flèches, étiquettes) et en EPSG:4326.
- **`test_model_steps.py`** : construit des voyages en mémoire (étapes 1…n, 10, 20…, départ à 0, étape manquante, lignes inversées ou mélangées, nom de champ avec espace) et vérifie le numéro, le départ et l'arrivée de chaque route. Ne dépend d'aucun fichier.
- **`test_dialog_fields.py`** : ouvre la fenêtre avec des CSV temporaires ; vérifie les listes de champs, la présélection de `mouvement` et le SRC cible.
- **`test_geo_journey_dialog.py`**, **`test_resources.py`** : exemples générés par Plugin Builder, jamais adaptés. Le premier a un import cassé ; le second teste un `resources.py` qui n'existe pas. Ils font échouer la collecte de `pytest` si on lance tout le dossier.

### `help/`, `i18n/`, `scripts/` : générés par Plugin Builder

- **`help/`** : squelette de documentation Sphinx (`source/conf.py`, `source/index.rst` vide, `Makefile`, `make.bat`). Rien n'est écrit pour l'instant ; `help/build/` est une sortie générée.
- **`i18n/af.ts`** : exemple de fichier de traduction Qt (afrikaans). Aucune traduction réelle.
- **`scripts/`** : `update-strings.sh` et `compile-strings.sh` (extraction et compilation des traductions), `run-env-linux.sh` (variables d'environnement QGIS sous Linux). Non utilisés.

### Outils du dépôt

- **`pb_tool.cfg`** : configuration de pb_tool. `python_files`, `main_dialog`, `extras` et `extra_dirs` listent exactement ce qui entre dans le zip ; `plugin_path` est le dossier de construction (à adapter à chaque poste).
- **`README.md`** : guide d'utilisation (installation, format du CSV, fenêtre, limites).
- **`PLAN.md`** : objectif, état des fichiers, fait, à faire.
- **`ARCHITECTURE.md`** : ce document.
- **`.gitignore`** : exclut les caches, les réglages d'éditeur et d'assistant, `archives/`, `donnees_tests/`, `pylintrc`, `Makefile`.

### Fichiers locaux (non versionnés)

- **`donnees_tests/`** : `data_1.csv` (voyage d'exemple) et `data_10.csv` (étapes 10, 20, 30…). Nécessaires à `test_model.py` : à copier sur chaque poste.
- **`archives/`** : anciens `Makefile`, `pylintrc` et README de Plugin Builder, gardés pour mémoire.
- **`basemap/`** : dossier vide.
- **`CLAUDE.md`**, **`.claude/`** : notes de travail et réglages de l'assistant IA.
- **`.vscode/`**, **`__pycache__/`** : réglages de l'éditeur, cache Python.

## Lancer les tests

Il faut un Python capable de faire `import qgis`. Deux possibilités :

- **Le Python fourni avec QGIS.** Sous Windows, `python-qgis-ltr.bat` (ou `python-qgis.bat`) dans le dossier `bin` de l'installation de QGIS, ou l'*OSGeo4W Shell*. Sous macOS/Linux, le `python3` utilisé par QGIS. Depuis le dossier **parent** du dépôt :
  ```
  <python de QGIS> -m unittest geo_journey.test.test_crs_utils geo_journey.test.test_model geo_journey.test.test_model_steps geo_journey.test.test_dialog_fields -v
  ```
- **pytest dans un environnement qui contient QGIS** (par exemple un environnement conda avec le paquet `qgis`). Depuis le dossier `test/`, en nommant les fichiers pour éviter les anciens tests cassés :
  ```
  pytest test_crs_utils.py test_model.py test_model_steps.py test_dialog_fields.py -v
  ```

`test_model.py` a besoin de `donnees_tests/data_1.csv`, qui n'est pas versionné. Les messages `ERROR 1: sqlite3_get_table...` viennent de l'étape « Packaging » du modèle et sont sans conséquence.

## Fabriquer le zip

Le zip à partager est fabriqué avec [pb_tool](https://github.com/jonah-sullivan/plugin_build_tool). Ne pas zipper le dépôt à la main : il contient des tests et des fichiers de développement.

Prérequis : `pip install pb_tool` (n'importe quel Python 3, QGIS inutile), et `zip` ou `7z` dans le `PATH` (sous Windows : installer 7-Zip et ajouter son dossier au `PATH`).

Depuis la racine du dépôt :

```
pb_tool validate
pb_tool zip -n
```

- `validate` vérifie `pb_tool.cfg` et la présence d'un programme de zip.
- `zip` copie les fichiers dans le dossier `plugin_path`, puis crée `geo_journey.zip` à la racine. `-n` saute la construction de la documentation Sphinx.
- Le dossier de construction doit être **hors** du dossier où QGIS cherche les extensions (`QGIS_PLUGINPATH`), sinon QGIS voit l'extension deux fois. Pour en utiliser un autre sans modifier le fichier : `pb_tool zip -n -p <dossier>`.
- Un nouveau fichier Python doit être ajouté à `python_files`, un nouveau dossier à `extra_dirs` ; sinon il manque dans le zip, sans message d'erreur.
