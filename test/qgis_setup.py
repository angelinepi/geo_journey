# coding=utf-8
"""Démarre QGIS (sans interface) et Processing pour les tests.

Lancer les tests depuis le dossier PARENT du plugin (ex. D:\\REPO), avec le
Python de QGIS (OSGeo4W Shell ou python-qgis-ltr.bat) :

    python -m unittest discover -s geo_journey/test -t . -p "test_*.py" -v
"""

import os
import sys

from qgis.core import QgsApplication

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_DATA_DIR = os.path.join(PLUGIN_DIR, 'donnees_tests')

_APP = None


def start_qgis():
    """Retourne l'application QGIS, en la créant au premier appel.

    Si les tests tournent dans un QGIS déjà ouvert (console, MCP), on réutilise
    l'instance existante.
    """
    global _APP
    if QgsApplication.instance() is not None:
        _APP = QgsApplication.instance()
    elif _APP is None:
        _APP = QgsApplication([], False)
        _APP.initQgis()

    # Processing est une extension Python : il faut l'ajouter au chemin
    plugins_dir = os.path.join(QgsApplication.prefixPath(), 'python', 'plugins')
    if plugins_dir not in sys.path:
        sys.path.append(plugins_dir)
    from processing.core.Processing import Processing
    Processing.initialize()
    return _APP
