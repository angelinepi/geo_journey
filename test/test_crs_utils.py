# coding=utf-8
"""Tests de la détection du SRC des coordonnées X/Y (crs_utils)."""

import os
import unittest

from .qgis_setup import start_qgis, TEST_DATA_DIR

start_qgis()

from qgis.core import (QgsVectorLayer, QgsFeature, QgsCoordinateReferenceSystem)  # noqa: E402

from geo_journey.crs_utils import (coordinates_look_geographic, suggest_crs,  # noqa: E402
                                   default_target_crs)


def table_layer(rows, fields='field=x:double&field=y:double', crs=None):
    """Crée une couche mémoire avec les valeurs (x, y) données.

    Sans crs : table sans géométrie, comme un CSV ; avec crs : couche de points.
    """
    geom = 'Point?crs={}&'.format(crs) if crs else 'None?'
    layer = QgsVectorLayer(geom + fields, 'test', 'memory')
    features = []
    for row in rows:
        f = QgsFeature(layer.fields())
        f.setAttributes(list(row))
        features.append(f)
    layer.dataProvider().addFeatures(features)
    return layer


class CoordinatesLookGeographicTest(unittest.TestCase):

    def test_degrees(self):
        layer = table_layer([(2.333, 48.866), (-1.566, 43.483), (179.9, -89.9)])
        self.assertTrue(coordinates_look_geographic(layer))

    def test_lambert93_metres(self):
        layer = table_layer([(652469, 6862035), (340000, 6280000)])
        self.assertFalse(coordinates_look_geographic(layer))

    def test_one_value_out_of_range(self):
        layer = table_layer([(2.3, 48.8), (2.3, 95.0)])
        self.assertFalse(coordinates_look_geographic(layer))

    def test_empty_layer(self):
        self.assertFalse(coordinates_look_geographic(table_layer([])))

    def test_missing_field(self):
        layer = table_layer([(2.3, 48.8)], fields='field=lon:double&field=lat:double')
        self.assertFalse(coordinates_look_geographic(layer))

    def test_other_field_names(self):
        layer = table_layer([(2.3, 48.8)], fields='field=lon:double&field=lat:double')
        self.assertTrue(coordinates_look_geographic(layer, 'lon', 'lat'))

    def test_non_numeric_value(self):
        layer = table_layer([('abc', '48.8')], fields='field=x:string&field=y:string')
        self.assertFalse(coordinates_look_geographic(layer))

    def test_none_layer(self):
        self.assertFalse(coordinates_look_geographic(None))


class SuggestCrsTest(unittest.TestCase):

    def test_layer_crs_has_priority(self):
        layer = table_layer([(2.3, 48.8)], crs='EPSG:2154')
        self.assertEqual(suggest_crs(layer).authid(), 'EPSG:2154')

    def test_degrees_give_wgs84_even_if_project_is_lambert93(self):
        layer = table_layer([(2.3, 48.8)])
        project = QgsCoordinateReferenceSystem('EPSG:2154')
        self.assertEqual(suggest_crs(layer, project_crs=project).authid(), 'EPSG:4326')

    def test_metres_fall_back_to_project_crs(self):
        layer = table_layer([(652469, 6862035)])
        project = QgsCoordinateReferenceSystem('EPSG:2154')
        self.assertEqual(suggest_crs(layer, project_crs=project).authid(), 'EPSG:2154')

    def test_default_is_wgs84(self):
        layer = table_layer([(652469, 6862035)])
        self.assertEqual(suggest_crs(layer).authid(), 'EPSG:4326')
        self.assertEqual(suggest_crs(None).authid(), 'EPSG:4326')

    def test_data_1_csv(self):
        path = os.path.join(TEST_DATA_DIR, 'data_1.csv').replace('\\', '/')
        layer = QgsVectorLayer('file:///{}?delimiter=,&detectTypes=yes'.format(path),
                               'data_1', 'delimitedtext')
        self.assertTrue(layer.isValid())
        self.assertEqual(suggest_crs(layer).authid(), 'EPSG:4326')


class DefaultTargetCrsTest(unittest.TestCase):

    def test_project_crs_is_used(self):
        project = QgsCoordinateReferenceSystem('EPSG:3857')
        self.assertEqual(default_target_crs(project).authid(), 'EPSG:3857')

    def test_invalid_project_crs_gives_lambert93(self):
        self.assertEqual(default_target_crs(QgsCoordinateReferenceSystem()).authid(), 'EPSG:2154')

    def test_no_project_crs_gives_lambert93(self):
        self.assertEqual(default_target_crs(None).authid(), 'EPSG:2154')


if __name__ == '__main__':
    unittest.main()
