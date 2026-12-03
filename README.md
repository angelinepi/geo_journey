# GeoJourney QGIS plugin
Repository for the experimental QGIS plugin GeoJourney

## Building the plugin zip

The zip that is shared or installed in QGIS (*Plugins → Manage and Install Plugins… → Install from ZIP*) is built with [pb_tool](https://github.com/jonah-sullivan/plugin_build_tool), a command-line tool. Do not zip the repository by hand: it contains tests, test data and development files that must not be shipped.

pb_tool reads [pb_tool.cfg](pb_tool.cfg), which lists exactly what goes into the plugin.

### Prerequisites

- pb_tool: `pip install pb_tool` (any Python 3 environment works, QGIS is not needed to build the zip).
- `zip` or `7z` on the `PATH`. On Windows, install [7-Zip](https://www.7-zip.org/) and add `C:\Program Files\7-Zip` to the `PATH`.

### Build

From the root of the repository:

```
pb_tool validate
pb_tool zip -n
```

- `validate` checks `pb_tool.cfg` and that a zip program is found.
- `zip` first copies the plugin files into a build folder (`plugin_path` in `pb_tool.cfg`), then creates `geo_journey.zip` in the repository root.
- `-n` skips the documentation build (the Sphinx help in `help/` is not written yet).

The build folder must be **outside** any folder that QGIS loads plugins from (for example the folder set in `QGIS_PLUGINPATH`), otherwise QGIS will see the plugin twice. To use another folder without editing `pb_tool.cfg`: `pb_tool zip -n -p <folder>`.

### When adding files to the plugin

pb_tool only ships what is listed in `pb_tool.cfg`. A new Python file must be added to `python_files`, and a new folder to `extra_dirs`; otherwise it is silently left out of the zip and the installed plugin will fail.
