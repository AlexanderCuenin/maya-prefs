# Maya prefs

These are the scripts and marking menus I use when animating in Maya. Feel free to steal.

## Marking menus

Grab any file from [`marking_menus/`](marking_menus) and drop it into your `prefs/markingMenus` folder. Each one is self-contained, so nothing else is needed. The scripts behind each menu are in [`scripts/`](scripts) if you just want one tool.

- **cuenin_splines_MM**: tangent types, left/right tangent selection, flip and flop keys, splice keys, Euler filter, cleanup
- **cuenin_baking_MM**: bake on 1s to 4s, custom interval, bake infinity, copy/paste key times, delete unsnapped keys
- **cuenin_reset_MM**: reset translate/rotate/scale, selected channels or everything, delete all animation

## Syncing my whole setup

Drag [`install.py`](install.py) into a Maya viewport. It keeps Maya in sync with this repo on every start: marking menus, hotkeys, shelves, workspaces and settings. You pick what each computer takes. For a computer with no internet, unzip the repo onto a flash drive, drag `install.py` in from there and pick **This folder**.
