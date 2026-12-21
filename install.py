"""
Drag and drop this file into a Maya viewport to set Maya up from GitHub
or from a copy of this repo on a flash drive.

This one file is all you need on a new machine. It:
  1. asks whether this computer syncs from GitHub or from the folder this
     file sits in (a copy of the repo on a flash drive, for no internet),
     and for your GitHub token if it's GitHub (optional, only to push),
  2. gets the sync tool (tools/maya_sync.py) from GitHub or that folder into
     ~/maya/scripts, shared by every Maya version,
  3. makes Maya sync on every startup and adds a "Prefs Sync" shelf button,
  4. asks what this computer should sync (marking menus, shelves, workspaces,
     hotkeys, ...), then pulls those.
"""
import os
import shutil
import sys

try:
    from urllib.request import Request, urlopen
except ImportError:  # Python 2 (Maya 2018-2020)
    from urllib2 import Request, urlopen

import maya.cmds as cmds
import maya.mel as mel

REPO = "AlexanderCuenin/maya-prefs"
BRANCH = "main"

BLOCK_START = "# >>> maya_sync (added by install.py)"
BLOCK = BLOCK_START + """
try:
    import maya_sync
    maya_sync.startup()
except Exception as _exc:
    print("maya_sync startup failed: %s" % _exc)
# <<< maya_sync
"""


def _user_setup_path(shared_scripts):
    """Maya runs only the first userSetup.py it finds, and the version folder
    comes first. Use that one if it exists, otherwise the shared one."""
    version_scripts = os.path.normpath(cmds.internalVar(userScriptDir=True))
    candidate = os.path.join(version_scripts, "userSetup.py")
    if os.path.isfile(candidate):
        return candidate
    return os.path.join(shared_scripts, "userSetup.py")


_SSL_CTX = []


def _ssl_context():
    """Maya's own Python often ships with no CA certificates (on a Mac it
    fails with CERTIFICATE_VERIFY_FAILED). Verification stays on: when the
    default store is empty, load the operating system's trusted roots."""
    if _SSL_CTX:
        return _SSL_CTX[0]
    import ssl
    import subprocess
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        try:
            import certifi
            ctx.load_verify_locations(certifi.where())
        except Exception:
            pass
    if not ctx.get_ca_certs() and sys.platform == "darwin":
        for chain in ("/System/Library/Keychains/SystemRootCertificates.keychain",
                      "/Library/Keychains/System.keychain"):
            try:
                pem = subprocess.check_output(
                    ["/usr/bin/security", "find-certificate", "-a", "-p", chain])
                if pem.strip():
                    ctx.load_verify_locations(cadata=pem.decode("ascii", "ignore"))
            except Exception:
                pass
    if not ctx.get_ca_certs():
        for path in ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt",
                     "/etc/ssl/cert.pem", "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem"):
            if os.path.isfile(path):
                try:
                    ctx.load_verify_locations(path)
                    break
                except Exception:
                    pass
    _SSL_CTX.append(ctx)
    return ctx


def _download_tool(token):
    url = "https://api.github.com/repos/%s/contents/tools/maya_sync.py?ref=%s" % (REPO, BRANCH)
    req = Request(url)
    req.add_header("Accept", "application/vnd.github.raw")
    req.add_header("User-Agent", "maya-sync-installer")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    resp = urlopen(req, timeout=30, context=_ssl_context())
    try:
        return resp.read()
    finally:
        resp.close()


def onMayaDroppedPythonFile(*_args):
    app = os.path.normpath(cmds.internalVar(userAppDir=True))
    scripts = os.path.join(app, "scripts")
    sync_dir = os.path.join(app, "prefs_sync")
    for d in (scripts, sync_dir):
        if not os.path.isdir(d):
            os.makedirs(d)

    # GitHub, or a copy of this repo in a folder (flash drive, shared drive)
    # for computers that can't reach the internet.
    here = os.path.dirname(os.path.abspath(__file__))
    local_tool = os.path.join(here, "tools", "maya_sync.py")
    buttons = ["GitHub", "This folder", "Cancel"] if os.path.isfile(local_tool) else ["GitHub", "Cancel"]
    answer = cmds.confirmDialog(
        title="Maya Prefs Sync",
        message="Where should this computer get your prefs?\n\n"
                "GitHub: needs internet. Push works.\n"
                "This folder: the copy next to install.py\n  (%s)\n"
                "  For computers with no internet. Push is off." % here,
        button=buttons, defaultButton="GitHub", cancelButton="Cancel", dismissString="Cancel")
    if answer == "Cancel":
        return
    folder = here if answer == "This folder" else None

    target = os.path.join(scripts, "maya_sync.py")
    if folder:
        shutil.copyfile(local_tool, target)
    else:
        token_file = os.path.join(sync_dir, "token.txt")
        token = open(token_file).read().strip() if os.path.isfile(token_file) else ""
        if not token:
            res = cmds.promptDialog(
                title="Maya Prefs Sync",
                message="GitHub token for pushing from Maya (optional, you can add it later).\n"
                        "It is saved only on this computer, in\n" + token_file,
                button=["Save", "Skip"], defaultButton="Save", cancelButton="Skip", dismissString="Skip")
            token = cmds.promptDialog(q=True, text=True).strip() if res == "Save" else ""
            if token:
                with open(token_file, "w") as fh:
                    fh.write(token)
        try:
            data = _download_tool(token)
            with open(target, "wb") as fh:
                fh.write(data)
        except Exception as exc:
            if os.path.isfile(local_tool):
                shutil.copyfile(local_tool, target)
                print("Could not download the sync tool (%s); used the copy next to install.py" % exc)
            elif not os.path.isfile(target):
                cmds.confirmDialog(title="Maya Prefs Sync", button=["OK"], message=(
                    "Could not download the sync tool from GitHub:\n%s\n\n"
                    "Check your internet connection, or put install.py in a full copy of the "
                    "repo (flash drive) and pick 'This folder'." % exc))
                return

    import sys
    sys.modules.pop("maya_sync", None)
    import maya_sync

    # Let this computer pick what it takes (e.g. only marking menus at work).
    # Asked before the startup hook goes in, so Cancel leaves Maya untouched.
    if hasattr(maya_sync, "choose") and not os.path.isfile(maya_sync.machine_config_path()):
        if not maya_sync.choose(pull_after=False):
            print("Maya Prefs Sync: install cancelled, nothing was changed.")
            return
    if hasattr(maya_sync, "set_source_folder"):
        maya_sync.set_source_folder(folder)

    setup = _user_setup_path(scripts)
    text = open(setup).read() if os.path.isfile(setup) else ""
    if BLOCK_START not in text:
        with open(setup, "a") as fh:
            fh.write(("\n" if text and not text.endswith("\n") else "") + BLOCK)

    maya_sync.sync(prompt_restart=False)  # then pull; restart is offered at the end
    maya_sync.add_menu()

    # Shelf button, unless one of the synced shelves already has it
    top = mel.eval("$_ms_tmp = $gShelfTopLevel")
    have = False
    for sh in cmds.tabLayout(top, q=True, childArray=True) or []:
        for b in cmds.shelfLayout(sh, q=True, childArray=True) or []:
            if cmds.objectTypeUI(b) == "shelfButton" and \
                    cmds.shelfButton(b, q=True, label=True) == "Prefs Sync":
                have = True
    shelf = cmds.tabLayout(top, q=True, selectTab=True)
    if not have:
        cmds.shelfButton(parent=shelf, label="Prefs Sync", imageOverlayLabel="Sync",
                         image1="refresh.png", sourceType="python",
                         annotation="Pull prefs from GitHub, check them, or push your changes",
                         command="import maya_sync\nmaya_sync.show()")
        mel.eval("saveAllShelves $gShelfTopLevel")
    maya_sync.show()
    done = ("Installed.\n\nMaya now syncs with %s every time it starts.\n"
            "Pull, check and push from the 'Prefs Sync' menu or shelf button.%s\n\n"
            "Startup hook: %s" % (maya_sync.REPO,
                                  "" if have else "\nThe new shelf button stays if you push once.",
                                  setup))
    if hasattr(maya_sync, "ask_restart"):
        maya_sync.ask_restart(done)
    else:
        cmds.confirmDialog(title="Maya Prefs Sync", button=["OK"], message=done)
