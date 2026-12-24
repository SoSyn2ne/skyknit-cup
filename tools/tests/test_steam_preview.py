"""Exercise the local SteamPipe writer with an isolated, synthetic ZIP proof."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools import steam_preview as preview


GAME = {
    "DragonRace.exe": b"MZgame",
    "DragonRace.pck": b"GDPCdata",
    "README-ko.md": "드래곤 레이스\n".encode(),
    "GODOT-LICENSE.txt": b"License\n",
    "GODOT-COPYRIGHT.txt": b"Copyright\n",
}


class SteamPreviewTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.game = self.root / "Windows"
        self.proof = self.root / "unpacked-b012345678"
        for folder in self.game, self.proof:
            folder.mkdir()
            for name, data in GAME.items():
                (folder / name).write_bytes(data)
        self.marker = self.root / "tests/unpacked.txt"
        self.marker.parent.mkdir()
        self.marker.write_text(self.proof.name, encoding="utf-8")

    def test_only_templates_without_ids_and_exact_allowlist(self):
        (self.game / "player-save.cfg").write_text("private")
        out = preview.generate(self.root)
        self.assertEqual(out, self.root / "SteamPipe")
        self.assertEqual(set(p.name for p in out.iterdir()), {
            "app_build.vdf.template", "depot_build.vdf.template", "inventory.json", "README-ko.md"})
        app = (out / "app_build.vdf.template").read_text(encoding="utf-8")
        depot = (out / "depot_build.vdf.template").read_text(encoding="utf-8")
        self.assertIn('"AppID" "__STEAM_APP_ID__"', app)
        self.assertIn('"DepotID" "__STEAM_WINDOWS_DEPOT_ID__"', depot)
        self.assertIn('"ContentRoot" "..\\Windows"', app)
        self.assertIn('"Preview" "1"', app)
        self.assertNotIn("SetLive", app)
        self.assertEqual(depot.count('"FileMapping"'), 5)
        self.assertEqual(depot.count('"Recursive" "0"'), 5)
        self.assertNotIn("*", depot)
        self.assertNotIn("player-save", depot)
        self.assertIn("미리보기", (out / "README-ko.md").read_text(encoding="utf-8"))
        data = json.loads((out / "inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(data["files"], [
            dict(name=n, bytes=len(b), sha256=hashlib.sha256(b).hexdigest()) for n,b in GAME.items()])
        for name in GAME:
            self.assertEqual(depot.count(f'"LocalPath" "{name}"'), 1)
        self.assertEqual(preview.generate(self.root), out)

    def test_ids_only_produce_preview_files_in_a_separate_folder(self):
        out = preview.generate(self.root, "831259", "831262")
        app = (out / "app_build.vdf").read_text(encoding="utf-8")
        depot = (out / "depot_build.vdf").read_text(encoding="utf-8")
        self.assertIn('"AppID" "831259"', app)
        self.assertIn('"831262" "depot_build.vdf"', app)
        self.assertIn('"DepotID" "831262"', depot)
        self.assertIn('"ContentRoot" "..\\..\\Windows"', app)
        self.assertEqual((out / "../../Windows").resolve(), self.game)
        self.assertIn('"Preview" "1"', app)
        self.assertNotIn("SetLive", app+depot)
        self.assertNotIn("__STEAM_", app+depot)
        self.assertFalse(list(out.glob("*.exe")))
        self.assertFalse(list(out.glob("*.pck")))

    def test_refuse_partial_ids_or_text_injection(self):
        for pair in (("99",None),(None,"99"),("0","2"),("-1","2"),("２０","9"),
                     ("480","481"),("1","4294967296"),("1",'2" "Preview" "0')):
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                preview.generate(self.root,*pair)
        self.assertFalse((self.root / "SteamPipe").exists())

    def test_unverified_build_cannot_emit_a_mapping(self):
        for folder,name,kind in ((self.game,"DragonRace.pck",b"GDPCchanged"),
                                 (self.proof,"DragonRace.exe",b"wrong")):
            with self.subTest(name=name):
                (folder / name).write_bytes(kind)
                with self.assertRaises(ValueError):
                    preview.generate(self.root)
                (folder / name).write_bytes(GAME[name])
        for folder in self.game,self.proof:
            (folder / "README-ko.md").write_bytes(b"\xff\xfe")
        with self.assertRaises(ValueError):
            preview.generate(self.root)
        self.assertFalse((self.root / "SteamPipe").exists())

    def test_refuse_escaped_proof_and_preserve_existing_files(self):
        for path in ("../Windows",self.game.name,"unpacked-b012345678/.."):
            self.marker.write_text(path,encoding="utf-8")
            with self.assertRaises(ValueError):
                preview.generate(self.root)
        self.marker.write_text(self.proof.name,encoding="utf-8")
        readme = self.root / "SteamPipe/README-ko.md"
        readme.parent.mkdir()
        readme.write_text("unrelated")
        with self.assertRaises(ValueError):
            preview.generate(self.root)
        self.assertEqual(readme.read_text(),"unrelated")


if __name__ == "__main__":
    unittest.main()
