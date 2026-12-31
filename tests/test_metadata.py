# coding=utf-8
"""Tests de metadata.txt, la fiche d'identité que QGIS lit pour afficher et installer l'extension.

Inspiré du test généré par Plugin Builder (test_init.py) et du validateur
du site des extensions QGIS :
https://github.com/qgis/QGIS-Django/blob/master/qgis-app/plugins/validator.py

Ce test n'a pas besoin de QGIS : il lit le fichier avec configparser.
"""

import configparser
import os
import unittest

METADATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             'metadata.txt')

# Champs placés avant « End of mandatory metadata » dans metadata.txt
REQUIRED_FIELDS = [
    'name',
    'qgisMinimumVersion',
    'description',
    'about',
    'version',
    'author',
    'email',
    'tracker',
    'repository',
]


class MetadataTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # optionxform = str : garder la casse des noms (qgisMinimumVersion).
        # Un champ en double fait échouer la lecture (DuplicateOptionError),
        # comme pb_tool zip.
        cls.parser = configparser.ConfigParser()
        cls.parser.optionxform = str
        with open(METADATA_FILE, encoding='utf-8') as metadata_file:
            cls.parser.read_file(metadata_file)

    def test_has_general_section(self):
        self.assertTrue(self.parser.has_section('general'),
                        'Section [general] absente de ' + METADATA_FILE)

    def test_required_fields(self):
        """Chaque champ obligatoire est présent et rempli."""
        general = self.parser['general']
        for field in REQUIRED_FIELDS:
            with self.subTest(champ=field):
                self.assertIn(field, general, 'Champ « {} » absent'.format(field))
                self.assertTrue(general[field].strip(), 'Champ « {} » vide'.format(field))

    def test_icon_exists(self):
        """L'icône indiquée existe (sinon QGIS affiche une icône par défaut, sans message)."""
        icon = self.parser['general'].get('icon', '').strip()
        self.assertTrue(icon, 'Champ « icon » absent ou vide')
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(METADATA_FILE), icon)),
                        'Icône introuvable : ' + icon)


if __name__ == '__main__':
    unittest.main()
