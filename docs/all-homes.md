# Floors 41 to 57

Every home on these floors is in, except two on floor 57 whose drawings are missing: 182 homes from 44 layouts. The first [eleven layouts](all-units.md) are furnished. The other 33 are empty, with finished kitchens, baths, closets and lamps.

<img src="../media/home_kitchen.jpg" width="100%" alt="Corner kitchen on floor 53">

## From drawing to home

1. **Recipe.** One short function per layout in [`recipes.py`](../Source/Units/layouts/recipes.py) names the walls, doors, rooms, kitchen, baths and closets. [`home.py`](../Source/Units/layouts/home.py) adds what follows from them: switches, outlets, baseboards, ceiling lamps, sprinklers and the light of each room. It reports a door that hits a cabinet, or two pieces in the same place.
2. **Models.** Blender builds the parts of a home from a shared kit. All 33 layouts take under a minute.
3. **Windows.** The pattern of glass and panels shifts from floor to floor. A list of every panel on every side of the tower decides which windows a home has on which floor.
4. **Into Unreal.** One script places every home, and stops if anything else in the building changed.
5. **A visit.** Another script goes to each home through the map, rides through its floors, opens and shuts every door, and walks through every doorway at the width of a person.

## What differs

| Floors | Kitchens and finishes |
|---|---|
| 41 to 52 | Compact kitchens, most with an island, a gas range and one oven |
| 53 to 57 | Larger homes. Island with cooktop and hood, wide fridge, double oven, wine fridge, open shelves |
| Even floors | Dark cabinets, light floor |
| Odd floors | Light cabinets, dark floor |

## Details that took a few tries

- **Doors** turn the short way, double doors move as a pair, and bedrooms start open.
- **Ceiling lamps** follow how such homes are really lit: four around the kitchen island, a few in the living room, none in a bedroom, two in a bath with one of them in the fan.
- **Kitchens beside a window** stop where the window sill begins, and the sill runs on behind them to the wall.
- **Light per room.** A room facing north, a sunny corner and a hall without windows each get their own brightness and white balance, as an eye would adjust.
- **One home at a time.** Only the home you are in is shown, which keeps the frame rate high and lets every home stand in its real place on the floor.
