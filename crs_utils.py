# -*- coding: utf-8 -*-
"""Aide au choix du SRC des coordonnées X/Y du fichier source.

Le SRC proposé à l'utilisateur est, dans l'ordre :
1. le SRC de la couche, si le fichier en déclare un (GeoPackage, shapefile...) ;
2. EPSG:4326 si toutes les valeurs X/Y ressemblent à des degrés (lon/lat) ;
3. le SRC du projet, sinon ;
4. EPSG:4326 en dernier recours.
L'utilisateur peut toujours le modifier dans la fenêtre du plugin.

Le SRC cible (celui des couches produites) proposé est celui du projet,
ou EPSG:2154 si le projet n'en a pas (voir default_target_crs).
"""

from qgis.core import QgsCoordinateReferenceSystem

WGS84 = 'EPSG:4326'
LAMBERT93 = 'EPSG:2154'


def coordinates_look_geographic(layer, x_field='x', y_field='y'):
    """Retourne True si toutes les valeurs X/Y sont dans [-180, 180] / [-90, 90].

    Retourne False si la couche est vide, si un champ manque ou si une valeur
    n'est pas numérique.
    """
    if layer is None or not layer.isValid():
        return False
    names = layer.fields().names()
    if x_field not in names or y_field not in names:
        return False

    count = 0
    for feature in layer.getFeatures():
        try:
            x = float(feature[x_field])
            y = float(feature[y_field])
        except (TypeError, ValueError):
            return False
        if not (-180 <= x <= 180 and -90 <= y <= 90):
            return False
        count += 1
    return count > 0


def suggest_crs(layer, x_field='x', y_field='y', project_crs=None):
    """Propose le SRC le plus probable pour les coordonnées X/Y de la couche."""
    if layer is not None and layer.isValid() and layer.crs().isValid():
        return layer.crs()
    if coordinates_look_geographic(layer, x_field, y_field):
        return QgsCoordinateReferenceSystem(WGS84)
    if project_crs is not None and project_crs.isValid():
        return project_crs
    return QgsCoordinateReferenceSystem(WGS84)


def default_target_crs(project_crs=None):
    """Propose le SRC des couches produites : celui du projet, sinon EPSG:2154."""
    if project_crs is not None and project_crs.isValid():
        return project_crs
    return QgsCoordinateReferenceSystem(LAMBERT93)
