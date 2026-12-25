# City, water, sky and weather

Everything outside the glass is in [Source/City](../../Source/City/), in Unreal in `/Game/U02Study/Ext`. Its materials and models are shared: editing one changes every version at once, without a save. Sheets: Docs/Sheets/City and Sky, water, picture.

## Building it
In Git Bash, from `Source/City`, with `PYTHONPATH` set to `Source/Tools/python-libs`.
1. Data: `dump.py`, `osm.py`, `streets.py`, then `shore.py`.
2. Shapes: `python city.py main`, `python city.py low NE` (NW, SE, SW), `heroes.py`, `bake.py`, then `tops.py` for the roofs.
3. Files for Unreal: `bash rebuild.sh CityT Extras Trees_Near Trees_Far Low_NE Low_NW Low_SE Low_SW`. The ground has its own `fbxterrain.py`.
4. Import: `bash run.sh now import.py "-All"`, or `"-MatsOnly -Mat=city"`, or `"-Pick=xt_CityT -MeshOnly"`.
5. Preview: `X=1 bash try.sh out "@U02,f52,h16.75,wclear,loff,=a,side"`. Spots are in `views.json`.
6. Save a draft: `bash run.sh now save.py "-Swaps=stageX.json -As=v109"`. It stops if anything but the named city pieces changes.

Then check and publish: see [Tools](tools.md). Look from U02, U03 and L10, from low and high floors: L10 looks the other way.

| Subject | Where |
| --- | --- |
| Clear-weather clouds | `sky/sky_ue.py`, material `MI_U02_CloudClear2` |
| Overcast clouds | `OVERCAST2` in `Apartment/Content/Data/light.json` |
| Low clouds | `shaders/cloud.hlsl`, `clouds/unreal/import.py`, box `City_LowCloud` |
| Water and mountains | `water/make.py`, `water2.json`: `M_Ext_Water2`, `M_Ext_Far2` |
| Rain, wet roofs and streets | `Wet` in `MPC_Ext`, `shaders/shade.hlsl`. Its resting value stays 0 |
| Weather buttons | `WEATHERS` in `light.json`, `WeatherRow` in `u02_daylight.py` |
| Clips | `shots.json`, `flycheck.py`, `movie.py`, `loop.py`, `clip.sh`. A shot with `"unit": "5307"` films in that home, with places counted from its corner. Finished ones are in Docs/Clips |
| Pictures of the homes for the GitHub page | `page.py`, list in `page.json`; one Play for all of them |

## Traps
- The city moves with the floor buttons, and its material works from its position. `City_LowCloud` hangs on `City_SpaceNeedle` and has no City tag, or the floor buttons would drag it off the building.
- The weather runs only in the editor's Play, not in a separate game window.
- The movie camera has no edge smoothing of its own, which makes grass and edges look crisp; `movie.py` switches it on. It also places the sun exactly for every frame (otherwise the light jumps back and forth), and Unreal caps its pictures at 2048 wide.
- In movies change the camera's values directly (`cc.fov_angle=`), or the room loses its bounced light.
- Unreal repaints fully transparent pixels in PNGs: ground alpha never goes below 2.
- After a big change of hour take one throwaway picture first.
- Bright streets light the buildings. Night white balance turns warm white into white, so city lights use saturated gold.
- The slats on the JPMorganChase crown are wide on purpose: real ones shimmer.
- **Known:** U02's window sits about 8 m too low against the city; the owner decided to leave it. Low clouds do not dim the rooms and do not show in mirrors. Roof equipment on 118 other towers is a guess.
- `clouds/README.md` describes the browser trial the low clouds came from.

More detail: old city notes.
