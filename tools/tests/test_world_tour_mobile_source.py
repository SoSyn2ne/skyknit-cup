"""Tiny source-kit fixtures. Never import a real project, build or sign an app."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import stat
from types import SimpleNamespace
from zipfile import ZipFile

from tools import world_tour_mobile_source as kit


PRESETS = b'''[preset.2]
name="iOS"
platform="iOS"
include_filter="art/*/*.bin"
export_filter="all_resources"
[preset.2.options]
application/app_store_team_id=""
application/bundle_identifier="com.skyknit.dragonrace"
icons/icon_1024x1024="res://art/launcher/app.png"
'''


class MobileSourceTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.game = self.repo / "godot"
        self.game.mkdir()
        licenses = self.repo / "artifacts/godot48/templates"
        licenses.mkdir(parents=True)
        for name in ("GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt"):
            (licenses / name).write_text("license", encoding="utf-8")
        for name in kit.REQUIRED:
            self.put(name)
        self.put("project.godot", b'run/main_scene="res://main.tscn"\nconfig/features=PackedStringArray("4.8")')
        self.put("export_presets.cfg", PRESETS)
        self.put("flight.gd", b'var probe = preload("res://lap_probe.gd")')
        self.put("MOBILE-ko.md", "모바일에서 조향".encode())
        self.put("art/launcher/app.png")
        self.put("tour/touch.gd")
        self.put("regions/whale/sea.gdshader")
        self.put("art/lantern/dragon.glb")

    def put(self, name, data=None):
        path = self.game / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if data is None:
            data = {".wav": b"RIFF", ".glb": b"glTF", ".jpg": b"\xff\xd8\xff", ".ogg": b"OggS",
                    ".png": b"\x89PNG\r\n\x1a\n", ".bin": b"\0"}.get(path.suffix,b"source") + b"\n"
        path.write_bytes(data)
        if path.suffix in (".gd", ".gdshader"):
            path.with_name(path.name+".uid").write_text("uid://abw920", encoding="utf-8")
        if path.suffix in kit.MEDIA:
            path.with_name(path.name+".import").write_text(f'[deps]\nsource_file="res://{name}"\n')

    def test_only_release_sources_and_docs(self):
        omit = ("art/dragon.glb", "art/cache/fake.glb", "build/loose.gd", "tests/run.gd",
                "tools/script.gd", "tour/.secret.gd", ".godot/export_credentials.cfg",
                "art/session.p12", "art/old.bin", ".git/store", "save.cfg", "game.apk")
        for name in omit:
            self.put(name)
        path = kit.build(self.repo)
        self.assertEqual(path, self.repo / "artifacts/grand-prix/world-tour/Mobile/DragonRace-iOS-Source.zip")
        with ZipFile(path) as z:
            self.assertIsNone(z.testzip())
            root = "DragonRace-iOS-Source/"
            files = set(z.namelist())
            for name in omit:
                self.assertFalse(any(n.startswith(root+"godot/"+name) for n in files))
            for name in ("default_bus_layout.tres", "art/flight/gate.wav", "art/flight/gate.wav.import",
                         "lap_probe.gd", "tour/touch.gd.uid", "art/lantern/dragon.glb",
                         "art/launcher/app.png.import", "regions/whale/sea.gdshader.uid", "MOBILE-ko.md"):
                self.assertEqual(z.read(root+"godot/"+name), (self.game / name).read_bytes())
            guide = z.read(root+"README-ko.md").decode("utf8")
            for word in ("4.8", "Xcode", "macOS", "IPA", "com.skyknit.dragonrace", "서명"):
                self.assertIn(word, guide)
            self.assertEqual(z.read(root+"GODOT-LICENSE.txt"), b"license")
        self.assertEqual(kit.build(self.repo), path)

    def test_missing_dynamic_flight_clip_rejects_kit(self):
        # FlightAudio builds these paths from the current mount and course.
        for key in ("art/flight/gate.wav", "art/flight/whale.ogg", "art/flight/tiger_b.wav",
                    "art/flight/azure_b.wav", "art/guardians/azure_dragon.glb"):
            pair = (key, key+".import")
            inputs = [(name, path) for name, path in kit.sources(self.game, self.game) if name not in pair]
            with self.subTest(key=key), patch.object(kit, "sources", return_value=inputs):
                with self.assertRaisesRegex(ValueError, "Missing required inputs"):
                    kit.project(self.repo)

    def test_extended_tour_requires_each_course_payload(self):
        self.assertEqual(kit.COURSES[9:], ("whale", "coral", "clockwork"))
        for course in kit.COURSES[10:]:
            with self.subTest(course=course):
                needed = {f"regions/{course}/world.gd", f"regions/{course}/path.gd",
                          f"art/journey/{course}.jpg", f"art/score/{course}.ogg", f"art/flight/{course}.ogg"}
                self.assertFalse(needed - kit.REQUIRED)

    def test_signing_information_never_enters_archive(self):
        for cfg in (PRESETS.replace(b'team_id=""',b'team_id="LOCAL"'),
                    PRESETS+b'keystore/release_password="not-empty"\n',
                    PRESETS+b'api/private_key=""\n',PRESETS+b'export_path="C:/test/app.ipa"\n'):
            self.put("export_presets.cfg",cfg)
            with self.assertRaises(ValueError):
                kit.build(self.repo)
        self.assertFalse(list(self.repo.rglob("*.zip")))

    def test_catches_missing_or_wrong_case_dependency_and_bad_metadata(self):
        for name,data in (("flight.gd",b'load("res://tests/private.gd")'),
                          ("flight.gd",b'load("res://Lap_probe.gd")'),
                          ("tour/touch.gd",b"\xff"),
                          ("art/launcher/app.png.import",b'source_file="res://art/launcher/APP.png"')):
            with self.subTest(name=name):
                path = self.game / name
                saved = path.read_bytes()
                self.put(name,data)
                with self.assertRaises(ValueError):
                    kit.build(self.repo)
                self.put(name,saved)
        (self.game / "lap_probe.gd.uid").unlink()
        with self.assertRaises(ValueError):
            kit.build(self.repo)

    def test_link_is_not_followed(self):
        # Simulate both POSIX links and Windows junctions without requiring
        # permission to create either on the developer's machine.
        original = Path.lstat
        target = self.game / "tour"
        for mode,attrs in ((stat.S_IFLNK,0), (stat.S_IFDIR, stat.FILE_ATTRIBUTE_REPARSE_POINT)):
            link = SimpleNamespace(st_mode=mode,st_file_attributes=attrs)
            with patch.object(Path,"lstat",lambda p:link if p==target else original(p)):
                with self.assertRaises(ValueError):
                    kit.build(self.repo)


if __name__ == "__main__":
    unittest.main()
