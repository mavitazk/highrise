# Units

The eleven furnished units are finished. The other homes stand empty and come from [a recipe](#the-quick-way-a-recipe). Every furnished unit has a folder in [Source/Units](../../Source/Units/) with its parts script, `stages.py` (what each step changes), `views.json` (camera spots) and `fbx`. Its settings are in `Source/Units/shared/<unit>.json`.

| Unit | Floors | Known from |
| --- | --- | --- |
| U02 | 47 to 52 | Photos, measured |
| U03 | 56 (5603) | Plan and video |
| U05 | 47 and 48 | Plan and video |
| U06 | 47 to 52 | Plan and video |
| L10 | 45 to 52 (really 4511, 4611 and 4710 to 5210) | Plan and video |
| L04 | 41 to 46 | Plan and two gallery photos |
| L01 | 41 to 52 | Plan and photos |
| L09 (09, and 08 on 47 to 52), L12, L06, L13 | 41 to 46 | Plan only |

**Windows differ per floor.** Three patterns, and a plan drawing shows only the lowest floor of its range. Compare a photo with the pattern of its own floor: explained here.

**Real numbers.** Which home each unit really is, on which floors, is in `Source/Units/homes/homes.json`, from the building's website. Check it with `python Source/Units/homes/check_homes.py`. The units that still have to move are in the plan.

**Guesses in every unit:** ceiling heights (living 305, bedrooms 274, closets and baths 257 cm), closet insides, switches, outlets, grilles, ceiling lights, and which side a cabinet pull is on. Guesses per unit are listed in the old notes.

## How a unit is changed
1. Compare with the references in `References/Units/<unit>`. Send the owner pictures afterwards; ask first only about what the plan leaves to the owner.
2. Change the parts script (`l12_models.py` and so on) and build: `bash Source/Units/shared/models.sh L12 Island2`. Give a changed part a **new name**; older versions keep the old one.
3. Import: `bash Source/Units/shared/run.sh L12 import.py "-Pick=Island2"`.
4. Add a stage to the unit's `stages.py`. It stops if anything outside the unit changes.
5. Preview without saving: `run.sh L12 capture.py "-Apply=L12:9 -Views=kit,isl"`.
6. Save as a draft: `run.sh L12 many.py "-Save=L12:9 -From=now -As=109"`.
7. Check and publish: see [Tools](tools.md).

| Script in `shared` | What it does |
| --- | --- |
| `snap.py -Tag=before`, then `compare.py L12 before after` | Records every piece, then shows what differs |
| `capture.py` | Pictures in play. `-Floor=42`, `-Hold=9`, `-Weather=overcast`, `-Lights=on`; `%uU05` in the view list goes on with another unit |
| `check.py -Tag=x` | Walks the routes, opens doors, counts Color, Plain and Hide |
| `dump_shapes.py`, then `fit.py L12` | Which furniture touches what, as a list and a top view |
| `shell.py` | Takes replaced pieces out of the old shell |
| `refs.py` | Does every version find its models, and what is unused |
| `theme.py`, `theme-light.json` | The two finish themes |

`U03/kit.py` holds the U02 parts as functions that take a wall, a position and a size; `shared/kitx.py` adds kitchens, closets and vanities. After a change to the kit run `kit.py -- check` (U02) and `L10/kitsame.py` (U03).

## Where units are
`Source/Units/homes/homes.json` is the one list of homes, floors and real numbers. Floor buttons, city height, light and photo names all follow it, in Play and in the app (`Apartment/Source/Highrise/HighriseHomes.cpp`). After a change:
1. `python Source/Units/homes/make_list.py` makes the short list that the apartment reads, `Apartment/Content/Data/homes.json`.
2. `python Source/Units/homes/check_homes.py` checks it.

Where a unit stands is read from the apartment: the spot where most of its pieces (by tag, such as `B_L10`) have their starting point. Move a unit as one block, with `Source/Units/homes/move.py`, and the rest follows. `capture.py` and `check.py` take their viewpoints and routes along. The plain blocks in the hallway of version 110 and older come from `Source/Units/homes/blocks.py`.

**One home at a time** (from 112). There is no hallway, and only the home you are in is shown (`ShowOnly` in `HighriseHomes.cpp`). Every piece of a home carries the tag `Home_<unit>`, its front door also `Entry_<unit>`, which keeps it shut. **Give every new piece its `Home_` tag,** or it shows in every home; `Source/Units/homes/one_home.py` does it for a whole apartment. Five plain boxes with the tag `Fill` stand around the home, so no daylight comes in from behind. Where the wall between two homes has a step, `except` in `homes.json` takes that corner out of the border (12 and 13).

**The panel** (from 112). `HighrisePanel.cpp` puts the floor map, the real number, the Weather row and High, Auto, Low into the control panel while playing. The map comes from `homes.json` too: every home in the building, lit when its model exists. A click uses the old, now hidden unit button of that home (`button` in `Source/Units/shared/<unit>.json`), which knows the spot just inside the front door. A new home needs such a spot as well. To test without a mouse: `Highrise.Map show 46`, `Highrise.Map click 4609`, `Highrise.Map say`.

## A new home from a plan file
Everything is in `Source/Units/layouts`. A plan file, such as `4704.json` or `L10.json`, holds the walls, openings, rooms with their ceilings, and which side of the tower the glass is on. The windows are not in it: they come from `homes/windows.json`.
1. `python Source/Units/layouts/plan.py 4704` checks the file and lists the windows it will get.
2. `blender -b --factory-startup -P Source/Units/layouts/build.py -- L10 46` builds the parts for floor 46 into `%TEMP%/highrise/layouts/L10`. Without a floor it takes the one in the file.
3. `... build.py -- 4704 sets` builds only the windows, one model for every different arrangement on its floors, and `python Source/Units/layouts/check_sets.py 4704` holds them against the list.
4. Only for a unit that exists already: `ue.sh Source/Units/layouts/measure.py "-Home=L10" now` measures the approved one, and `python Source/Units/layouts/compare.py L10` lays the two over each other, seen from inside every room (about a minute).

Then into the apartment:
1. **In the plan file:** `parts` (kitchen, baths, closets, trim, fittings: one model per name, from the kit), `placed` (shared models, barn door, ceiling lamps, strips, mirror light, the plane that dims the view), `views` (test pictures) and `walk` (paths through every door).
2. **Missing door sizes:** `Plan.missing()` in `plan.py` lists them. Write that to a file and run `doors/door_models.py` with `DOORPLAN=<file>`.
3. **In the lists:** a model in `homes/homes.json` with `button`, `spot` and `"windows": "all"`, a place in `ORDER` in `make_list.py`, then `make_list.py` and `check_homes.py`. Rooms in `Apartment/Content/Data/light.json` (`UNITS`, and `CLEAN` for north and west), with `since` = the number of the draft.
4. `ue.sh .../layouts/place.py "-Home=4704 -Save=114" now` imports everything and saves the draft. It stops when any other piece changed.
5. `ue.sh .../layouts/visit.py "-Home=4704 -Doors=1 -Walk=1" 114` goes there through the map, checks every floor, door and path. `-Pics=living,bath -Floors=52 -Lamps=off` takes pictures. At most six pictures a run, then it stays under a minute.

Good to know: the light per room only works on 21 December from 14.00 to 14.30, so test pictures at other hours look orange or blue. Lamps only burn in homes that `BP_LightCuller` knows; the code adds every home of the list by itself. Windows that belong to some floors carry a tag such as `Floors_47_49`.

`shift` in the file is how far the home stands from the counted strips, because our tower is 185 cm wider than the real one.

### The quick way: a recipe
Since batch 1 nobody writes a plan file by hand. `recipes.py` holds one short function per layout and writes the plan file: walls, doors, rooms, kitchen, baths, closets, lamps and test pictures. `home.py` has the building blocks and places switches, sockets, baseboards and room light by itself. All in `Source/Units/layouts`:

| Step | Command | What it says when all is well |
| --- | --- | --- |
| Where along the glass | `fit.py`: `fit(side, floor, [panels from the drawing], place)` | an error of a few cm |
| Plan file | `python recipes.py 5601` | `fine`; otherwise which door, room or cabinet runs into what |
| Look at it | `python look.py 5601` | a drawing, `%LOCALAPPDATA%/Temp/highrise/layouts/look.png` |
| Lists | `python register.py <draft> 5601`, `../homes/make_list.py`, `../homes/check_homes.py` | `PASS` |
| Models | `bash make.sh 5601` | `all homes finished`. `NOT FINISHED` names a home whose build stopped |
| Windows | `python check_sets.py 5601` | `fine`, a few cm at most |
| Into the draft | `ue.sh .../place.py "-Home=5601 -Save=116 -Again=1 -Clear=1" 116` | `others exactly as before` |
| Visit | `ue.sh .../visit.py "-Home=5601 -Doors=1 -Walk=1 -Pics=kitchen,bath -Floors=56,57" 116` | `ALL RIGHT` |
| Daylight leaks | `visit.py` with `-Lamps=off -Pics=closet,laundry,powder,den` | closed rooms are black, without a light line along the skirting |
| One sheet | `python sheet.py out.jpg 5 400 5601-56-kitchen ...` | |

- **Error grows along the wall in `fit`:** the scale of the drawing is off. Windows stand 183 or 366 cm apart.
- **Corner homes** have two sides in the recipe, with a corner post on both (`corner`), and the ledge of the avenue side cut short (`trim`). A room gets the light of the glass it has itself, and a main bath with a window gets daylight. A counter that runs up to the glass needs `glassend`: it closes the gap and leaves out the ledge there.
- **Party walls** end at -11 or further out, inside walls at -4. Only the first ends a row of windows.
- **Parts for floors 53 to 57** (`shared/kitx.py`, `shared/premium.py`): island with cooktop and hood, wide fridge, double oven, wine fridge, open shelves, mixed vanity.
- **Levels:** homes from different floors stand on levels of their own, 30 m apart (`register.py`). Two homes on one level may not overlap. An L-shaped home can leave its empty corner to a neighbour with `h.hole` (4102 and 4103).
- **All homes at once:** `bash all.sh` runs every recipe and prints only what is not fine; `make.sh` with all 33 takes about 40 seconds. `4704.json` was typed by hand and has no recipe.
- **Utility doors** (`h.util`): the framed inside door with a lever, shut for good. It keeps strips, switches and outlets off by itself. In a closet it becomes a flush panel.
- **Doors** turn the short way by themselves. Bedrooms and dens start open, baths and closets shut. The two leaves of a double door carry the same tag `Pair_<name>` and move together (`MovePairs` in `HighriseHomes.cpp`).
- **Kitchen beside a window:** the cabinets stop at the front of the window ledge and the ledge runs on uncut to the kitchen wall; only the counter's edge hangs 1.5 cm over it (`sillend`; the owner's penthouse photo, 2026-12-25). `python sills.py` checks that nothing in any home runs into a ledge.
- **Rooms that stop short of a wall** (1 to 4 cm) are stretched to touch it (`reach`), otherwise they get no baseboard there.
- **All floors, few pictures:** `visit.py` with `-PicFloors=48` rides through every floor and photographs only that one.

### Ceiling lamps
`lamps()` in `home.py` places them the way the videos show (4103, 4105, 4111, 4703, 5203, 5407, 5502 to 5505, 5601, 5604, 5606, 5608, 5703):

| Room | Lamps |
| --- | --- |
| Kitchen | Four, around the island. `h.kitlamps` sets another number |
| Living room | One to three, by its size. `h.livlamps` |
| Bedroom with a window | None |
| Den, bedroom without a window | One |
| Bath | Two, one of them in the fan. Shower: one. Powder room: the one in the fan |
| Hall | One for about every 3 square metres |
| Closet | One, a long one two |

Sprinklers and smoke detectors keep clear of them. The furnished homes lost their bedroom lamps in 118; U02 was approved from photos and stays as it is.

## Windows per floor
A piece with a tag such as `Floors_47_49` only shows on those floors (`ShowOnly` in `HighriseHomes.cpp`); without the tag it shows on all. Everything for the furnished units is in `Source/Units/windows`:
- `sets.py` works out from `homes/windows.json` which windows a unit needs on each floor, and prints where the windows we have differ from the list. The unit keeps its own panel width and its place along the side.
- `draw.py` draws all sets with the furniture in front, into `Docs/Sheets/Units/window-sets`.
- `models.py` (Blender) makes the sets, with a concrete pier outside behind every panel.
- `place.py` (Unreal) makes a draft: it tags the approved windows and shell, and adds the sets and a copy of the shell without piers (`..._NoPiers`). The approved pieces are never changed.
- `ride.py` (Unreal) rides units through all their floors in Play and checks each one. `-Pics=glass` photographs every stretch of windows.

**After a change to a shell,** make its `_NoPiers` copy again with `place.py`, otherwise the other floors keep the old one. Outside Play all sets of a unit stand in the same place at once; that is normal.

## Decided
- **Themes:** even floors have the dark cabinets and light floor of U02, odd floors light cabinets and a dark floor. Closets are dark everywhere. The script switches the shared materials `S_U02_Cabinet`, `S_U02_Cabinet2` and `S_U02_Floor` by floor.
- U02's room decor stays out of the other units.
- **Furniture moved by hand stays.** The saved apartment is the truth: take a `snap.py` record first, and never place furniture from a script again.

- **Doors** (from 109) follow the photos `IMG_8879` to `8890` in `References/Home`: flush with the casing on the side they open to, hidden hinges, a black seal and a strike plate. They hang on that outer corner, so they never cut through the frame. `Source/Units/doors`: `openings.json` (measured openings), `openings.py` (makes `plan.json`), `door_models.py` (Blender), `doors.py` (hangs them), `check_doors.py` (swings every door and lists what it touches). Each door has its own `..._Stop...` piece for the far half of the frame: move it with the door.
- **Closet doors** (from 113) follow the photos `IMG_8700` and `8670`. `closets.json` (sizes and places), `closet_models.py` (Blender), `closets.py` (hangs them). A folding half is two panels: A turns around its front corner at the jamb, B hangs on `PivotB` at the back edge of A and folds back twice as far. Its `..._Seal` piece stays put: move it with the door. Never scale a folding door to make it fit, make a new size.
- **Front doors** (tag `Entry_`) stay shut and do not react to E: `HighriseHomes.cpp` turns their tick off once they stand still.

## Look at these before publishing
Nothing fills a sink basin, and the stone lip is 2 cm. Faucets, drains and mirrors line up. Counters reach the wall (`L10/slabtest.py`). Barn doors have a track. The wall above the entry door is flat. Narrow "doors" on a plan may be mechanical panels. Chairs reach the desk without touching. Book spines face the room: on both shelf models they are on the side of the green arrow (Y).

## Traps
- **Lost lamp shadows.** Setting the model or collision again on a piece that does not change can cost U02 its small lamp shadows after a save, with no error. Leave such pieces alone, and compare pictures of the saved version, not of a preview. The [full story](../lamp-shadows.md).
- **Shared pieces.** Door frames and mirror strips are one model for all lower or all upper units. Cover them, do not edit them.
- Changing a door's model or turn rebuilds the door. Look the leaf up again for every step.
- Lights are attached to their lamp or trim: move the lamp, not the light.
- `LightDimmer` resets lamps while playing. Dim a lamp through its colour.
- A light can shine through a wall. Look at walls next to small lit rooms.
- A window that moves may show an old concrete column outside.
- The kitchen strip light in U02 must stay on its own lighting channel.
- Meshes get one material per object. New solid pieces with openings need complex collision.
- `Door_Bath` style names are used in L01, L10, U05, U06; `Door1` style in L04, L06, L09, L12, L13.
