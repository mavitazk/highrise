# The view outside

The city, water and mountains outside the windows have been rebuilt so the view reads as the real one from every unit, by day, at dusk and at night. Shapes stay simple; outlines, colors, light and variety carry it. Scripts are in [`Source/City`](../Source/City).

Status, 23 December 2026: city finished. Low clouds, tower tops, new clouds and new water followed on 23 and 24 December.

<img src="../media/view_dusk.jpg" width="100%" alt="Looking west at dusk: 1201 Third Avenue, the waterfront and Elliott Bay">

<img src="../media/flythrough.webp" width="100%" alt="Flying from the living room out of the window, past 1201 Third Avenue and over the waterfront to the Space Needle at dusk">

*Out of the window at sunset: past 1201 Third Avenue, over the waterfront, and on to the Space Needle. ([Full-quality video](../media/flythrough.mp4))*

## What changed

| Part | Before | Now |
|---|---|---|
| Buildings | One window pattern, random tones | 16 facade types picked by use, height and age, with their own window grid, bands, glass, stone and roofs. Setback tops, rooftop equipment, red lights on tall roofs |
| 1201 Third Avenue | A plain block with a simple top | Granite shaft with bowed glass bays, four arched gables, stepped pyramid and lantern, with its levels measured from photos |
| Other near towers | Plain blocks | Own tops or colors for the ones that fill the view |
| Waterfront | Shoreline about 40 m too far out, so piers were half buried; saw-toothed island edges | Seawall on its real line, pier decks on piles, promenade, Alaskan Way, marinas, clean quays on Harbor Island and West Seattle |
| Port and water | Empty | Cranes, containers, ferries, two cargo ships, the Great Wheel, a grain terminal, moving ripples |
| Streets | Bare ground | Paving, moving cars, about 146,000 trees |
| Night | The same white dots everywhere, dark streets | Lit streets that spill onto the lower floors, headlights and tail lights, office rows and scattered home windows in warm tones, floodlit landmarks, reflections on the bay |
| Dusk | Violet sky, black buildings | Slate-blue sky, and city lights that keep up with the fading daylight |
| Brightness | Washed out from rooms with a brighter exposure | A tinted plane outside the windows follows the room's exposure and the height of the sun. The rooms do not change |

## How it works

- **Building shapes** come from the OpenStreetMap model already in the project. `city.py` sorts each building into a facade type and writes the window grid into the UV channels. The tops of a few towers are built by hand in `heroes.py`.
- **One material for the whole city.** Windows, roofs, lit floors, street glow and shopfronts are computed in [`shaders/city.hlsl`](../Source/City/shaders/city.hlsl). There are no photo textures and no extra lights.
- **Ground maps.** Streets, street light, trees and traffic direction are painted into three textures by `bake.py`. The ground reads them for paving and cars, the buildings for the glow on their lower floors, and the water for its reflections.
- **Shoreline.** The pier sheds in the map data all start at the seawall, so their landward ends give its true line (`shore.py`).
- **Nanite** meshes keep the cost low: about 7 million triangles in all.

<img src="../media/view_south.jpg" width="100%" alt="Looking south-west from Unit 10 in the afternoon">

*The other side of the building, from Unit 10.*

## Weather

<img src="../media/view_weather.jpg" width="100%" alt="Overcast, rain and low clouds from Unit 02, by day and at dusk">

*Overcast, rain, low clouds, low clouds at dusk.*

The Weather buttons in the control panel set clear, overcast, rain or low clouds, and the O key steps through them. Rain adds drops on the glass, falling streaks, wet roofs and shinier streets, and hides the far shore. Low clouds lie around the tops of the towers at one real height: the higher floors look out over them, and the lower floors sit in what looks like fog. Everything starts outside the glass, so the rooms stay clear.

The low clouds are a box around the building with its own small ray-marched shader ([`cloud.hlsl`](../Source/City/shaders/cloud.hlsl)), lit by the same sun and sky as everything else.

## Sky, water and tower tops

- **Clouds.** Clear weather has smaller and more varied clouds, and overcast has clouds with shape instead of plain white. Both skies are calculated in finer steps, so they do not look grainy.
- **Water.** The sun's path breaks into glints, wind lanes run across the bay, and it is calmer near the shore and rougher in rain ([`water.hlsl`](../Source/City/water/water.hlsl)).
- **Mountains** are quieter in tone, so they stay behind the city.
- **Tower tops.** Five towers got their real roofs from photos. About 118 others within a kilometre got a parapet and rooftop equipment, as best guesses.

## Results

Frame rate at 3840 x 1600 on High, standing at Unit 02's windows, from the graphics card's time per frame:

| Window | Day | Night |
|---|---|---|
| West window | 7.2 ms (about 138 FPS) | 8.6 ms (about 116 FPS) |
| Corner window, before the new city | 8.6 ms | 10.8 ms |
| Corner window, finished | 8.7 ms (an earlier step) | 10.6 ms (about 94 FPS) |
| Corner window, with rain on the glass | 8.4 ms | 10.7 ms |
| Unit 10, south-west window | not measured | 6.9 ms (about 146 FPS) |
| West window, low clouds | 11.3 ms (about 88 FPS) | 12.2 ms at dusk (about 82 FPS) |

The first five rows are from before the new clouds and water. With those, the west window takes about 9.5 ms by day.

The rooms were compared before and after in all three detailed units: brightness and furniture match, and only the view through the windows changed. In Units 03 and 10 the whole picture is a little darker because the view no longer washes out.

## Known gaps

- Building lights are varied, not accurate. Which windows are lit is random.
- Colors of towers that do not show clearly in the reference photos are best guesses.
- Low clouds do not dim the rooms, and mirrors do not show them.
- Smaller buildings far from downtown are simple boxes with roofs.
- The far shore west of Alki still follows the coarse terrain grid.
