# Light, mirrors and the picture button

**There is one version of the light,** from 117 on: the compiled `Apartment/Source/Highrise/HighriseLight.cpp`. Play and the app both use it (sun, weather, brightness and colour per room, dusk, floor finishes). Change it there, and only there.

The older Python light, `Apartment/Content/Python/u02_daylight.py`, still runs in versions before 117 in History, which were made with it. From 117 on that file only starts the picture button (`u02_photo.py`, `u02_photo_mix.py`). `Highrise.Light 0` in the console before Play brings the Python light back, to compare; `Highrise.Weather 0` to `3` sets the weather.

**All numbers are in one file, `Apartment/Content/Data/light.json`.** Changing a number needs no building, only a new app. After a change in how the light works, compile (`Source/Tools/unreal/compile.sh`).

## Brightness
- U02's living room is approved: do not change it. Rooms are looked up by place inside the unit; the fixed look is for 21 December, 14:00 to 14:30. In U02 on its lower floors it is only on in the bedroom, closet and baths (`low_floor_rooms`): the living room there keeps the brighter light the owner likes.
- A room of another unit: change its entry under `UNITS` in `light.json`. Rooms are measured from the starting point of the unit's model, so they stay right when a unit moves.
- Which unit is where, its floors and its number are not in `light.json` but in the list of homes, see [Units](units.md#where-units-are).
- A tinted plane, `View_Shade_...`, stands outside each unit's glass so the view does not wash out (`shades` in the unit's settings).
- By day with the lamps off `CLEAN` in `light.json` applies. See Blue rooms:
  - rooms that only see blue sky get less blue; in a corner home with sun that goes per room (`side`)
  - `white` 0 means every room keeps its own white
  - `ev` gives rooms far from the glass a longer exposure: kitchens and entry halls
  - `lamps_on` takes a smaller part of the blue away while the lamps are on. Only the new shaded homes have it; the furnished units and 4704 keep their approved light
- **For the numbered homes nothing of this is typed by hand.** The rules are in `Source/Units/layouts/home.py` (`lightrooms`, `cleanlook`). After changing a rule, `python Source/Units/layouts/relight.py` works out the light of all of them again in a few seconds and stops if anything else would change. 4704 is the exception: its numbers are typed.
- In cloudy daylight U02's bedroom and office have neutral walls and a calmer view (`SOFT_`).
- **Versions:** features are switched on by version number (`version()` and the `..._FROM` numbers). The current apartment always has everything; older ones in History get what they had. There is no upper limit any more.
- Copy the file before changing it, and compare U02, U03 and L10 afterwards.

## Mirrors and flicker
| Fault | Fix |
| --- | --- |
| White or blue mirrors in rain | `r.Lumen.HeightFog 0` |
| Blotchy walls in mirrors | Finer stored light (`r.LumenScene.Radiosity...`) |
| Black strips and walls | Large models split or given more room for light (`Source/Units/mirrors`) |
| Smear when turning, slow eye | Motion blur off, faster adjustment; saved in the apartment |
| Round glow that jumps in the windows at night | The long, thin strips under the kitchen cabinets: `affect_reflection` off on every `..._UnderCab_...` light (from 109) |
| Dotted lines beside window posts | `r.Shadow.Virtual.ScreenRayLength .004` |
| Red message "always resident memory exceeds 20%" | `r.RayTracing.ResidentGeometryMemoryPoolSizeInMB 1024` |

- These settings are in the project, `Apartment/Config/DefaultEngine.ini`, for Play and the app alike. Older versions in History now use them too. Ask the owner before changing them.
- **U02's shell keeps its original model.** The copy with more room for light makes the living room 4% brighter. A thin skin, `Unit_U02_BedWallSkin`, covers the one wall that went black in the mirror.
- Known: a small dark spot at the top of U02's bedroom mirror.

## Picture button
**P** or **Take picture**. The screen stands still for about a minute, two with lamps on. The file goes to `Pictures/Highrise`, 3840 wide, named with unit, date, hour and weather.
- The rooms come from an exactly calculated picture with the live picture's colour; sky, clouds and everything outside come from the live one.
- It needs the PC's Python and `Source/Tools/python-libs`. If that folder moves, change `LIBS` in `u02_photo.py`.
- Never pause the game meanwhile, and keep `r.RayTracing.Nanite.Update 0`.
- Test: `Source/Tools/photo/try_photo.py`.
