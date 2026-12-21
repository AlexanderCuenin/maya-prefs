"""
Drag and drop this file into a Maya viewport. It installs the Prefs Sync
panel (shelf button + "Prefs Sync" menu) and opens it. From the panel you
tick what to sync, then import/export a .zip or pull/push with GitHub.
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

    # The tool from GitHub, or the copy next to this file (no internet)
    here = os.path.dirname(os.path.abspath(__file__))
    local_tool = os.path.join(here, "tools", "maya_sync.py")
    target = os.path.join(scripts, "maya_sync.py")
    token_file = os.path.join(sync_dir, "token.txt")
    token = open(token_file).read().strip() if os.path.isfile(token_file) else ""
    offline = False
    try:
        data = _download_tool(token)
        with open(target, "wb") as fh:
            fh.write(data)
    except Exception as exc:
        if os.path.isfile(local_tool):
            shutil.copyfile(local_tool, target)
            offline = True
            print("Could not reach GitHub (%s); used the copy next to install.py" % exc)
        elif not os.path.isfile(target):
            cmds.confirmDialog(title="Maya Prefs Sync", button=["OK"], message=(
                "Could not download the sync tool from GitHub:\n%s\n\n"
                "Check your internet connection, or run install.py from a full copy "
                "of the repo (flash drive)." % exc))
            return

    sys.modules.pop("maya_sync", None)
    import maya_sync
    if offline and not maya_sync.source_folder() and maya_sync.is_repo_folder(here):
        maya_sync.set_source_folder(here)  # no internet: pull from this copy

    setup = _user_setup_path(scripts)
    text = open(setup).read() if os.path.isfile(setup) else ""
    if BLOCK_START not in text:
        with open(setup, "a") as fh:
            fh.write(("\n" if text and not text.endswith("\n") else "") + BLOCK)
    maya_sync.add_menu()

    # Shelf button, unless a shelf already has it
    top = mel.eval("$_ms_tmp = $gShelfTopLevel")
    have = False
    for sh in cmds.tabLayout(top, q=True, childArray=True) or []:
        for b in cmds.shelfLayout(sh, q=True, childArray=True) or []:
            if cmds.objectTypeUI(b) == "shelfButton" and \
                    cmds.shelfButton(b, q=True, label=True) == "Prefs Sync":
                have = True
    if not have:
        cmds.shelfButton(parent=cmds.tabLayout(top, q=True, selectTab=True), label="Prefs Sync",
                         imageOverlayLabel="Sync", image1="refresh.png", sourceType="python",
                         annotation="Import, export, pull or push your prefs",
                         command="import maya_sync\nmaya_sync.show()")
        mel.eval("saveAllShelves $gShelfTopLevel")
    print("Maya Prefs Sync installed (startup hook: %s)" % setup)
    maya_sync.show()
