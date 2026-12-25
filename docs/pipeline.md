# Pipeline notes

How Seattle Highrise was put together, and what was learned along the way. Coordinates are Blender metres unless noted; Unreal uses centimetres.

## 1. Walls from lists, not from plan tracing

Tracing the floor-plan artwork produced jamb bumps, slivers, tilted walls and walls running past corners. Every unit is instead described as a list of straight wall segments:

- Interior walls are about 5" (0.13 m); party and exterior walls use measured thicknesses.
- Everything snaps to 0°/90° and a 1 cm grid.
- At L-corners each wall is extended to the other wall's outer face (`build_unit.fix_corners()`).
- Door openings are cut at standard sizes as each wall is built. Every barn door, slider and bifold is modelled explicitly.
- Boxes can carry several z-ranges, which gives sills and headers: `("name","box",(x0,y0,x1,y1),[(z0,z1),...])`.
- Each list is checked by drawing the boxes over the plan, top-down, before anything is built.

Plans carry no dimensions, so scale is fitted per unit from the 36" door openings and anchored to the building glass or a neighbouring unit's wall.

Standards: entry doors 36" × 96"; interior doors 36" × 92"; small closets 30"; accordion closets 72"; barn doors a 38" slab over a 36" opening. Ceilings are 10 ft; floor-to-floor is 3.35 m. Window sills sit 22" off the floor.

## 2. Blender

- Reusable helpers (box builders, materials) live in a text block (`apt_helpers`) that each script runs first.
- Party walls between two units are built as the new unit's half only, 5 mm proud of the neighbour, so the meshes can move independently without z-fighting.
- Wall tops and bottoms are kept (closed solids); open-topped walls let sunlight leak in where the ceiling stops short. A roof slab over each floor plate stops the remaining leaks.
- Never run *Limited Dissolve* on walls: it creates room-spanning triangles that flicker.
- Shared fixture meshes (showers, vanities, toilets) are reused as linked duplicates and placed with a frame transform per room, rather than modelled again.
- Light-leak check: slice the plate at a few heights, rasterise the cut at 1 cm, and flood-fill the free space; if the corridor connects to the outside, there's a gap.

## 3. Blender → Unreal

- Coordinates: UE = (x·100, −y·100, z·100 + 31).
- Each push is a new versioned FBX (`…_vN`). Unreal's importer can't overwrite, so: import the new version, copy the material slots from the previous one, swap the mesh on the existing actor, set collision, save.
- Shell collision is "complex as simple". After importing anything else, clear the auto-generated convex hull: one hull around a mirror strip once swallowed the player start.
- Check the bounds after every import; one export arrived at 1/100 scale.
- The city is two Nanite meshes with no collision.

## 4. Driving Unreal through MCP

- Batch work goes through one script call that chains tool calls. Keep each call under about a minute; a call that times out keeps running in the editor, so count results before retrying.
- `set_actor_transform` zeroes anything you leave out: read the full transform, change it, write it back.
- Blueprint graphs can be read and written as a small S-expression language, or edited node by node (create, connect, break, set pin value, compile). Writing into an empty function graph is safer than merging into a busy event.
- Watch for name clashes: a widget function called `UpdateSun` resolved to the Sun & Sky actor's own function of that name.
- Moving assets leaves redirectors, and referencers on disk keep the old path until they're re-saved. Mark each referencer dirty (a no-op property write), save, then delete the redirectors once nothing references them.
- Viewport captures during Play can be decoded and inspected, which is how most visual checks were done.

## 5. Lighting

- Sun & Sky at Seattle's latitude and longitude. Golden hour in late October is around 5:15 pm.
- A small Blueprint computes "night" from the sun's height and uses it to: blend a second, higher-priority post-process volume (warmer white balance), switch the interior lights on at dusk, and light the city's windows.
- Post-process white balance below 6500 K makes daylight read blue; 6500 K is neutral.
- Lights are set per category by tag (cans 800 lm at 2700 K, lamps 300–450 lm, under-cabinet strips about 650 lm/m). Strip and mirror lights use Nits so output scales with size: lumens ≈ π × nits × area.
- Lights inside an opaque shade need the shade's shadow casting turned off; emissive globes need an emissive strength around 10 to read as lit under auto-exposure.

## 6. The city

- Building footprints and heights from OpenStreetMap via Blosm: every building within about 1.5 km, and beyond that, out to 5 miles, only buildings at least 25 m or 7 floors tall.
- Large Overpass queries run on a background thread, falling back across public endpoints.
- A few buildings needed OSM tag fixes (building parts missing `min_height`); tower heights were checked against published values.
- SRTM terrain is clamped at sea level, or Puget Sound renders as a trench. Water is picked out in the ground material by height.

## 7. Furniture

- `catalog.csv` is the master list; `fbuild.py` has one builder per item type and produces `Furniture.blend`.
- Builder conventions: inches, origin at the floor centre, width on X, front facing −Y.
- Better likeness came from rebuilding items from product photos (front, side and three-quarter), scaled to the listed width and height. Upholstered pieces use lofted subdivision cages.
- Furniture has no collision, and the colour toggle drives a single material parameter collection value that lerps every furniture material to plain white.
