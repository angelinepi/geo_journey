# coding=utf-8
"""Tests du modèle : les routes ne doivent pas dépendre de la numérotation des étapes.

Les données sont créées en mémoire : donnees_tests/data_1.csv n'est pas nécessaire.
"""

import os
import unittest

from .qgis_setup import start_qgis, PLUGIN_DIR

start_qgis()

import processing  # noqa: E402
from qgis.core import (QgsCoordinateReferenceSystem, QgsFeature,  # noqa: E402
                       QgsProcessingModelAlgorithm, QgsVectorLayer)

MODEL_PATH = os.path.join(PLUGIN_DIR, 'model', 'geo_journey.model3')
STYLES_DIR = os.path.join(PLUGIN_DIR, 'styles')

# (étiquette, mouvement, y, x), dans l'ordre du voyage.
# Nice (mouvement = 0) est au milieu : la route Lyon -> Nice ne doit pas exister.
JOURNEY = [
    ('Paris', 0, 48.8667, 2.3333),
    ('Biarritz', 1, 43.4833, -1.5667),
    ('Lyon', 1, 45.7600, 4.8400),
    ('Nice', 0, 43.7000, 7.2700),
    ('Rennes', 1, 48.0833, -1.6833),
    ('Lille', 1, 50.6300, 3.0600),
]
EXPECTED_ROUTES = [
    (1, 'Paris', 'Biarritz'),
    (2, 'Biarritz', 'Lyon'),
    (4, 'Nice', 'Rennes'),
    (5, 'Rennes', 'Lille'),
]


def load_model():
    model = QgsProcessingModelAlgorithm()
    assert model.fromFile(MODEL_PATH), 'Modèle introuvable : ' + MODEL_PATH
    return model


def journey_layer(steps, row_order=None, step_field='ordre'):
    """Crée la table du voyage.

    :param steps: valeur de l'étape de chaque point de JOURNEY
    :param row_order: ordre des lignes dans la table (par défaut, celui du voyage)
    """
    layer = QgsVectorLayer(
        'None?field={}:integer&field=etiquette:string&field=mouvement:integer'
        '&field=y:double&field=x:double&field=show_label:integer'.format(step_field),
        'journey', 'memory')
    features = []
    for i in (row_order or range(len(JOURNEY))):
        label, movement, y, x = JOURNEY[i]
        feature = QgsFeature(layer.fields())
        feature.setAttributes([steps[i], label, movement, y, x, 1])
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    return layer


def run_model(layer, step_field='ordre'):
    return processing.run(load_model(), {
        'journey_csv_file': layer,
        'ordered_field_name_of_a_journey': step_field,
        'booleen_field_name_for_movement': 'mouvement',
        'input_crs': QgsCoordinateReferenceSystem('EPSG:4326'),
        'target_crs': QgsCoordinateReferenceSystem('EPSG:2154'),
        'routes_qml_style_file': os.path.join(STYLES_DIR, 'arrows_routes_model_geojourney.qml'),
        'stops_qml_style_file': os.path.join(STYLES_DIR, 'label_yellow_stops_model_geojourney.qml'),
        'routes': 'TEMPORARY_OUTPUT',
        'stops': 'TEMPORARY_OUTPUT',
    })


class ModelStepsTest(unittest.TestCase):

    def check_routes(self, steps, row_order=None, step_field='ordre'):
        """Vérifie le numéro, le départ, l'arrivée et les attributs des routes."""
        result = run_model(journey_layer(steps, row_order, step_field), step_field)
        stops = {f['etiquette']: f.geometry() for f in result['stops'].getFeatures()}
        self.assertEqual(len(stops), len(JOURNEY))

        def stop_at(vertex):
            for label, geometry in stops.items():
                point = geometry.asPoint()
                if abs(point.x() - vertex.x()) < 1 and abs(point.y() - vertex.y()) < 1:
                    return label
            return None

        routes = []
        for feature in result['routes'].getFeatures():
            vertices = list(feature.geometry().vertices())
            start, end = stop_at(vertices[0]), stop_at(vertices[-1])
            routes.append((feature['step'], start, end))
            # Les attributs de la route sont ceux de son point d'arrivée
            self.assertEqual(feature['etiquette'], end)
        self.assertEqual(sorted(routes), EXPECTED_ROUTES)

    def test_consecutive_steps(self):
        self.check_routes([1, 2, 3, 4, 5, 6])

    def test_steps_by_ten(self):
        self.check_routes([10, 20, 30, 40, 50, 60])

    def test_steps_from_zero(self):
        self.check_routes([0, 1, 2, 3, 4, 5])

    def test_missing_step(self):
        self.check_routes([1, 2, 4, 5, 6, 7])

    def test_reversed_rows(self):
        self.check_routes([1, 2, 3, 4, 5, 6], row_order=[5, 4, 3, 2, 1, 0])

    def test_shuffled_rows_with_gaps(self):
        self.check_routes([10, 20, 40, 50, 70, 80], row_order=[3, 0, 5, 1, 4, 2])

    def test_step_field_name_with_space(self):
        self.check_routes([10, 20, 30, 40, 50, 60], row_order=[3, 0, 5, 1, 4, 2],
                          step_field='mon ordre')

    def test_only_expected_outputs(self):
        """Une « Sortie finale » cochée par erreur ajoute une sortie que run() ne fournit pas."""
        # Garder le modèle dans une variable : ses paramètres sont des objets C++
        # détruits avec lui (sinon, Python plante).
        model = load_model()
        names = {d.name() for d in model.destinationParameterDefinitions()}
        self.assertEqual(names, {'routes', 'stops'})


if __name__ == '__main__':
    unittest.main()
