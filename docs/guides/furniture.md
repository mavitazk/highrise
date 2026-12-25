# Furniture

All eleven units share U02's furniture models. Product names, sizes and links are in `C:/Claude/Blender/furniture/catalog.csv` (read-only); product pictures in References/Products. Before-and-after sheets: Docs/Sheets/Furniture.

| Piece | Model in use | Script in `Source/Furniture` |
| --- | --- | --- |
| Field Lounge Chair | `SM_B_Field5`, approved, do not change | `Field-chair/field_chair.py` |
| Sofa, Paramount | `SM_B_Paramount2` | `Pieces/sofa.py` |
| Sofa and ottoman pillows | `SM_B_Textiles_v7`, `SM_B_OttomanThrow2` | `Soft-things/build.py` |
| Coffee table, Super Swoval | `SM_B_Swoval2` | `Pieces/coffee_table.py` |
| Swivel chair, Close Encounter | `SM_B_Swivel6` | `Pieces/swivel_chair.py` |
| Heads Up chair | `SM_B_HeadsUp4` | `Pieces/headsup.py` |
| Bed | `SM_B_Bed5` | `Pieces/drape.py duvet`, then `Pieces/bed.py` |
| Acre chair | `SM_B_Acre4` | `Pieces/acre.py` |
| Dining chair, Erwin | `SM_B_DiningChair3` | `Pieces/dining_chair.py` |
| Dining table, console, bench, side table, office table | `SM_B_DiningTable2`, `Coles2`, `Bench4`, `Swole2`, `Mushroom2` | `Pieces/second_list.py -- dining` (`console`, `bench`, `side`, `mushroom`) |
| Desk and desk chair | `SM_B_Desk4`, `SM_B_TaskChair3` | `Units/L10/office.py` |
| Everything older | | `Units/U02/*_models.py` |

## How a piece is changed
1. Trace the maker's straight side and rear pictures, and measure in the owner's photos (`Units/L10/photo_pose.py` finds where a photo was taken from). Label what is guessed.
2. Build with a **new model name**: `blender -b --factory-startup -P Source/Furniture/Pieces/<script>.py`.
3. **Show the owner the finished model before it goes into Unreal.**
4. New materials go into `Source/Units/U02/study-materials.json`, edited as text. Never change an existing one: other pieces use it.
5. Add the piece to `PIECES` in `ue_piece.py`, then `-Do=import`, and `-Do=save -From=now -As=109` for a draft. A changed model goes into all units at once.
6. Check and publish: see [Tools](tools.md).

## Good to know
- Fabrics and wood are drawn by `Pieces/fabrics.py`, `loops.py`, `marble2.py`, each with a bump map. A fine weave needs `use_full_precision_u_vs`, or the pattern breaks up. Pictures must be a power of two in size, or they shimmer.
- `Surfaces/surf_ue.py` repaired shading on the laptop, monitor, lamp shade and office chair. **Tried and dropped:** uneven paint, and turning parts of the bedroom shelf.
- In Blender, import with `bpy.ops.wm.fbx_import(validate_meshes=False)`; the older importer drops faces that lie back to back.
- Some work scripts (`Pieces/tools`, `Field-chair/go.sh`, `sheet.py`, `zoom.py`, `spin.py`, `fit.py`) point to temporary folders that are gone. Set the path at the top again before use.
- **Known:** in L01 the side table touches the Field chair by about 2 cm; in L06 its back foot stands on the lamp base. The chair's back has a toothed edge in sun.
- **Not done:** a bump fabric on the Field chair, because the owner approved that model.

How each piece was made and checked: furniture, Field chair.
