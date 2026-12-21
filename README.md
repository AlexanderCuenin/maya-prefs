# Maya prefs

Alex's Maya preferences. **This repo is the source of truth.** Every time Maya starts, it checks GitHub and makes Maya match what's here.

## Set up a Maya

1. Open [`install.py`](install.py) on GitHub and click **Download raw file**.
2. Drag it into a Maya viewport.
3. Paste your GitHub token if you want to push from this computer, or skip it.
4. Tick what this computer should sync (for example, only marking menus at work).
5. Restart Maya when it asks.

Your old prefs are zipped to `~/maya/prefs_sync/backups/` before the first sync.

### No internet (work)

1. On a computer with internet, download the repo from GitHub (**Code > Download ZIP**) and unzip it onto a flash drive.
2. On the work computer, drag `install.py` from that folder into Maya and pick **This folder**. Copy the folder onto the work computer first if you'd rather not keep the drive plugged in.
3. To update later, replace the folder with a fresh download (same place), or use **Prefs Sync > Sync from GitHub or a folder...** to point at the new one.

If the folder isn't there (drive unplugged), Maya keeps using the last copy. Push is off on a folder computer.

## Day to day

- **Maya starts:** it pulls any changes from GitHub automatically. Nothing else to do.
- **Pulling while Maya is open** (Prefs Sync > Pull): if anything changed, it offers to quit Maya. Reopen it to see the changes.
- **Changed something in Maya you want to keep?** Prefs Sync > Push. Anything you don't push gets put back at the next sync.
- **Offline?** It uses the last copy it downloaded.

## The Prefs Sync menu

| Item | What it does |
|---|---|
| Pull from GitHub | Make Maya match the repo, then offer a restart |
| Check | List what's different in the Script Editor, change nothing |
| Push my changes | Send what you changed in Maya to GitHub (needs your token) |
| Sync from GitHub or a folder | Switch this computer between GitHub and a copy of the repo in a folder |
| Choose what this computer syncs | Pick categories for this machine only: marking menus, hotkeys, shelves, workspaces, panel layouts, animation settings, colors |

Unticked categories are left alone on that computer. They're never overwritten and never pushed. On a menus-only machine, bind your marking menu hotkeys there yourself.

If GitHub and Maya both changed the same thing, GitHub's version wins and you get a warning.

## Your token

Pushing needs a GitHub token that lives only on your computer, in `~/maya/prefs_sync/token.txt`. Make one at <https://github.com/settings/personal-access-tokens/new>:

- **Repository access:** Only select repositories > `maya-prefs`
- **Permissions:** Contents: Read and write

Only you can change this repo. It's public, so others can see it. Make it private under Settings > General if you want.

## What's in here

| Path | What it is |
|---|---|
| `prefs.json` | Animation, playback and Graph Editor settings, plus the active hotkey set and workspace |
| `colors.json` | UI and viewport colors |
| `panel_layouts.json` | Panels > Saved Layouts |
| `hotkeys/` | Hotkey sets and the runtime commands they call |
| `marking_menus/` | Your marking menus. Each is self-contained, so you can send one to a friend. Maya only loads them named `menu_<name>.mel`, so the sync adds that prefix in Maya (a friend renames the file) |
| `scripts/` | The scripts behind the cuenin menus: one folder per menu with `menu.json` (layout) plus one file per item. Rebuild with `python tools/marking_menus.py build` |
| `shelves/`, `workspaces/` | Shelves and saved workspaces |
| `sync_config.json` | Repo-wide options, including `retired` files to take out of Maya |
| `install.py`, `tools/` | The installer, the sync script and the marking menu builder |

Works with Maya 2018 to 2026. `python tests/test_sync_mock.py` runs the whole flow against a fake Maya and a fake GitHub.
