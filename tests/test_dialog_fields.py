# coding=utf-8
"""Tests de la fenêtre : champ « mouvement » présélectionné à l'ouverture d'un CSV."""

import os
import tempfile
import unittest

from .qgis_setup import start_qgis

start_qgis()

from geo_journey.geo_journey_dialog import GeoJourneyDialog  # noqa: E402


class DialogFieldsTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dialog = GeoJourneyDialog()

    def tearDown(self):
        # Fermer la fenêtre et la couche avant de supprimer les CSV (fichiers verrouillés)
        self.dialog.update_fields('')
        self.dialog.deleteLater()
        self.dialog = None
        self.temp_dir.cleanup()

    def open_csv(self, name, header):
        """Crée un CSV et le choisit dans la fenêtre, comme le ferait l'utilisateur."""
        path = os.path.join(self.temp_dir.name, name).replace('\\', '/')
        with open(path, 'w', encoding='utf-8') as csv_file:
            csv_file.write(header + '\n1,Paris,0,48.8667,2.3333\n2,Lyon,1,45.76,4.84\n')
        self.dialog.inputmQgsFileWidget.setFilePath(path)
        self.assertIsNotNone(self.dialog.input_layer)

    def test_movement_field_is_preselected(self):
        self.open_csv('a.csv', 'ordre,etiquette,mouvement,y,x')
        self.assertEqual(self.dialog.movementmFieldComboBox.currentField(), 'mouvement')
        self.assertEqual(self.dialog.stepmFieldComboBox.currentField(), 'ordre')

    def test_movement_field_ignores_case(self):
        self.open_csv('b.csv', 'ordre,etiquette,Mouvement,y,x')
        self.assertEqual(self.dialog.movementmFieldComboBox.currentField(), 'Mouvement')

    def test_other_field_name_is_accepted(self):
        """Sans champ « mouvement », on garde le choix par défaut, sans erreur."""
        self.open_csv('c.csv', 'ordre,etiquette,deplacement,y,x')
        self.assertIn(self.dialog.movementmFieldComboBox.currentField(),
                      self.dialog.input_layer.fields().names())

    def test_labels_are_in_french_by_default(self):
        """Sans traduction chargée, la fenêtre affiche les textes sources (français)."""
        self.assertEqual(self.dialog.windowTitle(), 'GeoJourney')
        self.assertEqual(self.dialog.inputgroupBox.title(), "Données d'entrée")
        self.assertEqual(self.dialog.label.text(), 'Fichier source')
        self.assertEqual(self.dialog.label_2.text(), 'Étape')
        self.assertEqual(self.dialog.label_3.text(), 'Mouvement')
        self.assertEqual(self.dialog.label_4.text(), 'SRC des coordonnées')
        self.assertEqual(self.dialog.label_5.text(), 'SRC cible')

    def test_target_crs_is_prefilled(self):
        """Le SRC cible est pré-rempli (SRC du projet, ou EPSG:2154 sans projet)."""
        crs = self.dialog.targetCrsmQgsProjectionSelectionWidget.crs()
        self.assertTrue(crs.isValid())

    def test_target_crs_follows_project_crs(self):
        from qgis.core import QgsProject, QgsCoordinateReferenceSystem
        project = QgsProject.instance()
        old_crs = project.crs()
        try:
            project.setCrs(QgsCoordinateReferenceSystem('EPSG:3857'))
            dialog = GeoJourneyDialog()
            self.assertEqual(dialog.targetCrsmQgsProjectionSelectionWidget.crs().authid(),
                             'EPSG:3857')
            dialog.deleteLater()
        finally:
            project.setCrs(old_crs)

    def test_preselected_when_changing_file(self):
        self.open_csv('d.csv', 'ordre,etiquette,deplacement,y,x')
        self.open_csv('e.csv', 'ordre,etiquette,mouvement,y,x')
        self.assertEqual(self.dialog.movementmFieldComboBox.currentField(), 'mouvement')


if __name__ == '__main__':
    unittest.main()
