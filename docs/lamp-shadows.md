# Lost lamp shadows (v16, 2026-12-22)

**In short:** after a save, U02's test pictures lost every small lamp shadow, although nothing in U02 had changed. The trigger was rewriting U03 pieces that did not need it. Leave unchanged pieces alone, and compare the U02 pictures after every save.

## What it looked like
In `reviews/U02-same`, on the first save of v16:
- No shadow under the bathroom vanity, door handles or towel. The bedroom lamp spilled across the bed. Walls lost their fine grain.
- Bathroom, bedroom and entry were worst. Living room and kitchen changed less, so a glance at those is not enough.
- It was the same on every run of that map, and with a 9 second wait.

## Trigger
The furniture stage set mesh, materials and collision again on all 36 pieces. Five already had the right model: BA1-01, BA1-02, BR1-09, ENT-02 and LIV-13. These test maps, each made from v15, settled it:

| Test map | Difference from v15, bathroom | Shadows |
| --- | --- | --- |
| Plain copy of v15 | 1.29 | kept |
| Lamps only | 1.36 | kept |
| Only the updated pieces | 0.83 | kept |
| Only the five unchanged pieces, rewritten | 4.64 | lost |
| All 36 pieces | 4.53 | lost |

The number is the average color difference of the small-scale picture (0 to 255). Kept was 1.4 or less, lost was above 4.

The same bad save also changed the collision setting read in the editor on 67 pieces outside U03 (NoCollision became BlockAll). Play was not affected, because furniture collision is off there. Both went away with the fix.

## Fix
`s7` in `stages.py` compares models first. If the model is the same, it only sets the shadow switch or material that really differs.

## Not the cause
- The three new lamp lights, or U03's furniture being there: removing them from the open map did not bring the shadows back.
- `BP_LightCuller`. It keeps only the lamps nearest the player on (39 at the start point), to save frame time. It picked the same lamps on v15 and v16.
- Changed U02 settings: every readable property was identical on 673 actors, covering U02 and the shared building.
- Two shadow limits (`r.Shadow.Virtual.MaxPhysicalPages`, `r.Shadow.Virtual.OnePassProjection.MaxLightsPerPixel`): raising them on the command line changed nothing. It was not confirmed that Unreal took the values.

## Not known
- Why Unreal does this. The two effects together suggest the order in which shared models load, but that is a guess.
- How far a player would have seen it. The pictures use a camera in the room while the player stands at the start point. With the player in the bathroom, the shadows were there even on the bad map.

## For the next unit
1. Do not set the mesh, `use_default_collision` or collision profile on a piece whose model stays the same.
2. A preview is not proof: the same stage applied to v15 without saving looked fine. Save, then compare.
3. Run `quick.sh N` after every save, or `check.sh N` and `same.py N` for a large stage. "Averaged" near 0.5 is normal; above about 1.5, look at the pictures.
4. If it comes back, save test maps with half the changes each. Make sure the two halves together cover every piece: the first split here missed the five that mattered.
