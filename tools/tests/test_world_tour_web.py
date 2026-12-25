"""Exercise web export boundaries without starting a browser or an editor."""
import unittest

from tools import world_tour_web as web


class WebPackTest(unittest.TestCase):
    def test_course_payloads_follow_full_source_path(self):
        for resource, owner in {
            "tour/catalog.gdc": "core",
            ".godot/uid_cache.bin": "core",
            "art/guardians/phoenix.glb.import": "core",
            "art/journey/forest.jpg.import": "core",
            "art/sun_drake.glb.import": "core",
            "art/flight/falls.ogg.import": "core",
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
