# GeoJourney : extension QGIS

Ce guide s'adresse aux **personnes qui installent et utilisent** l'extension. L'avancement du projet et ce qui reste à faire sont dans [PLAN.md](PLAN.md) ; pour contribuer au code, voir [ARCHITECTURE.md](ARCHITECTURE.md).

GeoJourney transforme un fichier CSV décrivant un voyage en carte : les arrêts sont des points étiquetés, et les trajets entre eux sont des routes fléchées et numérotées dans l'ordre du voyage.

> Extension **expérimentale** (version 0.1).

## Installation

1. Récupérer le fichier `geo_journey.zip`.
2. Dans QGIS : *Extensions → Installer/Gérer les extensions… → Installer depuis un ZIP*.
3. Choisir le fichier `geo_journey.zip`, puis cliquer sur « Installer l'extension ».
4. Vérifier, dans l'onglet « Installées » de la même fenêtre, que « Geo Journey » est coché.

## Préparer le fichier CSV

Le fichier doit utiliser la **virgule** comme séparateur et contenir une ligne par arrêt, avec les colonnes suivantes :

| Colonne | Contenu |
|---|---|
| `x` | Longitude (ou X). Le nom de la colonne doit être exactement `x`. |
| `y` | Latitude (ou Y). Le nom de la colonne doit être exactement `y`. |
| colonne d'étape (nom libre, par exemple `ordre`) | Ordre de l'arrêt dans le voyage : 1, 2, 3… ou 10, 20, 30… Seul l'ordre compte. |
| colonne de mouvement (nom libre, par exemple `mouvement`) | `1` : une route arrive à cet arrêt depuis le précédent. `0` : pas de route (par exemple le point de départ, ou un trajet à ne pas dessiner). |
| `etiquette` | Texte affiché à côté de l'arrêt. |
| `show_label` | `1` pour afficher l'étiquette, `0` pour la masquer. |

Exemple :

```
ordre,etiquette,mouvement,y,x,show_label
1,Paris,0,48.866667,2.333333,1
2,Biarritz,1,43.48333,-1.56667,1
3,Bordeaux,1,44.837789,-0.57918,1
```

## Utilisation

L'interface est en français. Si QGIS est réglé en anglais, elle s'affiche en anglais (les libellés anglais sont indiqués entre parenthèses).

1. Ouvrir la fenêtre : *Extensions → GeoJourney → Générer les routes d'un voyage*, ou cliquer sur l'icône de l'extension dans la barre d'outils.
2. **Fichier source** (*Source file*) : choisir le fichier CSV. Les listes de champs se remplissent automatiquement.
3. **Étape** (*Step*) : choisir la colonne d'étape.
4. **Mouvement** (*Movement*) : choisir la colonne de mouvement (une colonne nommée `mouvement` est proposée d'office si elle existe).
5. **SRC des coordonnées** (*Coordinates CRS*) : système de coordonnées des colonnes `x` et `y`. Il est proposé automatiquement (EPSG:4326 si les valeurs ressemblent à des degrés) ; le corriger si les coordonnées sont dans un autre système, par exemple en Lambert-93 (EPSG:2154).
6. **SRC cible** (*Target CRS*) : système de coordonnées des couches qui seront créées. Par défaut, c'est celui du projet en cours (ou Lambert-93, EPSG:2154, si le projet n'en a pas) ; le changer si besoin.
7. Cliquer sur « OK ».

## Résultat

Deux couches sont ajoutées au projet, déjà mises en forme :

- **Arrêts** (*Stops*) : les points étiquetés ;
- **Routes** : les flèches numérotées dans l'ordre du voyage.

Elles sont dans le système choisi dans « SRC cible », quel que soit le système des coordonnées du CSV.

Ce sont des **couches temporaires** : elles disparaissent à la fermeture du projet. Pour les garder, faire un clic droit sur chaque couche → *Exporter → Sauvegarder les entités sous…*.

## Limites connues

- Les fichiers CSV séparés par des points-virgules (`;`) ne sont pas pris en charge.
- Les colonnes de coordonnées doivent s'appeler `x` et `y`.
- Si deux arrêts ont la même étape, les routes peuvent être fausses : vérifier que chaque étape est unique.
