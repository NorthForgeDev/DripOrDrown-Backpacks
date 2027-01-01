# Building the mod from source

Players don't need any of this. It is for modders.

## What is in here
| Folder | |
|---|---|
| `server` | The server mod: makes the items, trader offers and bot loadouts |
| `bags` | The first 15 bags. `bags.json` lists every bag and color. One `.py` per bag says what is cloth, webbing, padding or hardware |
| `more_bags` | The 16 bags added in 0.5.0, with their own tools. `pieces/pieces.json` is their list |
| `patterns` | The camo patterns |
| `tools` | Paint the textures of the first 15 bags and build the mod |

The backpacks' original models and textures are **not** in this repo. The tools take them from your own installation. The camo patterns in `patterns` were taken from the game's own gear.

## Build it yourself
You need an SPT 5.0 installation, Python 3.12 or newer and the .NET 10 SDK. Blender is only needed for preview pictures.

1. `pip install -r requirements.txt`
2. Copy `local.example.json` to `local.json` and fill in your folders. `spt` is only read. Everything that is made goes into `work`.
3. Copy `local.example.props` to `local.props` and set the same `work` folder (with a slash at the end).
4. `dotnet build server -c Release`
5. `python tools/export.py` takes the original bags out of your game.
6. `python tools/textures.py` paints the textures. All of them take a while.
7. `python tools/build_mod.py all` builds the mod into `<work>/pkg`.
8. `python tools/check_mod.py` compares every file with the game's original.
9. `python more_bags/tools/textures.py` paints the other 16 bags. One bag: `python more_bags/tools/textures.py takedown`. All of them take hours.
10. `python more_bags/tools/build_mod.py` adds them to the mod from step 7. One bag: `python more_bags/tools/build_mod.py only=takedown`

To see a bag: `python tools/sheet.py berkut preview multicam black` or `python more_bags/tools/sheet.py takedown preview original woodland black`

For the 16 newer bags, `more_bags/tools/tiles.py` gives pouches that share one place in the texture a piece of camo of their own, so no print repeats side by side. Only the texture coordinates of the model change.

Item IDs come from the bag and color names in `bags.json` and `pieces.json`. Don't rename them, or players lose the bags they own.

After a game update that changes the original bags, the mod has to be built again.
