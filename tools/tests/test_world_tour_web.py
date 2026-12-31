"""Exercise web export boundaries without starting a browser or an editor."""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from tools import world_tour_web as web


class WebPackTest(unittest.TestCase):
    def test_course_payloads_follow_full_source_path(self):
        for resource, owner in {
            "tour/catalog.gdc": "core",
            ".godot/uid_cache.bin": "core",
            "art/guardians/phoenix.glb.import": "core",
            "art/guardians/azure_dragon.glb.import": "core",
            "art/journey/forest.jpg.import": "core",
            "art/sun_drake.glb.import": "core",
            "art/flight/falls.ogg.import": "core",
            "art/flight/call_azure.wav.import": "core",
            "art/flight/azure_a.wav.import": "core",
            "art/score/falls.ogg.import": "falls",
            "art/cinder/relief.bin": "lava",
            "art/lantern/dragon.glb.import": "lantern",
            "art/sunrise.ogg.import": "eldorado",
        }.items():
            self.assertEqual(web.owner(resource), owner, resource)
        with self.assertRaises(ValueError):
            web.owner("art/unlisted/unknown.bin")

    def test_multiple_gpu_formats_and_duplicate_basenames(self):
        imports = {
            "art/forest/root.png.import": b'path.s3tc="res://.godot/imported/a.s3tc.ctex"\npath.etc2="res://.godot/imported/a.etc2.ctex"\n',
            "art/falls/root.png.import": b'path="res://.godot/imported/b.ctex"\n',
        }
        mapping = web.import_owners(imports)
        self.assertEqual(mapping, {
            ".godot/imported/a.s3tc.ctex": "forest",
            ".godot/imported/a.etc2.ctex": "forest",
            ".godot/imported/b.ctex": "falls",
        })
        with self.assertRaises(ValueError):
            web.import_owners({"art/falls/bad.png.import": b'path="res://../bad"'})

    def test_only_encoded_albedo_is_linearized(self):
        shader = web.web_shader("""shader_type spatial;
uniform sampler2D stone : source_color, filter_linear;
uniform sampler2D height;
void fragment() {
    vec4 tile = texture(stone, UV);
    vec4 mask = texture(height, UV);
    ALBEDO = tile.rgb * mask.r;
    ALPHA = tile.a;
}""")
        self.assertIn("tile.rgb = tour_linear(tile.rgb);", shader)
        self.assertNotIn("mask.rgb =", shader)
        self.assertIn("ALPHA = tile.a;", shader)

    def test_runtime_loader_accepts_only_the_expected_engine(self):
        line = 'loadPromise = preloader.loadPromise(`${loadPath}.wasm`, size, true);'
        adapted = web.web_runtime("before\n" + line + "\nafter")
        self.assertIn("before\n", adapted)
        self.assertIn(".wasm.bin", adapted)
        self.assertIn("DecompressionStream", adapted)
        self.assertTrue(adapted.endswith("\nafter"))
        for wrong in ("", line * 2):
            with self.assertRaises(ValueError):
                web.web_runtime(wrong)

    def read_version(self, out):
        html = (out / "index.html").read_text(encoding="utf-8")
        script = re.search(r'<script[^>]+id="manifest"[^>]*>(.*?)</script>', html, re.S)
        version = json.loads(script[1])["version"]
        self.assertRegex(version, r"^[a-f0-9]{7}$")
        self.assertEqual(json.loads((out / "version.json").read_text(encoding="utf-8")), {"version": version})
        self.assertNotIn("version.json", (out / "sw.js").read_text(encoding="utf-8"))
        return version

    def test_deployed_tour_uses_the_commit_even_for_identical_assets(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            for name in ("godot.js", *web.WORKLETS):
                (out / name).write_bytes(b"engine")
            workers = []
            for sha in ("A1B2C3D4" * 5, "12345678" * 5):
                with patch.dict("os.environ", GITHUB_SHA=sha):
                    web.publish_shell(out, {}, 1, {"godot.wasm.bin": "0" * 64})
                self.assertEqual(self.read_version(out), sha[:7].lower())
                workers.append((out / "sw.js").read_bytes())
            self.assertNotEqual(*workers)

    @patch.dict("os.environ", GITHUB_SHA="")
    def test_installable_tour_is_self_contained_and_updates_with_the_build(self):
        with TemporaryDirectory() as folder:
            work = Path(folder)
            template = work / "engine.zip"
            with ZipFile(template, "w") as engine:
                for name in web.WORKLETS:
                    engine.writestr(name, "worklet")
                engine.writestr("godot.js", 'preloader.loadPromise(`${loadPath}.wasm`, size, true)')
                engine.writestr("godot.wasm", b"engine")
            for key in ("core", *web.COURSES):
                (work / (key + ".pck")).write_bytes(key.encode())
            out = work / "play"
            with redirect_stdout(StringIO()):
                web.publish(work, template, out)
            version = self.read_version(out)
            html = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('rel="manifest" href="manifest.webmanifest"', html)
            self.assertIn('rel="apple-touch-icon" href="apple-touch-icon.png"', html)
            self.assertNotIn("__TOUR_", html)
            app = json.loads((out / "manifest.webmanifest").read_text(encoding="utf-8"))
            # Relative IDs resolve against the host root. Inherit the subpath from start_url.
            self.assertNotIn("id", app)
            self.assertEqual([app[k] for k in ("start_url", "scope")], ["./"] * 2)
            self.assertEqual(app["display"], "fullscreen")
            self.assertEqual(app["orientation"], "landscape")
            self.assertEqual(app["name"], "드래곤 레이스")
            sizes = {(icon["sizes"], icon["purpose"]) for icon in app["icons"]}
            self.assertTrue({("192x192", "any"), ("512x512", "any"), ("512x512", "maskable")} <= sizes)
            for icon in app["icons"] + [{"src": "apple-touch-icon.png", "sizes": "180x180"}]:
                pixels = (out / icon["src"]).read_bytes()
                self.assertEqual(pixels[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual("%dx%d" % struct.unpack(">II", pixels[16:24]), icon["sizes"])
            worker = (out / "sw.js").read_text(encoding="utf-8")
            self.assertNotIn("__TOUR_", worker)
            for asset in (*web.WORKLETS, "index.html", "godot.js", "manifest.webmanifest"):
                self.assertIn(asset, worker)
            for binary in out.glob("*.bin"):
                self.assertIn(binary.name, worker)
                self.assertIn(hashlib.sha256(binary.read_bytes()).hexdigest(), worker)
            with redirect_stdout(StringIO()):
                with patch.dict("os.environ", GITHUB_SHA="badc0de-invalid"):
                    web.publish(work, template, out)
                self.assertEqual(self.read_version(out), version)
                self.assertEqual(worker, (out / "sw.js").read_text(encoding="utf-8"))
                (work / "forest.pck").write_bytes(b"new forest")
                web.publish(work, template, out)
            self.assertNotEqual(self.read_version(out), version)
            self.assertNotEqual(worker, (out / "sw.js").read_text(encoding="utf-8"))

    def test_new_course_assets_stay_out_of_core_except_postcards_and_flight_audio(self):
        self.assertIn("coral", web.COURSES)
        self.assertIn("clockwork", web.COURSES)
        for key in web.COURSES[10:]:
            with self.subTest(course=key):
                self.assertEqual(web.owner(f"art/{key}/landmark.glb.import"), key)
                self.assertEqual(web.owner(f"art/score/{key}.ogg.import"), key)
                self.assertEqual(web.owner(f"art/journey/{key}.jpg.import"), "core")
                self.assertEqual(web.owner(f"art/flight/{key}.ogg.import"), "core")

    def test_web_shader_preserves_data_and_applies_transfer_once(self):
        source = "shader_type spatial;\nvoid fragment(){ALBEDO=COLOR.rgb; EMISSION=vec3(4.); ROUGHNESS=.8;}"
        result = web.web_shader(source)
        self.assertIn("ROUGHNESS=.8;", result)
        self.assertEqual(result.count("ALBEDO = tour_srgb(ALBEDO)"), 1)
        self.assertEqual(result.count("EMISSION = tour_srgb(EMISSION)"), 1)
        self.assertNotIn("COLOR = tour_srgb", result)
        sky = web.web_shader("shader_type sky;\nvoid sky() { COLOR = vec3(5.); }")
        self.assertIn("COLOR = tour_srgb(COLOR)", sky)
        self.assertNotIn("ALBEDO", sky)
        with self.assertRaises(ValueError):
            web.web_shader("shader_type spatial;\nvoid fragment(){ALBEDO=vec3(0.);} void light(){}")
