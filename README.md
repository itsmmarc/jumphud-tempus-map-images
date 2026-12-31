# JumpHUD Tempus Map Loading Screen Images

An addon for JumpHUD that adds loading screen images for every map on tempus, and for the game's own maps.

The Tempus map images are sourced from the [Open Tempus Network Database](https://github.com/wfzq/Open-Tempus-Network-Database), and the game's own maps from the [Official Team Fortress Wiki](https://wiki.teamfortress.com/wiki/List_of_maps)

## Installation

1. Download the repo. _Click the green `Code` button > `Download ZIP`_

2. Navigate to your Team Fortress 2 installation. The easiest way is to right click on the game in your Steam library and select `Manage > Browse local files`

3. Unzip the download into `tf/custom`

4. Rename the folder to `#jumphud-tempus-map-images`. _It must start with a `#` so it takes priority over `jumphud` alphabetically._

5. In the end, the folder structure should look like `Steam/steamapps/common/Team Fortress 2/tf/custom/#jumphud-tempus-map-images/resource/`

## Using with other HUDs

Delete the `resource` folder so your hud's loading screen isn't overwritten.

## Adding new maps

`tools/make_map_images.py` converts the database's images, and with `--wiki` the wiki's, which `tools/download_map_images.py` downloads. It skips maps that are already here. The steps are at the top of each file.
