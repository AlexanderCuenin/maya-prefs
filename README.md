# Maya prefs

These are the scripts and marking menus I use when animating in Maya. Feel free to steal.

## Marking menus

Grab any file from [`marking_menus/`](marking_menus) and drop it into your `prefs/markingMenus` folder. Each one is self-contained, so nothing else is needed. The scripts behind each menu are in [`scripts/`](scripts) if you just want one tool.

## Syncing my whole setup

Drag [`install.py`](install.py) into a Maya viewport to open the Prefs Sync panel. Tick what you want (marking menus, hotkeys, shelves and their icons, workspaces, settings), then either export and import a `.zip` under **Local file**, or pull and push with this repo under **GitHub**. Once you've pulled from GitHub, Maya stays in sync every time it starts. For a computer with no internet, unzip the repo onto a flash drive and drag `install.py` in from there.
