"""These tests use a fake Win32 API and never launch an application."""
from contextlib import redirect_stderr, redirect_stdout
import io
import unittest
from unittest.mock import Mock, patch

from tools import world_tour_render as render


class RenderTest(unittest.TestCase):
    def plan(self, *options):
        return render.build_command(render.parse_args(list(options)))

    def test_compatibility_previews_are_never_benchmarks_or_videos(self):
        self.assertIn("opengl3", self.plan("profile", "paper").argv)
        self.assertIn("opengl3", self.plan("series", "colour", "--draft").argv)
        self.assertIn("vulkan", self.plan("series", "final").argv)
        self.assertIn("d3d12", self.plan("shots", "cross", "--d3d12").argv)
        for mode in ("benchmark", "movie", "capture"):
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                self.plan(mode, "output", "--draft")

    def test_private_staging_requires_explicit_layout_preview(self):
        cmd = self.plan("series", "stone", "--course", "dunes", "--draft", "--staged")
        self.assertEqual(cmd.cwd, render.TOUR / "qa/preview-dunes")
        self.assertIn("opengl3", cmd.argv)
        self.assertIn("Dummy", cmd.argv)
        self.assertIn(str(cmd.cwd), cmd.argv)
        low = self.plan("series","sky","--draft","--staged","--angle")
        self.assertIn("opengl3_angle",low.argv)
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            self.plan("series","bad","--angle")
        for args in (["series","x"],["capture","x"],["movie","x"],["benchmark","x"],["series","x","--draft","--packed"]):
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                self.plan(*args, "--staged")

    def test_hash_checked_unpacked_folder(self):
        with patch.object(render.Path, "read_text", return_value="unpacked-abcdefa876"):
            cmd = self.plan("benchmark", "unzip", "--unpacked")
            self.assertEqual(cmd.cwd, render.TOUR / "unpacked-abcdefa876")
            self.assertEqual(cmd.argv[0], str(cmd.cwd / "DragonRace.exe"))
            self.assertIn("Dummy", cmd.argv)
        with patch.object(render.Path, "read_text", return_value="../bin"):
            with self.assertRaises(ValueError):
                self.plan("benchmark", "unsafe", "--unpacked")

    def test_source_and_packed_scripts(self):
        for action in render.ACTIONS:
            if action in ("benchmark", "capture"):
                continue
            for packed in (False, True):
                with self.subTest(action=action, packed=packed):
                    cmd = self.plan(action, "whales", "--course", "whale", "--scenario", "end",
                                    "--guardian", "ember-phoenix", *(["--packed"] if packed else []))
                    argv = cmd.argv
                    self.assertEqual(argv[0], str(render.EDITOR))
                    self.assertEqual("--main-pack" in argv, packed)
                    self.assertEqual(argv[argv.index("--script") + 1], str(render.SCRIPT))
                    self.assertEqual(argv[argv.index("--fixed-fps") + 1], "30")
                    self.assertEqual(argv[argv.index("--max-fps") + 1], "50")
                    self.assertEqual(argv[argv.index("--audio-driver") + 1], "Dummy")
                    self.assertEqual(argv[argv.index("--") + 1:], [
                        str(cmd.output), action, "--course", "whale",
                        "--guardian", "ember-phoenix", "--scenario", "end"] +
                        (["--board-size", "1280x720"] if action == "board" else []))
                    self.assertEqual(cmd.output, render.TOUR / "renders" / "whales")
                    self.assertEqual(cmd.log.name, action + ".log")

    def test_contact_sheet_keeps_requested_resolution_when_windows_limits_the_surface(self):
        args = self.plan("board", "cast", "--size", "4096x1492", "--scenario", "cast").argv
        self.assertEqual(args[args.index("--board-size") + 1], "4096x1492")

    def test_packed_game_arguments(self):
        for mode in ("benchmark", "capture"):
            cmd = self.plan(mode, "game", "--packed", "--size", "1920x1080")
            argv = cmd.argv
            self.assertEqual(argv[0], str(render.TOUR / "Windows" / "DragonRace.exe"))
            self.assertNotIn("--path", argv)
            self.assertNotIn("--main-pack", argv)
            self.assertNotIn("--script", argv)
            self.assertEqual(argv[argv.index("--audio-driver") + 1], "Dummy")
            self.assertEqual(argv[argv.index("--") + 1:], [
                "--" + mode, str(cmd.output), "--course", "frost", "--guardian", "sunrise-dragon"])
            self.assertGreaterEqual(int(argv[argv.index("--quit-after") + 1]), 7000)
            if mode == "benchmark":
                self.assertNotIn("--fixed-fps", argv)
                self.assertNotIn("--max-fps", argv)
            else:
                self.assertEqual(argv[argv.index("--fixed-fps") + 1], "60")

    def test_bounds_and_labels(self):
        for opts in (["movie", "../foo"], ["movie", "NUL"], ["menu", "q", "--timeout", "0"],
                     ["series", "z", "--size", "0x480"], ["probe", "z", "--scenario", "../test"]):
            with self.subTest(opts=opts), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.plan(*opts)

    def test_completion_requires_a_clean_exit_and_fresh_evidence(self):
        for badlog in ("", "rendering...", "NOT PASS", "PASS\nSCRIPT ERROR: bad",
                       "WARNING: bad\nPASS", "COMPLETE\nFAILED test", "FATAL: error\nPASS"):
            with self.assertRaises(RuntimeError):
                render.check_result(0, badlog)
        with self.assertRaises(RuntimeError):
            render.check_result(2, "PASS")
        render.check_result(0, "some notes\nPASS menu")
        render.check_result(0, "COMPLETE --capture time=88 recoveries=0")

    def test_dry_run(self):
        with patch.object(render, "run_isolated") as launch, redirect_stdout(io.StringIO()):
            render.main(["movie", "sample", "--dry-run"])
            launch.assert_not_called()

    def test_rejects_failed_query_and_live_desktop(self):
        for query_result in [False, True]:
            win = Mock()
            win.create.return_value = 42
            win.info.return_value = query_result  # No FALSE write to UOI_IO, so assume live.
            with self.assertRaises(RuntimeError):
                render.run_isolated(self.plan("movie", "safe"), 5, win)
            win.launch.assert_not_called()
            win.close_desktop.assert_called_once_with(42)

    def test_fake_hidden_launch_and_timeout(self):
        cmd = self.plan("capture", "safe", "--packed")
        win = Mock()
        win.create.return_value = 42

        def check_info(handle, index, value, *_):
            self.assertEqual((handle, index), (42, 6))
            value._obj.value = False
            return True

        def launch(exe, argv, _a, _b, inherit, flags, env, cwd, startup, process):
            self.assertEqual(exe, cmd.argv[0])
            self.assertFalse(inherit)
            self.assertEqual(startup._obj.desktop, win.create.call_args.args[0])
            self.assertEqual((startup._obj.flags, startup._obj.show), (1, 0))
            self.assertEqual(flags & 0x08004400, 0x08004400)
            self.assertIn("APPDATA=" + str(cmd.output / ".private"), "".join(env))
            process._obj.proc, process._obj.thread = 70, 71
            return True

        win.info.side_effect = check_info
        win.launch.side_effect = launch
        win.wait.side_effect = [258, 0]
        with redirect_stdout(io.StringIO()), self.assertRaises(TimeoutError):
            render.run_isolated(cmd, 2, win)
        self.assertEqual(win.wait.call_args_list[0].args, (70, 2000))
        win.stop.assert_called_once_with(70, 2)
        win.close_desktop.assert_called_once_with(42)
        self.assertEqual([c.args[0] for c in win.release.call_args_list], [71, 70])
