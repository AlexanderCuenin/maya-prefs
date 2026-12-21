# Maya prefs

These are the scripts and marking menus I use when animating in Maya. Feel free to steal.

## Marking menus

Grab any file from [`marking_menus/`](marking_menus) and drop it into your `prefs/markingMenus` folder. Each one is self-contained, so nothing else is needed. The scripts behind each menu are in [`scripts/`](scripts) if you just want one tool.

## Syncing my whole setup

Drag [`install.py`](install.py) into a Maya viewport. It keeps Maya in sync with this repo on every start: marking menus, hotkeys, shelves, workspaces and settings. You pick what each computer takes. For a computer with no internet, unzip the repo onto a flash drive, drag `install.py` in from there and pick **This folder**. Push on that computer saves your changes back to the folder, and **Prefs Sync > Upload changes from a folder** sends them to GitHub from a computer with internet.
