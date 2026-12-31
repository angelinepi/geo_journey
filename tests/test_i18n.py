# coding=utf-8
"""Tests de la traduction anglaise (i18n/geo_journey_en.ts et .qm).

Les textes sources (code et .ui) sont en français ; ces tests vérifient que
la traduction anglaise est complète et qu'elle se charge.
"""

import os
import unittest
import xml.etree.ElementTree as ET

from .qgis_setup import start_qgis, PLUGIN_DIR

start_qgis()

from qgis.PyQt.QtCore import QCoreApplication, QTranslator  # noqa: E402

I18N_DIR = os.path.join(PLUGIN_DIR, 'i18n')
TS_FILE = os.path.join(I18N_DIR, 'geo_journey_en.ts')
QM_FILE = os.path.join(I18N_DIR, 'geo_journey_en.qm')


class EnglishTsFileTest(unittest.TestCase):
    """Le fichier .ts (source des traductions) est complet."""

    @classmethod
    def setUpClass(cls):
        cls.root = ET.parse(TS_FILE).getroot()
        cls.messages = cls.root.findall('.//message')

    def test_languages(self):
        self.assertEqual(self.root.get('language'), 'en')
        self.assertEqual(self.root.get('sourcelanguage'), 'fr')

    def test_has_messages(self):
        self.assertGreater(len(self.messages), 0)

    def test_every_message_is_translated(self):
        """Échoue si un texte a été ajouté sans être traduit (voir ARCHITECTURE.md,
        « Mettre à jour les traductions »)."""
        missing = []
        for message in self.messages:
            translation = message.find('translation')
            if (translation is None or not (translation.text or '').strip()
                    or translation.get('type') in ('unfinished', 'obsolete', 'vanished')):
                missing.append(message.find('source').text)
        self.assertEqual(missing, [], 'Textes sans traduction anglaise : {}'.format(missing))


class EnglishQmFileTest(unittest.TestCase):
    """Le fichier compilé .qm se charge et traduit les textes."""

    @classmethod
    def setUpClass(cls):
        cls.translator = QTranslator()
        assert cls.translator.load(QM_FILE), 'Impossible de charger ' + QM_FILE
        QCoreApplication.installTranslator(cls.translator)

    @classmethod
    def tearDownClass(cls):
        QCoreApplication.removeTranslator(cls.translator)

    def test_dialog_label(self):
        self.assertEqual(QCoreApplication.translate('GeoJourneyDialogBase', 'Étape'), 'Step')
        self.assertEqual(QCoreApplication.translate('GeoJourneyDialogBase', 'SRC cible'),
                         'Target CRS')

    def test_plugin_texts(self):
        self.assertEqual(QCoreApplication.translate('GeoJourney', 'Arrêts'), 'Stops')
        self.assertEqual(QCoreApplication.translate('GeoJourney', 'Aucun fichier source sélectionné.'),
                         'No source file selected.')

    def test_qm_is_up_to_date(self):
        """Chaque texte du .ts est bien traduit par le .qm (oubli de lrelease sinon)."""
        root = ET.parse(TS_FILE).getroot()
        for context in root.findall('context'):
            name = context.find('name').text
            for message in context.findall('message'):
                source = message.find('source').text
                expected = message.find('translation').text
                self.assertEqual(QCoreApplication.translate(name, source), expected,
                                 '{} / {}'.format(name, source))


if __name__ == '__main__':
    unittest.main()
