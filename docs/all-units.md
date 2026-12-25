# The first eleven layouts

These eleven layouts are the furnished homes. All have the parts, finishes and furniture of [Unit 02](unit-02-detail.md). Scripts are in [`Source/Units`](../Source/Units), one folder per unit; how to change one is in the [units guide](guides/units.md). The other 33 layouts are in [Floors 41 to 57](all-homes.md).

<table>
  <tr>
    <td width="50%"><img src="../media/unit01_light.jpg" width="100%" alt="Living room of Unit 01 with a dark floor"><br>Unit 01 on floor 45, light theme</td>
    <td width="50%"><img src="../media/unit12_dark.jpg" width="100%" alt="Living room of Unit 12 with dark cabinets and a light floor"><br>Unit 12 on floor 44, dark theme</td>
  </tr>
</table>

Status, 24 December 2026: finished.

| Unit | Floors | Known from |
|---|---|---|
| 02 | 47 to 52 | Photos, measured |
| 03, 05, 06 (upper) | 47 to 52 | Plan and video |
| 10 | 41 to 46, and on 47 to 52 | Plan and video |
| 04 | 41 to 46 | Plan and two photos |
| 01 | 41 to 46 | Plan and photos |
| 09 (08 on the upper floors), 12, 13, 06 (lower) | 41 to 46 | Plan only |

## How it works

- **One kit of parts.** Cabinets, counters, vanities, showers, closets and windows are functions that take a wall, a position and a size ([`kit.py`](../Source/Units/U03/kit.py), [`kitx.py`](../Source/Units/shared/kitx.py)). A unit is a list of where they go.
- **One set of scripts.** Everything about a unit is in its settings file, such as [`L12.json`](../Source/Units/shared/L12.json).
- **Two themes.** Even floors have dark cabinets and a light floor, odd floors pale cabinets and a dark floor. The same unit changes as you step up or down a floor.
- **A save cannot spill over.** Every stage compares all pieces in the building before and after, and stops if anything outside its unit changed.

## Known gaps

- Windows of the units known only from the plan are not measured. In Unit 01 the plan turned out to be wrong.
- Ceiling heights, closet insides, switches and outlets are best guesses.
- Not measured: frame rate inside these eight units.
