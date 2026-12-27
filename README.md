# Seattle Highrise

Walk through 184 apartments in a downtown Seattle high-rise. Pick any home on floors 41 to 57 on the floor map, step inside, and see its real view at any hour of any day of the year: low winter sun, dusk with the lamps coming on, rain on the glass, or a sea of low clouds.

Built in Unreal Engine 5, with every model made in Blender by script.

<img src="media/hero.webp" width="100%" alt="Moving slowly through an empty corner home on floor 53 as the afternoon sun sets and the lamps come on">

*A slow walk through a corner home on floor 53 on the shortest day of the year, from low sun to dusk. ([Full-quality video](media/hero.mp4))*

| 184 homes | 46 layouts | 17 floors | 71 furnished |
|:---:|:---:|:---:|:---:|
| every home on floors 41 to 57 | each with its own kitchen, baths and closets | each with its own windows, finish and view | the other 113 are empty, to judge the space |

## The homes

<table>
  <tr>
    <td width="50%"><img src="media/home_kitchen.jpg" width="100%" alt="Corner kitchen with an island, light cabinets and a dark floor"><br>Corner home on floor 53: island with cooktop and hood, double oven</td>
    <td width="50%"><img src="media/home_dark.jpg" width="100%" alt="Kitchen with dark wood cabinets and a light floor"><br>Even floors have dark cabinets and a light floor</td>
  </tr>
  <tr>
    <td width="50%"><img src="media/home_corner.jpg" width="100%" alt="Living room with windows on two sides"><br>Windows on two sides</td>
    <td width="50%"><img src="media/home_bath.jpg" width="100%" alt="Bathroom with a double vanity"><br>Main bath</td>
  </tr>
</table>

<img src="media/inside.webp" width="100%" alt="Moving through a furnished living room as the sun sets">

*Seventy-one homes are furnished. This is one of them, at the end of a December afternoon. ([Full-quality video](media/inside.mp4))*

<table>
  <tr>
    <td width="50%"><img src="media/unit01_light.jpg" width="100%" alt="Furnished one-bedroom with a dark floor"><br>A furnished one-bedroom, light theme</td>
    <td width="50%"><img src="media/unit12_dark.jpg" width="100%" alt="Furnished home with dark cabinets and a light floor"><br>Another one, dark theme</td>
  </tr>
</table>

## The view

<img src="media/timelapse_view.webp" width="100%" alt="Time-lapse of Elliott Bay from a west window, from midday to night">

*A west window from midday to night in late October.*

<img src="media/view_north.jpg" width="100%" alt="Looking north over Belltown to the Space Needle at dusk">

*North over Belltown to the Space Needle.*

<table>
  <tr>
    <td width="50%"><img src="media/view_day.jpg" width="100%" alt="West view in the afternoon"><br>Elliott Bay in the afternoon</td>
    <td width="50%"><img src="media/view_south.jpg" width="100%" alt="The towers to the south"><br>The towers to the south</td>
  </tr>
</table>

The city, the bay and the mountains are modelled too: 1201 Third Avenue with its arches and stepped crown, the piers and the Great Wheel, ferries, streets with moving cars, about 146,000 trees, and city lights that come on at dusk. The view shifts with every floor and every side of the tower. More in [The view outside](docs/exterior.md), with a [flight over the city](media/flythrough.mp4).

<img src="media/view_weather.jpg" width="100%" alt="Overcast, rain and low clouds">

*Overcast, rain, low clouds, and low clouds at dusk.*

## What you can do

<img src="media/control_panel.jpg" width="100%" alt="The control panel with the floor map">

- **Go anywhere with the floor map.** Step through the floors and click a home. You land just inside its front door, and the panel shows its real number.
- **Set the time and the date.** Drag through the day, or jump to the shortest day, the longest day or an equinox. The sun stands where it really stands over Seattle.
- **Change the weather.** Clear, overcast, rain or low clouds.
- **Lights.** On at dusk by themselves, always on, or off.
- **Furniture.** In colour, in plain white, or hidden.
- **Open the doors.** Bedrooms, baths, closets, barn doors and sliding doors.
- **Take a picture** (in the Unreal project, not in the download). One press saves a picture 3840 pixels wide with exactly calculated light, like the one below.

<img src="media/picture_button.jpg" width="100%" alt="A furnished living room in low December sun, made with the picture button">

## How it was made

1. **One plan file per layout.** A short recipe says where the walls, doors, kitchen, baths and closets are. From that, scripts place the switches, outlets, baseboards, ceiling lamps and room light, and check that every door opens freely.
2. **A kit of parts.** Cabinets, sinks, doors, windows and appliances are built once in Blender, by script, and used in every home in the right size. All 35 empty layouts can be rebuilt from scratch in under a minute.
3. **Every floor is different.** The window pattern of the tower changes from floor to floor, so each home has the windows of its own floor. Even floors have the dark finish, odd floors the light one.
4. **Tested by a visitor.** A script visits every home through the map, rides through all its floors, opens and shuts each door, and walks through every doorway.
5. **The light.** Unreal's Lumen, with a brightness for each room, so a windowless hall and a sunny corner both look right.
6. **The city.** OpenStreetMap footprints and heights on real terrain, with facades, windows and night lights computed by one shader.

It runs at more than 60 frames a second at 3840 x 1600 on an RTX 4090.

Almost all of the modelling, code and Unreal work was done by directing Claude.

Read more: [Floors 41 to 57](docs/all-homes.md) · [The first eleven layouts](docs/all-units.md) · [Furniture, light and pictures](docs/realism.md) · [The view outside](docs/exterior.md) · [Early pipeline notes](docs/pipeline.md)

## Try it

1. Download `Highrise-2.0-Windows.zip` from the [Releases page](https://github.com/mavitazk/highrise/releases/latest). It is about 1.4 GB.
2. Unpack it anywhere and start `Highrise.exe`. Nothing is installed.
3. Windows may warn you, because the program is not signed: choose **More info**, then **Run anyway**.

You need 64-bit Windows 10 or 11 and a strong graphics card with DirectX 12. It was only tried on an RTX 4090; on something smaller, choose **Low** in the panel.

| Key | What it does |
|---|---|
| W A S D, mouse, Ctrl | Walk, look around, crouch |
| E | Open or shut the door you look at |
| L, O | Lights, next weather |
| Tab | Show or hide the panel |
| F11 | Full screen or window |
| Esc | Quit |

It opens where you left it.

## What's in this repo

| Folder | Contents |
|---|---|
| `Source/Units/` | The homes: recipes and plan files in `layouts`, shared parts, windows, doors, and the furnished layouts |
| `Source/Furniture/` | Scripts that build the furniture and draw its fabrics |
| `Source/City/` | The view outside: buildings, water, sky, weather, and the clips above |
| `Source/Tools/` | Trying a change, checking it, measuring speed, publishing a version |
| `Apartment/` | Code and settings that run while you walk around |
| `docs/` | Write-ups and [guides](docs/guides) |
| `media/` | The pictures and clips above |
| `blender/`, `scripts/` | The first version, used for the older download |

The scripts need textures and an Unreal project that are not in here, so this is a record to read rather than something to run from a fresh copy.

## Good to know

This is a personal project. It isn't made by, or connected to, the building or its owner. Layouts and finishes are a close approximation and can contain errors.

- Map data © OpenStreetMap contributors, available under the [Open Database License](https://www.openstreetmap.org/copyright).
- Terrain: SRTM elevation data, courtesy of NASA / USGS.
- City outlines imported with the Blosm add-on for Blender.
- Built with Unreal Engine 5 (Epic Games) and Blender.

Copyright 2026. All rights reserved. Please don't redistribute or reuse the models or code without asking.
