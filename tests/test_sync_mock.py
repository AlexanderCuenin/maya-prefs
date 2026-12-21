"""Mock round trip for maya_sync: fake Maya + fake GitHub, no network.
Run: python tests/test_sync_mock.py"""
import os, sys, tempfile, shutil, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import maya_sync as ms

class FakeMaya(object):
    def __init__(self, root, populated):
        self.root = root
        self.prefs = os.path.join(root, "2024", "prefs")
        for d in ("markingMenus", "hotkeys", "workspaces", "shelves"):
            os.makedirs(os.path.join(self.prefs, d))
        self.ov = {}; self.hksets = {"Maya_Default": ""}; self.hkcur = "Maya_Default"
        self.rtc = {}; self.rgb = {"graphEditorBackground": [0.2,0.2,0.2]}
        self.panels = {}; self.tangent = ["auto", "auto"]
        if populated:
            for f in ("menu_AnimTools.mel", "menu_PoseTools.mel",
                      "menu_ChangePanelLayout.mel", "menu_ShippedWithMaya.mel"):
                open(os.path.join(self.prefs, "markingMenus", f), "w").write("// mm")
            open(os.path.join(self.prefs, "workspaces", "MyAnim.json"), "w").write("{}")
            open(os.path.join(self.prefs, "shelves", "shelf_Anim.mel"), "w").write("// shelf")
            self.ov = {"timeSliderTickSize": 3, "graphEditorCurveColor": [1, 2, 3],
                       "playbackSpeed": 1.0, "RecentFilesList": ["a.ma"],
                       "defaultTangentIn": "spline", "unrelatedPref": 1,
                       "ghostFramesList": []}
            self.hksets["AlexKeys"] = "keys!"; self.hkcur = "AlexKeys"
            self.rtc["myBreakdown"] = {"command": "print 1", "commandLanguage": "python"}
            self.rgb["graphEditorBackground"] = [0.1, 0.3, 0.5]
            self.panels["cfg1"] = {"label": "AnimLayout", "configString": "global string $gMainPane; paneLayout -e -cn \"horizontal2\" $gMainPane;",
                                   "panels": [(False, "Persp", "modelPanel", "c", "e"), (False, "Graph", "scriptedPanel", "c2", "e2")]}
            self.tangent = ["spline", "stepped"]

    # --- cmds API surface used by the tool
    def internalVar(self, userPrefDir=False, userMarkingMenuDir=False, userShelfDir=False, userBitmapsDir=False):
        if userPrefDir: return self.prefs + "/"
        if userBitmapsDir: return os.path.join(self.prefs, "icons") + "/"
        if userMarkingMenuDir: return os.path.join(self.prefs, "markingMenus") + "/"
        if userShelfDir: return os.path.join(self.prefs, "shelves") + "/"
    def about(self, version=False, apiVersion=False):
        return "2024" if version else 20240000
    def savePrefs(self, **kw): pass
    def optionVar(self, exists=None, q=None, list=False, intValue=None, floatValue=None, stringValue=None,
                  clearArray=None, intValueAppend=None, floatValueAppend=None, stringValueAppend=None):
        if list: return sorted(self.ov)
        if exists is not None: return exists in self.ov
        if q is not None:
            v = self.ov.get(q, 0); return v[:] if isinstance(v, type([])) else v
        for pair in (intValue, floatValue, stringValue):
            if pair: self.ov[pair[0]] = pair[1]; return
        if clearArray: self.ov[clearArray] = []; return
        for pair in (intValueAppend, floatValueAppend, stringValueAppend):
            if pair: self.ov.setdefault(pair[0], []).append(pair[1]); return
    def hotkeySet(self, name=None, q=False, e=False, current=False, hotkeySetArray=False,
                  ex=None, ip=None, delete=False, exists=False, source=None):
        if exists: return name in self.hksets
        if source: self.hksets[name] = self.hksets[source]; return
        if q and current: return self.hkcur
        if q and hotkeySetArray: return list(self.hksets)
        if ex: open(ex, "w").write(name + "|" + self.hksets[name]); return
        if ip:
            n, body = open(ip).read().split("|", 1); self.hksets[n] = body; return
        if delete: del self.hksets[name]; return
        if e and current: self.hkcur = name
    keys = None
    def nameCommand(self, name, annotation=None, command=None, sourceType=None):
        self.namecmds = getattr(self, "namecmds", {}); self.namecmds[name] = command; return name
    def hotkey(self, key=None, q=False, keyShortcut=None, sht=False, ctl=False, alt=False,
               name=None, releaseName=None):
        if self.keys is None: self.keys = {}
        assert self.hkcur != "Maya_Default", "Maya_Default is locked"
        if q:
            return self.keys.get((self.hkcur, key, sht, ctl, alt, "release" if releaseName else "press"))
        for which, v in (("press", name), ("release", releaseName)):
            if v: self.keys[(self.hkcur, keyShortcut, sht, ctl, alt, which)] = v
    def runTimeCommand(self, name=None, q=False, e=False, userCommandArray=False, exists=False, delete=False, **kw):
        if userCommandArray: return list(self.rtc)
        if exists: return name in self.rtc
        if q:
            k = list(kw)[0]
            if k not in self.rtc[name]: raise RuntimeError("no flag")
            return self.rtc[name][k]
        if delete: del self.rtc[name]; return
        kw.pop("default", None); self.rtc[name] = kw
    def workspaceLayoutManager(self, q=False, current=False): return "MyAnim" if self.ov else "Maya Classic"
    def getPanel(self, allConfigs=False): return list(self.panels)
    def panelConfiguration(self, cfg=None, q=False, label=None, userCreated=None, numberOfPanels=False,
                           configString=None, labelStrings=False, typeStrings=False, createStrings=False,
                           editStrings=False, isFixedState=False, sceneConfig=None, addPanel=None):
        if q:
            c = self.panels[cfg]
            if userCreated: return True
            if numberOfPanels: return len(c["panels"])
            if label: return c["label"]
            if configString: return c["configString"]
            idx = {"labelStrings": 1, "typeStrings": 2, "createStrings": 3, "editStrings": 4, "isFixedState": 0}
            for k, i in idx.items():
                if locals()[k]: return [p[i] for p in c["panels"]]
        self.panels["cfg%d" % (len(self.panels) + 10)] = {"label": label, "configString": configString, "panels": addPanel}
    def deleteUI(self, n, panelConfig=False): del self.panels[n]
    def playbackOptions(self, q=False, **kw):
        if q: return {"playbackSpeed": 0.0, "maxPlaybackSpeed": 1.0, "loop": "continuous", "by": 1.0, "view": "active"}[list(kw)[0]]
    def currentUnit(self, q=False, time=None): return "ntsc" if q else None
    def keyTangent(self, q=False, g=False, inTangentType=False, outTangentType=False, weightedTangents=False):
        if q:
            if inTangentType: return [self.tangent[0]]
            if outTangentType: return [self.tangent[1]]
            return [False]
        if isinstance(inTangentType, str): self.tangent[0] = inTangentType
        if isinstance(outTangentType, str): self.tangent[1] = outTangentType
    def autoKeyframe(self, q=False, state=None): return True if q else None
    def displayRGBColor(self, name=None, *vals, **kw):
        if kw.get("list"): return ["%s %s" % (k, " ".join(map(str, v))) for k, v in self.rgb.items()]
        self.rgb[name] = list(vals)
    def displayColor(self, *a, **kw): raise RuntimeError("n/a")
    def colorIndex(self, *a, **kw): raise RuntimeError("n/a")


class Maya(FakeMaya):
    """Adds what maya_sync uses on top of the export/import fake."""
    def __init__(self, root, populated):
        FakeMaya.__init__(self, root, populated)
        self.unit, self.ws, self.deferred = "film", "Maya Classic", []
        if populated:
            self.ws, self.unit = "MyAnim", "ntsc"
            open(os.path.join(self.prefs, "hotkeys", "AlexKeys.mhk"), "w").write("raw")
    def internalVar(self, userAppDir=False, **kw):
        if userAppDir: return self.root + "/"
        return FakeMaya.internalVar(self, **kw)
    def about(self, batch=False, **kw):
        return False if batch else FakeMaya.about(self, **kw)
    def currentUnit(self, q=False, time=None):
        if q: return self.unit
        self.unit = time
    def workspaceLayoutManager(self, q=False, current=False, setCurrent=None):
        if setCurrent: self.ws = setCurrent; return
        return self.ws
    def evalDeferred(self, fn, lowestPriority=False): self.deferred.append(fn)
    dialogs, answer, quit_called = [], "Later", False
    def confirmDialog(self, **kw): self.dialogs.append(kw.get("message")); return self.answer
    def quit(self, force=False): self.quit_called = (not force) or "forced"
    def inViewMessage(self, **kw): self.last_message = kw.get("amg")


class Mel(object):
    def eval(self, s):
        if "gShelfTopLevel" in s or "gMainWindow" in s: return None  # no UI in tests
        if "saveCurrentWorkspace" in s: return None
        raise AssertionError("unexpected mel: " + s)


class FakeGitHub(object):
    """Commits are folders; head is the branch tip."""
    def __init__(self, root):
        self.root, self.n, self.online = root, 0, True
        os.makedirs(root)
        self.head = self._new(None, {"README.md": b"# prefs\n", "sync_config.json": b"{}",
                                     "tools/maya_sync.py": open(ms.__file__.replace(".pyc", ".py"), "rb").read()})
    def _dir(self, sha): return os.path.join(self.root, sha)
    def _new(self, parent, files):
        self.n += 1
        sha = ("%040d" % self.n)
        d = self._dir(sha)
        if parent: shutil.copytree(self._dir(parent), d)
        else: os.makedirs(d)
        for rel, data in files.items():
            p = os.path.join(d, *rel.split("/"))
            if data is None:
                os.remove(p); continue
            if not os.path.isdir(os.path.dirname(p)): os.makedirs(os.path.dirname(p))
            open(p, "wb").write(data)
        return sha
    def edit(self, files):  # what Claude does with a git push
        self.head = self._new(self.head, files)
    def read(self, rel):
        return open(os.path.join(self._dir(self.head), *rel.split("/")), "rb").read()
    def exists(self, rel):
        return os.path.exists(os.path.join(self._dir(self.head), *rel.split("/")))
    # patched into maya_sync
    def latest_commit(self):
        if not self.online: raise ms.URLError("offline")
        return self.head
    def download(self, sha, log, dest=None):
        dest = dest or ms.repo_cache()
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(self._dir(sha), dest)
    def commit(self, parent, files, message):
        assert parent == self.head, "push must build on the branch tip"
        self.head = self._new(parent, files)
        self.last_message = message
        return self.head


def use(maya):
    ms.cmds, ms.mel = maya, Mel()


tmp = tempfile.mkdtemp()
try:
    gh = FakeGitHub(os.path.join(tmp, "github"))
    ms.latest_commit, ms._download, ms._commit = gh.latest_commit, gh.download, gh.commit
    ms._token = lambda: "tok"
    ms._self_update = lambda root, log: None  # don't overwrite the module under test

    inst = os.path.join(tmp, "install", "scripts", "others")
    os.makedirs(inst)
    open(os.path.join(inst, "menu_ShippedWithMaya.mel"), "w").write("")
    os.environ["MAYA_LOCATION"] = os.path.join(tmp, "install")

    # 1. Machine A: install, first sync (empty repo), then push to seed it
    a = Maya(os.path.join(tmp, "A"), True)
    use(a)
    assert ms.sync() == []
    seeded = ms.push("seed")
    print("seed:", len(seeded), "changes")
    prefs = json.loads(gh.read("prefs.json"))
    assert prefs["optionvars"]["timeSliderTickSize"] == 3
    assert "RecentFilesList" not in prefs["optionvars"] and "unrelatedPref" not in prefs["optionvars"]
    assert prefs["active_hotkey_set"] == "AlexKeys" and prefs["active_workspace"] == "MyAnim"
    assert prefs["playback"]["fps"] == "ntsc"
    assert gh.exists("marking_menus/menu_AnimTools.mel")
    assert not gh.exists("marking_menus/menu_ChangePanelLayout.mel")  # Maya default left out
    assert gh.exists("shelves/shelf_Anim.mel") and gh.exists("hotkeys/AlexKeys.mhk")
    assert "AnimLayout" in json.loads(gh.read("panel_layouts.json"))
    assert ms.push(dry_run=True) == []          # nothing left to push
    assert ms.check() == []                      # and A matches the repo

    # 2. Machine B (fresh Maya) gets everything at startup
    b = Maya(os.path.join(tmp, "B"), False)
    use(b)
    ms.startup()
    assert len(b.deferred) == 1 and not os.path.isdir(ms.repo_cache())  # never pulled: menu only
    b.deferred = []
    ms.fetch()   # first Pull from the panel (here: just the download)
    ms.startup()
    assert len(b.deferred) == 2  # menu + settings pass
    for fn in b.deferred: fn()
    assert b.ov["timeSliderTickSize"] == 3 and b.ov["graphEditorCurveColor"] == [1, 2, 3]
    assert b.unit == "ntsc" and b.tangent == ["spline", "stepped"] and b.ws == "MyAnim"
    assert b.hkcur == "AlexKeys" and b.rtc["myBreakdown"]["command"] == "print 1"
    assert b.rgb["graphEditorBackground"] == [0.1, 0.3, 0.5]
    assert [p["label"] for p in b.panels.values()] == ["AnimLayout"]
    assert os.path.exists(os.path.join(b.prefs, "shelves", "shelf_Anim.mel"))
    assert sorted(os.listdir(os.path.join(b.prefs, "markingMenus"))) == ["menu_AnimTools.mel", "menu_PoseTools.mel"]
    assert os.listdir(os.path.join(b.root, "prefs_sync", "backups")), "first sync must back up"
    assert ms.check() == [], ms.check()
    assert b.last_message == "Prefs up to date"

    # 3. Claude edits the repo: change a setting, add a menu, delete a shelf
    p = json.loads(gh.read("prefs.json")); p["optionvars"]["timeSliderTickSize"] = 5
    gh.edit({"prefs.json": json.dumps(p, indent=2).encode(),
             "marking_menus/menu_NewMM.mel": b"// new", "shelves/shelf_Anim.mel": None})
    changes = ms.sync()
    print("pull after Claude edit:", changes)
    assert b.ov["timeSliderTickSize"] == 5
    assert os.path.exists(os.path.join(b.prefs, "markingMenus", "menu_NewMM.mel"))
    assert not os.path.exists(os.path.join(b.prefs, "shelves", "shelf_Anim.mel"))
    assert ms.check() == []

    # 4. Drift: a local change shows up in check and sync puts it back
    b.ov["timeSliderTickSize"] = 9
    assert len(ms.check()) == 1 and b.ov["timeSliderTickSize"] == 9
    ms.sync()
    assert b.ov["timeSliderTickSize"] == 5

    # 5. Push merges: B changes one thing while Claude changes another
    b.ov["defaultTangentIn"] = "linear"
    open(os.path.join(b.prefs, "markingMenus", "menu_PoseTools.mel"), "w").write("// edited in maya")
    p = json.loads(gh.read("prefs.json")); p["optionvars"]["graphEditorCurveColor"] = [4, 5, 6]
    gh.edit({"prefs.json": json.dumps(p, indent=2).encode()})
    pushed = ms.push("tweaks")
    print("push with remote edit:", pushed)
    p = json.loads(gh.read("prefs.json"))
    assert p["optionvars"]["defaultTangentIn"] == "linear"       # B's change sent
    assert p["optionvars"]["graphEditorCurveColor"] == [4, 5, 6]  # Claude's change kept
    assert gh.read("marking_menus/menu_PoseTools.mel") == b"// edited in maya"
    assert b.ov["graphEditorCurveColor"] == [4, 5, 6]              # and B pulled it in
    assert ms.check() == []

    # 6. Conflict: both change the same setting -> GitHub's value wins, reported
    b.ov["timeSliderTickSize"] = 7
    p = json.loads(gh.read("prefs.json")); p["optionvars"]["timeSliderTickSize"] = 6
    gh.edit({"prefs.json": json.dumps(p, indent=2).encode()})
    assert ms.push() == []
    assert json.loads(gh.read("prefs.json"))["optionvars"]["timeSliderTickSize"] == 6
    assert b.ov["timeSliderTickSize"] == 6

    # 7. Deleting something in Maya and pushing removes it from the repo
    os.remove(os.path.join(b.prefs, "markingMenus", "menu_NewMM.mel"))
    ms.push()
    assert not gh.exists("marking_menus/menu_NewMM.mel")

    # 8. Machine A (still on the old copy) catches up; offline keeps last copy
    use(a)
    ms.sync()
    assert a.ov["timeSliderTickSize"] == 6 and not os.path.exists(os.path.join(a.prefs, "shelves", "shelf_Anim.mel"))
    gh.online = False
    a.ov["timeSliderTickSize"] = 1
    ms.sync()
    assert a.ov["timeSliderTickSize"] == 6

    # 9. Retired files are moved out of Maya and never captured
    gh.online = True
    use(b)
    open(os.path.join(b.prefs, "markingMenus", "menu_curveTangents_MM.mel"), "w").write("// old")
    cfg = json.loads(gh.read("sync_config.json"))
    cfg["retired"] = {"marking_menus": ["menu_curveTangents*.mel"]}
    gh.edit({"sync_config.json": json.dumps(cfg).encode()})
    assert any("retire menu_curveTangents_MM.mel" in c for c in ms.sync())
    assert not os.path.exists(os.path.join(b.prefs, "markingMenus", "menu_curveTangents_MM.mel"))
    assert os.path.exists(os.path.join(b.root, "prefs_sync", "retired", "marking_menus", "menu_curveTangents_MM.mel"))
    open(os.path.join(b.prefs, "markingMenus", "menu_curveTangents_MM.mel"), "w").write("// old")
    assert not any("curveTangents" in c for c in ms.push(dry_run=True))

    # 10. A repo menu with a built-in's name is installed and never dropped by push
    gh.edit({"marking_menus/menu_ChangePanelLayout.mel": b"// alex's own version"})
    ms.sync()
    assert open(os.path.join(b.prefs, "markingMenus", "menu_ChangePanelLayout.mel")).read() == "// alex's own version"
    assert ms.push(dry_run=True) == []

    # 12. Work machine C picks only marking menus: nothing else is touched,
    #     and Push never sends its other stuff back
    c = Maya(os.path.join(tmp, "C"), False)
    use(c)
    before_ws, before_unit = c.ws, c.unit
    ms.set_machine_choices(dict((k, k == "marking_menus") for k, _l in ms.CATEGORY_LABELS))
    assert ms.machine_choices()["marking_menus"] and not ms.machine_choices()["shelves"]
    ms.sync(prompt_restart=False)   # first Pull from the panel
    assert os.listdir(os.path.join(c.prefs, "markingMenus"))
    assert not os.path.isdir(os.path.join(c.prefs, "shelves")) or not os.listdir(os.path.join(c.prefs, "shelves"))
    assert "timeSliderTickSize" not in c.ov and c.ws == before_ws and c.unit == before_unit
    assert not c.panels and not c.rtc
    if not os.path.isdir(os.path.join(c.prefs, "shelves")): os.makedirs(os.path.join(c.prefs, "shelves"))
    open(os.path.join(c.prefs, "shelves", "shelf_Studio.mel"), "w").write("// studio shelf")
    c.ov["timeSliderTickSize"] = 42
    assert not [c for c in ms.push(dry_run=True) if "shelves/" in c or "icons/" in c]
    open(os.path.join(c.prefs, "markingMenus", "menu_WorkMM.mel"), "w").write("// made at work")
    assert [x for x in ms.push(dry_run=True) if "marking_menus/menu_WorkMM.mel" in x]
    assert not gh.exists("shelves/shelf_Studio.mel")
    assert ms.load_config()["sync"]["shelves"] is False
    use(b)
    assert ms.load_config()["sync"]["shelves"] is True  # B keeps everything

    # 13. A pull that changes something offers a restart; nothing changed, no prompt
    b.dialogs = []
    gh.edit({"marking_menus/menu_Restart.mel": b"// new"})
    ms.sync()
    assert len(b.dialogs) == 1 and "Restart Maya" in b.dialogs[0] and not b.quit_called
    ms.sync()
    assert len(b.dialogs) == 1
    b.answer = "Quit Maya now"
    gh.edit({"marking_menus/menu_Restart.mel": b"// newer"})
    ms.sync()
    assert b.quit_called is True  # asks to save, never forced
    b.dialogs, b.answer, b.quit_called = [], "Later", False
    b.deferred = []
    ms.startup()  # startup loads files before the UI, so it never asks
    for fn in b.deferred: fn()
    assert b.dialogs == []

    # 15. Machine D has no internet: it syncs from a copy of the repo in a folder
    drive = os.path.join(tmp, "flashdrive", "maya-prefs-main")
    shutil.copytree(gh._dir(gh.head), drive)
    d = Maya(os.path.join(tmp, "D"), False)
    use(d)
    ms.set_source_folder(drive)
    gh.online = False                        # GitHub must never be needed
    ms.sync(prompt_restart=False)   # first Pull from the panel
    assert "menu_PoseTools.mel" in os.listdir(os.path.join(d.prefs, "markingMenus"))
    assert d.ov["timeSliderTickSize"] == 6
    open(os.path.join(drive, "marking_menus", "menu_FromDrive.mel"), "w").write("// usb")
    assert any("FromDrive" in c for c in ms.sync())
    assert os.path.exists(os.path.join(d.prefs, "markingMenus", "menu_FromDrive.mel"))
    assert ms.sync() == []                    # unchanged folder: nothing to do
    shutil.rmtree(os.path.join(tmp, "flashdrive"))   # drive unplugged
    d.ov["timeSliderTickSize"] = 2
    ms.sync()                                 # still works from the last copy
    assert d.ov["timeSliderTickSize"] == 6
    assert ms.push() == []                    # push is off in folder mode
    ms.set_source_folder(None)
    assert ms.source_folder() is None
    gh.online = True

    # 16. Repo key bindings: runtime commands + keys on a copy of Maya_Default
    e = Maya(os.path.join(tmp, "E"), False)
    use(e)
    gh.online = True
    gh.edit({"scripts/s/splice.mel": b"splice!",
             "hotkeys/bindings.json": json.dumps({
                 "commands": {"cuenin_Splice": {"file": "scripts/s/splice.mel"},
                              "cuenin_ResetMM": {"marking_menu": "menu_cuenin_reset_MM"}},
                 "keys": [{"key": "x", "press": "cuenin_Splice"},
                          {"key": "z", "press": "BreakTangents", "release": "UnifyTangents"},
                          {"key": "a", "shift": True, "press": "cuenin_ResetMM_Press",
                           "release": "cuenin_ResetMM_Release"}]}).encode()})
    ms.sync()
    assert e.hkcur == "AlexKeys"  # the repo's active set gets the keys
    assert e.rtc["cuenin_Splice"]["command"] == "splice!"
    assert "-sh true" in e.rtc["cuenin_ResetMM_Press"]["command"]
    assert "menu_cuenin_reset_MM" in e.rtc["cuenin_ResetMM_Press"]["command"]
    assert e.keys[("AlexKeys", "x", False, False, False, "press")] == "cuenin_SpliceNameCommand"
    assert e.keys[("AlexKeys", "a", True, False, False, "release")] == "cuenin_ResetMM_ReleaseNameCommand"
    assert e.namecmds["cuenin_SpliceNameCommand"] == "cuenin_Splice"
    assert ms.check() == [], ms.check()      # applied once, then quiet
    gh.edit({"scripts/s/splice.mel": b"splice v2"})
    assert any("cuenin_Splice" in c for c in ms.sync())
    assert e.rtc["cuenin_Splice"]["command"] == "splice v2"
    assert not any("cuenin_" in c for c in ms.push(dry_run=True))   # never pushed back
    e.hkcur = "Maya_Default"  # a locked set: the keys go on a copy called cuenin
    p = json.loads(gh.read("prefs.json")); p.pop("active_hotkey_set")
    gh.edit({"prefs.json": json.dumps(p).encode()})
    ms.sync()
    assert e.hkcur == "cuenin" and e.keys[("cuenin", "z", False, False, False, "press")] == "cuenin_BreakTangentsNameCommand"
    assert e.namecmds["cuenin_UnifyTangentsNameCommand"] == "UnifyTangents" and "UnifyTangents" not in e.rtc

    # 18. Local file: export ticked prefs to a .zip, import it on a computer
    #     that never touches GitHub
    use(a)
    zpath = os.path.join(tmp, "out", "prefs.zip")
    ms.export_zip(zpath, only={"marking_menus": True, "hotkeys": True, "settings": True})
    import zipfile
    names = zipfile.ZipFile(zpath).namelist()
    assert "marking_menus/menu_AnimTools.mel" in names and not any(n.startswith("shelves/") for n in names)
    assert "colors.json" not in names and "prefs.json" in names
    f = Maya(os.path.join(tmp, "F"), False)
    use(f)
    gh.online = False
    f.answer = "Later"
    changes = ms.import_zip(zpath, only={"marking_menus": True, "hotkeys": True, "settings": True,
                                         "colors": True, "shelves": True})
    assert changes and os.path.isfile(os.path.join(f.prefs, "markingMenus", "menu_AnimTools.mel"))
    assert not os.listdir(os.path.join(f.prefs, "shelves"))           # not in the zip
    assert f.hkcur == a.hkcur and f.ov["timeSliderTickSize"] == a.ov["timeSliderTickSize"]
    assert f.rgb["graphEditorBackground"] == [0.2, 0.2, 0.2]          # colors not exported
    assert not os.path.isfile(ms._local_state_path()) and not os.path.isdir(ms.repo_cache())
    ms.import_zip(zpath, only={"marking_menus": False, "settings": True}, prompt_restart=False)
    try:
        bad = os.path.join(tmp, "bad.zip")
        zipfile.ZipFile(bad, "w").writestr("../evil.txt", "x")
        ms.import_zip(bad); raise AssertionError("unsafe zip accepted")
    except ValueError:
        pass

    # 19. Shelf icons: pushed with the shelf, which points at them by file
    #     name, and installed into prefs/icons on the other computer
    use(a)
    ms._token = lambda: "tok"
    gh.online = True
    os.makedirs(os.path.join(a.prefs, "icons"))
    open(os.path.join(a.prefs, "icons", "bakeIt.png"), "wb").write(b"\x89PNG\x00")
    full = os.path.join(a.prefs, "icons", "bakeIt.png")
    open(os.path.join(a.prefs, "shelves", "shelf_Anim.mel"), "w").write(
        'shelfButton -image "%s" -image1 "%s" -command "x";\nshelfButton -image "commandButton.png";' % (full, full))
    ms.push()
    assert gh.read("icons/bakeIt.png") == b"\x89PNG\x00"
    shelf = gh.read("shelves/shelf_Anim.mel").decode()
    assert '-image "bakeIt.png" -image1 "bakeIt.png"' in shelf and a.prefs not in shelf
    use(b)
    ms.sync(prompt_restart=False)
    assert open(os.path.join(b.prefs, "icons", "bakeIt.png"), "rb").read() == b"\x89PNG\x00"
    assert ms.check() == []
    use(a)
    assert not [c for c in ms.push(dry_run=True) if "shelves/" in c or "icons/" in c]

    # 20. A token that can't write (403) is reported, not a crash
    def refuse(*a): raise ms.HTTPError("u", 403, "Forbidden", {}, None)
    ms._commit = refuse
    open(os.path.join(a.prefs, "shelves", "shelf_Anim.mel"), "a").write("\n// edit")
    assert ms.push() == [] and ms._push_denied == [403]
    ms._commit = gh.commit

    # 11. No token -> push refuses politely
    gh.online = True
    ms._token = lambda: ""
    assert ms.push() == []
    print("ALL SYNC CHECKS PASSED")
finally:
    shutil.rmtree(tmp)
