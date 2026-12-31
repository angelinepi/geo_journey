# coding=utf-8
"""Test d'intégration du modèle geo_journey.model3 avec donnees_tests/data_1.csv."""

import os
import unittest

from .qgis_setup import start_qgis, PLUGIN_DIR, TEST_DATA_DIR

start_qgis()

import processing  # noqa: E402
from qgis.core import (QgsProcessingModelAlgorithm, QgsVectorLayer,  # noqa: E402
                       QgsCoordinateReferenceSystem, QgsPointXY, QgsGeometry)

MODEL_PATH = os.path.join(PLUGIN_DIR, 'model', 'geo_journey.model3')
STYLES_DIR = os.path.join(PLUGIN_DIR, 'styles')
# Emprise large en Lambert-93 couvrant la France et le sud de l'Angleterre
L93_BOX = (-500000, 5500000, 1500000, 7500000)
PARIS_L93 = QgsPointXY(652469, 6862035)


def symbol_layer_types(symbol):
    """Liste récursive des types de couches de symbole (sous-symboles inclus)."""
    types = []
    for sl in symbol.symbolLayers():
        types.append(sl.layerType())
        if sl.subSymbol() is not None:
            types.extend(symbol_layer_types(sl.subSymbol()))
    return types


def load_data_1():
    path = os.path.join(TEST_DATA_DIR, 'data_1.csv').replace('\\', '/')
    return QgsVectorLayer('file:///{}?delimiter=,&detectTypes=yes'.format(path),
                          'data_1', 'delimitedtext')


def run_model(model, csv, target_crs):
    return processing.run(model, {
        'journey_csv_file': csv,
        'ordered_field_name_of_a_journey': 'ordre',
        'booleen_field_name_for_movement': 'mouvement',
        'label_field': 'etiquette',
        'input_crs': QgsCoordinateReferenceSystem('EPSG:4326'),
        'target_crs': QgsCoordinateReferenceSystem(target_crs),
        'routes_qml_style_file': os.path.join(STYLES_DIR, 'arrows_routes_model_geojourney.qml'),
        'stops_qml_style_file': os.path.join(STYLES_DIR, 'label_yellow_stops_model_geojourney.qml'),
        'routes': 'TEMPORARY_OUTPUT',
        'stops': 'TEMPORARY_OUTPUT',
    })


class ModelTest(unittest.TestCase):
    """Cas de référence : SRC cible = Lambert-93 (EPSG:2154)."""

    @classmethod
    def setUpClass(cls):
        cls.model = QgsProcessingModelAlgorithm()
        assert cls.model.fromFile(MODEL_PATH), 'Modèle introuvable : ' + MODEL_PATH
        cls.csv = load_data_1()
        cls.result = run_model(cls.model, cls.csv, 'EPSG:2154')
        cls.routes = cls.result['routes']
        cls.stops = cls.result['stops']

    def test_model_has_input_crs_parameter(self):
        param = self.model.parameterDefinition('input_crs')
        self.assertIsNotNone(param)
        self.assertEqual(param.type(), 'crs')

    def test_model_has_target_crs_parameter(self):
        param = self.model.parameterDefinition('target_crs')
        self.assertIsNotNone(param)
        self.assertEqual(param.type(), 'crs')

    def test_outputs_are_layers(self):
        self.assertIsInstance(self.routes, QgsVectorLayer)
        self.assertIsInstance(self.stops, QgsVectorLayer)

    def test_one_stop_per_csv_row(self):
        self.assertEqual(self.stops.featureCount(), self.csv.featureCount())

    def test_routes_not_empty(self):
        self.assertGreater(self.routes.featureCount(), 0)

    def test_outputs_in_lambert93(self):
        self.assertEqual(self.stops.crs().authid(), 'EPSG:2154')
        self.assertEqual(self.routes.crs().authid(), 'EPSG:2154')

    def test_stops_are_really_in_lambert93(self):
        """Les degrés doivent avoir été reprojetés (et non lus comme des mètres)."""
        ext = self.stops.extent()
        xmin, ymin, xmax, ymax = L93_BOX
        self.assertGreaterEqual(ext.xMinimum(), xmin)
        self.assertGreaterEqual(ext.yMinimum(), ymin)
        self.assertLessEqual(ext.xMaximum(), xmax)
        self.assertLessEqual(ext.yMaximum(), ymax)

    def test_paris_is_at_the_right_place(self):
        paris = [f for f in self.stops.getFeatures() if f['etiquette'] == 'Paris']
        self.assertTrue(paris)
        distance = paris[0].geometry().distance(QgsGeometry.fromPointXY(PARIS_L93))
        self.assertLess(distance, 5000)  # moins de 5 km

    def test_routes_have_arrow_style(self):
        symbol = self.routes.renderer().symbol()
        self.assertIn('ArrowLine', symbol_layer_types(symbol))

    def test_routes_are_labelled_with_step(self):
        """Chaque route doit afficher son numéro d'étape (champ présent dans la couche)."""
        self.assertTrue(self.routes.labelsEnabled())
        settings = self.routes.labeling().settings()
        self.assertEqual(settings.fieldName, 'step')
        self.assertFalse(settings.isExpression)
        self.assertIn('step', self.routes.fields().names())

    def test_stops_have_labels(self):
        self.assertTrue(self.stops.labelsEnabled())

    def test_arrow_style_does_not_use_ellipsoidal_length(self):
        """$length est en mètres (ellipsoïde), translate() en unités de la couche :
        avec un SRC cible en degrés, la courbe des flèches partirait très loin."""
        path = os.path.join(STYLES_DIR, 'arrows_routes_model_geojourney.qml')
        with open(path, encoding='utf-8') as qml:
            self.assertNotIn('$length', qml.read())


class ModelTargetCrsTest(unittest.TestCase):
    """SRC cible choisi par l'utilisateur : ici WGS 84 (EPSG:4326)."""

    @classmethod
    def setUpClass(cls):
        cls.model = QgsProcessingModelAlgorithm()
        assert cls.model.fromFile(MODEL_PATH), 'Modèle introuvable : ' + MODEL_PATH
        cls.csv = load_data_1()
        cls.result = run_model(cls.model, cls.csv, 'EPSG:4326')
        cls.routes = cls.result['routes']
        cls.stops = cls.result['stops']

    def test_outputs_in_target_crs(self):
        self.assertEqual(self.stops.crs().authid(), 'EPSG:4326')
        self.assertEqual(self.routes.crs().authid(), 'EPSG:4326')

    def test_paris_is_at_the_right_place(self):
        paris = [f for f in self.stops.getFeatures() if f['etiquette'] == 'Paris']
        self.assertTrue(paris)
        point = paris[0].geometry().asPoint()
        self.assertAlmostEqual(point.x(), 2.333333, places=3)
        self.assertAlmostEqual(point.y(), 48.866667, places=3)

    def test_same_number_of_routes_as_in_lambert93(self):
        lambert93 = run_model(self.model, self.csv, 'EPSG:2154')
        self.assertEqual(self.routes.featureCount(), lambert93['routes'].featureCount())
        self.assertEqual(self.stops.featureCount(), self.csv.featureCount())


if __name__ == '__main__':
    unittest.main()
