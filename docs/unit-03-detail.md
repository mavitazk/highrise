# Unit 03 in detail

Unit 03 (floors 47 to 52) has been rebuilt to the same standard as [Unit 02](unit-02-detail.md), reusing its parts instead of modelling them again. [Unit 10](unit-10-detail.md) and [the other eight](all-units.md) followed. Scripts are in [`Source/Units/U03`](../Source/Units/U03).

Status, 22 December 2026: finished as map version 17. It now lives in the one current apartment with all other units.

## What was done

| Map version | Work |
|---|---|
| 10 | Windows, deep ledge, lowered ceilings, doors |
| 11 | Kitchen, island, built-in shelf |
| 12 | Bathrooms, powder room, laundry |
| 13 | Baseboards, closets |
| 14 | Lights, brightness per room, small fittings |
| 15 | Fixes: tub faucet centred, barn door track, flat wall above the entry door |
| 16 | Unit 02's updated furniture, with its lamp lights |
| 17 | Fix: the cabinet body no longer fills the kitchen sink |

## How it works

1. **Parts.** `kit.py` holds Unit 02's fitted parts as functions. Its `check` mode rebuilds Unit 02's vanities, shower and cabinets and compares them corner for corner.
2. **Layout.** `u03_models.py` places those parts on Unit 03's walls. Sizes that could not be confirmed are marked GUESS.
3. **Stages.** `stages.py` applies one stage at a time to the newest map and saves a new one, so every earlier version stays as an undo.
4. **Checks.** Each full check compares Unit 02 in play and in six fixed pictures with version 9, then tests walking routes, doors, the control panel and frame rate.

Results on version 16: Unit 02 matched version 9 on 7,825 values and in all six pictures. Frame rate at 3840 x 1600 on an RTX 4090 was about 120 FPS from the start view and 125 FPS inside Unit 03. Version 17 changed one cabinet and had only the picture check.

## Lessons

- Rewriting pieces that do not need to change can cost another unit its lamp shadows after a save, with no error. See [lamp-shadows.md](lamp-shadows.md).
- Test the saved map. The same change looked right in a preview.
- A cabinet built as a solid block fills the sink above it. Leave the body open under a basin, and look down into it.
- Updated furniture is often bigger than the piece it replaces. Seven pieces moved or turned slightly to clear walls, doors and each other.
- Tools that default to an old map can silently drop newer work. Scripts now ask for the version by name.

## For the next unit

See the [units guide](guides/units.md).

## Known gaps

- Sizes marked GUESS in `u03_models.py`.
- Bathroom walls and shower tile look warmer than in the reference. They reuse Unit 02's settings.
- Unit 02's room decor was left out on purpose.
- The patchy bathroom mirrors were fixed later, see [Furniture, light and pictures](realism.md).
