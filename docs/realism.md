# Furniture, light and pictures

This round of work was about looking real: better furniture, clean mirrors, softer fabrics, a new sky and new water, and a button that makes a high-quality picture. Finished on 24 December 2026 in all furnished homes.

<img src="../media/picture_button.jpg" width="100%" alt="Picture made with the picture button: the living room of Unit 02 in low December sun">

*Made with the picture button.*

## Furniture

Fourteen pieces were modelled again from product drawings and photos, among them the sofa, the lounge chair, the swivel chair, the coffee table, the dining table and chairs, and the bedding. Scripts are in [`Source/Furniture`](../Source/Furniture).

- **Shape first.** A camera is matched to each product picture, and the model is compared with it from the same spot. The swivel chair's outline overlaps the maker's pictures by 96 to 97 percent.
- **Fabrics have depth.** Weaves are drawn by script as rounded loops, each with a bump map, so low sun shows the texture.
- **Soft things sag.** The duvet hangs over the bed with its own small solver, and pillows have rounded corners and seams that pull in.

## Mirrors and flicker

| Fault | Fix |
|---|---|
| White or blue mirrors in rain | Outdoor haze is left out of reflections |
| Blotchy walls in mirrors | Finer stored light |
| Black strips and walls | Large models split, so every part gets room to store light |
| Smear when turning | Motion blur off |
| Slow brightening at dusk | The eye adjusts in about a second |
| Dotted lines beside sunlit window posts | A shorter first step in the shadow test |

## The picture button

Press **P** or **Take picture** in the control panel. The screen stands still for about a minute, and a picture 3840 pixels wide goes to the Pictures folder, named with the unit, date, hour and weather.

It takes the live picture and an exactly calculated (path-traced) one. The rooms come from the exact one, with the live picture's colour and brightness; the sky, the clouds and the city come from the live one, because path tracing does not draw them well. The code is in [`u02_photo.py`](../Apartment/Content/Python/u02_photo.py) and [`u02_photo_mix.py`](../Apartment/Content/Python/u02_photo_mix.py).

## Results

Graphics card time at 3840 x 1600 on High, on an RTX 4090:

| Where | Time |
|---|---|
| Living room of Unit 02 | 9.3 ms (about 107 FPS) |
| At the window, looking at the sky | 9.5 ms, up to 10.5 with the finest clouds |

## Known gaps

- The mirror settings, the weather and the picture button run only when the project is played in the Unreal editor. A packaged build needs them in the project itself.
- Undersides and hidden parts of the furniture are best guesses.
