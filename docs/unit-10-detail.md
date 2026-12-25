# Unit 10 in detail

Unit 10 (floors 41 to 46, and the same model on 47 to 52) has been rebuilt to the standard of [Unit 02](unit-02-detail.md) and [Unit 03](unit-03-detail.md), from the same parts. [The other eight](all-units.md) followed. Scripts are in [`Source/Units/L10`](../Source/Units/L10).

Status, 22 December 2026: finished as map version 28. It now lives in the one current apartment with all other units.

## What was done

| Map version | Work |
|---|---|
| 18 | Windows, ledge, lowered ceilings, doors, barn track, floor and wall colors |
| 19 | Kitchen and island |
| 20 | Bathroom, laundry |
| 21 | Baseboards, closets |
| 22 | Lights, brightness per room, small fittings |
| 23 | Bathroom sinks in all three units: a thin stone lip, then white porcelain |
| 24 | Bathroom counter whole and up to the wall; towel hook reshaped in all three units |
| 25 | Unit 02's updated furniture, with its lamp lights |
| 26 | Blank wall beside the bedroom barn door; the shelf under the desk is its own piece in all three units |
| 27 | Furniture arranged by hand; the bedroom floor vase is its own piece in all three units |
| 28 | Accurate desk and desk chair in all three units; four small moves to clear walls and the chair |

## How it was measured

There was a floor plan and a video, no photos. Sizes come from the plan, and style and finishes from the video. The camera was solved for 12 frames, so model and video could be compared from the same spot. The desk legs in version 28 were measured the same way from one photo, using the corners of the desktop. The desk chair was traced from the maker's side and rear pictures.

## Results

- Frame rate at 3840 x 1600 on version 22: about 119 FPS from the start view and 128 inside Unit 10; about 123 inside Unit 10 with furniture, on version 25. Not measured since.
- Walking and doors in Unit 10 were tested up to version 22, not after the furniture went in.
- Version 28 matches version 27 in the test pictures of Units 02 and 03, except around the new desk and chair.

## Known gaps

- Sizes marked GUESS in `l10_models.py`, and the desk's underside and the parts under the chair seat in `office.py`.
- Shower tile follows Unit 03, not the larger plain tiles in the video.
- The patchy bathroom mirrors were fixed later, see [Furniture, light and pictures](realism.md).
- Unit 02's desk shelf still stands in its first place; in Units 03 and 10 it is beside the desk leg.
