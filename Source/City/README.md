# City scripts

Scripts behind the city, water, sky and weather outside the windows. How to use them: [City guide](../../docs/guides/city.md).

| File | What it does |
| --- | --- |
| `dump.py`, `osm.py`, `streets.py` | Read the old city meshes and the saved OpenStreetMap data, and find the streets |
| `shore.py`, `shoremap.py` | The seawall, pier decks and island edges, and a map of them from above |
| `city.py`, `heroes.py`, `tops.py` | Every building; hand-shaped towers, piers and ships; roofs and rooftop equipment |
| `bake.py` | Ground maps (paving, street light, trees, traffic direction) and the trees |
| `fbx.py`, `fbxterrain.py`, `rebuild.sh` | Export through Blender, one process per mesh |
| `shaders/`, `import.py` | The materials as short HLSL files, and the import into Unreal |
| `sky/`, `water/`, `clouds/` | Clear-weather clouds, the water and far mountains, and the low clouds |
| `swaps.py`, `save.py`, `stage*.json` | Apply one stage and save it as a draft |
| `capture.py`, `views.json`, `try.sh`, `look.sh`, `sheet.py`, `panel.py` | Pictures from fixed views, and of the control panel |
| `movie.py`, `shots.json`, `flycheck.py`, `clip.sh`, `loop.py` | Camera moves and time-lapses, and MP4 and WebP output |

They need the private Unreal project and map data on the build machine, and will not run from a fresh clone.
