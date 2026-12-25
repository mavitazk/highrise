# Unit 02 in detail

Unit 02 was rebuilt closely from photos and product dimensions, and set the standard for the rest. [Unit 03](unit-03-detail.md) and [Unit 10](unit-10-detail.md) and the other eight layouts have since been built to the same standard: see [All eleven units](all-units.md). This page covers what was done and how; the scripts are in [`Source/Units/U02`](../Source/Units/U02).

<table>
  <tr>
    <td width="50%"><img src="../media/u02_detail_living.jpg" width="400" alt="Living room"><br>Living room, 2 pm in December</td>
    <td width="50%"><img src="../media/u02_detail_kitchen_night.jpg" width="400" alt="Kitchen in the evening"><br>Kitchen, 5 pm with the lights on</td>
  </tr>
  <tr>
    <td width="50%"><img src="../media/u02_detail_bedroom.jpg" width="400" alt="Bedroom"><br>Bedroom</td>
    <td width="50%"><img src="../media/u02_detail_office.jpg" width="400" alt="Office"><br>Office</td>
  </tr>
</table>

Status, 22 December 2026: modelling phase finished as map version 9. It now lives in the one current apartment with all other units. Furniture, mirrors and fabrics were improved afterwards: see [Furniture, light and pictures](realism.md). The pictures above show the current state.

## What was done

| Stage | Map version | Work |
|---|---|---|
| A | 1 | Window wall rebuilt from matched photo views: frames, sashes, panels, blinds. Sun position checked against a solar model |
| B, C | 1 | Living and dining furniture, floor, paint, kitchen finishes, glazing |
| F | 2, 3 | Exterior: far shore, mountains, building tones, clouds, clearer glass |
| D (part) | 3 | Overcast weather, switched with O in the editor |
| G | 4 | Every other room: window ledge, bedroom, closet, bathrooms, office, hall |
| H, I | 5, 6 | Second modelling pass on chairs, stools, lamps and appliances from product details |
| J | 7 | Room details, simulated fabrics, ceiling lights, sinks |
| K | 8 | Fixes: bed and shelving, table lamps, kitchen overlaps, light leaks |
| L | 9 | Fixes: kitchen ceiling, cabinet depth, white trim on putty walls, toilets, pampas grass, felt basket, softer lamp |

Frame rate from the start view at 3840 x 1600 on an RTX 4090: 119 FPS (8.38 ms median, 11.19 ms slowest). Walking frame rate has not been measured.

## How it works

1. **Models.** `b_build.py`, `g_rooms.py`, `g_furn.py` and `h_` to `l_models.py` build each piece in headless Blender, in inches or Unreal centimetres. Later files extend the earlier ones. Fabrics on the bed and sofa are simulated.
2. **Shell.** `build_*_shell*.py` makes a new version of the walls and ceiling from the previous one inside Unreal.
3. **Import.** `b_import.py` imports meshes and builds materials from `study-materials.json`; `g_post.py` puts materials on and sets collision.
4. **Placement.** Each stage has a `*_swaps.json` that says which mesh, material or lamp changes on which existing actor. `study_swaps.py` applies it, so furniture keeps its ID, position and colour modes.
5. **Preview and save.** `study_capture.py` takes fixed views without saving. `study_save.py` saves the result as a new map, never over an old one.
6. **Checks.** Play, walking routes through every room, collision and frame rate, each compared with the version before.

The scripts of the finished stages (shells, swaps, checks) were retired on 24 December 2026; they are in the history of this repo, under `unit02/`. The model scripts are still in use.

## Lessons

- An open editor locks asset files it has loaded, and saves over them fail without an error. New names for changed meshes avoid it.
- Match a camera to each photo first, then compare in fixed views. Most errors were proportion, not material.
- Perforated lamp shades throw hard dotted shadows. Make the shade its own piece without a shadow and give the light a larger source.
- Two surfaces in the same plane can flicker. New door frames sit 3 mm proud of the building's shared ones.
- Light through a wall usually has one lamp behind it. Lighting channels fix one piece without touching the room.

## Known gaps and next steps

- The view outside is now done: see [the view outside](exterior.md).
- Not done: glare on screens.
- The main bathroom vanity is a guess.
- Not measured: frame rate while walking, in the bedroom with lamps on, or in overcast on recent versions. No packaged build of this version.

## Not in this repo

Reference photos, product images, textures cropped from photos, comparison sheets and the Unreal project stay private on the build machine. The scripts keep their original paths and need those files, so they are a record and a backup, not something to run from a fresh clone.
