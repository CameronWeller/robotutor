import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from desktop import launch


class ResearchLaunchTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.tutor = self.root / "research" / "tutor"
        self.tutor.mkdir(parents=True)
        self.edition = self.root / "research" / "foundation" / "research" / "reading" / "foundation.json.gz"
        self.edition.parent.mkdir(parents=True)
        self.edition.touch()
        self.pinned = "".join(f" {'a' * 40} {path}\n" for path in launch.MODULES)

    @patch("desktop.launch.subprocess.run")
    def test_fetches_only_missing_pin_and_overrides_optional_update_policy(self, run):
        status = self.pinned.replace(f" {'a' * 40} research/foundation", f"-{'a' * 40} research/foundation")
        run.return_value = subprocess.CompletedProcess([], 0, status)
        launch.initialize_research(self.root)
        self.assertEqual(run.call_count, 2)
        self.assertIs(run.call_args.kwargs["stdout"], sys.stderr)
        self.assertEqual(run.call_args.args[0],
                         ["git", "submodule", "update", "--init", "--checkout", "--", "research/foundation"])

    @patch("desktop.launch.subprocess.run")
    def test_keeps_checkout_at_another_revision_available_for_recovery(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, "+" + self.pinned[1:])
        with self.assertRaisesRegex(ValueError, "research/tutor differs"):
            launch.initialize_research(self.root)
        self.assertEqual(run.call_count, 1)

    @patch("desktop.launch.subprocess.call", return_value=7)
    @patch("desktop.launch.subprocess.run")
    def test_terminal_uses_paired_sources_and_forwards_each_argument(self, run, call):
        run.return_value = subprocess.CompletedProcess([], 0, self.pinned)
        old_install = {"ROBOTUTOR_ROOT": "earlier", "ROBOTUTOR_RESEARCH_EDITION": "earlier.gz",
                       "ROBOTUTOR_BIN": "old-tutor", "ROBOTUTOR_LMS_BIN": "old-lms"}
        with patch.dict(os.environ, old_install):
            result = launch.launch_research(self.root, ["--terminal", "--workspace", "lesson folder"])
        self.assertEqual(result, 7)
        self.assertEqual(call.call_args.args[0][-5:], ["--bin", "tutor", "--", "--workspace", "lesson folder"])
        self.assertIn(str(self.tutor / "lab" / "Cargo.toml"), call.call_args.args[0])
        env = call.call_args.kwargs["env"]
        self.assertEqual(env["ROBOTUTOR_ROOT"], str(self.tutor))
        self.assertEqual(env["ROBOTUTOR_RESEARCH_EDITION"], str(self.edition))
        self.assertNotIn("ROBOTUTOR_BIN", env)
        self.assertNotIn("ROBOTUTOR_LMS_BIN", env)
        self.assertEqual(run.call_count, 1)

    @patch("desktop.launch.subprocess.call", return_value=0)
    @patch("desktop.launch.subprocess.run")
    def test_default_terminal_reopens_the_desktop_research_profile(self, run, call):
        run.return_value = subprocess.CompletedProcess([], 0, self.pinned)
        with patch.dict(os.environ, {"XDG_STATE_HOME": str(self.root / "state")}, clear=True):
            launch.launch_research(self.root, ["--terminal"])
        env = call.call_args.kwargs["env"]
        profile = str(self.root / "state" / "robotutor" / "source-search-harness")
        self.assertEqual(call.call_args.args[0][-2:], ["--workspace", profile])
        self.assertEqual(env["ROBOTUTOR_WORKSPACE"], profile)
        self.assertEqual(env["ROBOTUTOR_PORT"], "47324")

    @patch("desktop.launch.subprocess.call", return_value=0)
    @patch("desktop.launch.subprocess.run")
    def test_desktop_builds_both_workers_from_the_same_checkout(self, run, call):
        run.return_value = subprocess.CompletedProcess([], 0, self.pinned)
        launch.launch_research(self.root, ["fiction.jsonl"])
        builds = [c.args[0] for c in run.call_args_list[1:]]
        self.assertEqual([cmd[-1] for cmd in builds], ["tutor", "robotutor-lms"])
        self.assertTrue(all("--locked" in cmd for cmd in builds))
        self.assertEqual(call.call_args.args[0][-4:], ["--bin", "robotutor-desktop", "--", "fiction.jsonl"])

    @patch("desktop.launch.subprocess.call")
    @patch("desktop.launch.subprocess.run")
    def test_requires_a_readable_edition_before_building(self, run, call):
        self.edition.unlink()
        run.return_value = subprocess.CompletedProcess([], 0, self.pinned)
        with self.assertRaisesRegex(ValueError, "edition is missing"):
            launch.launch_research(self.root, ["--terminal"])
        call.assert_not_called()
        self.assertEqual(run.call_count, 1)

    @patch("desktop.launch.subprocess.call", return_value=0)
    @patch("desktop.launch.subprocess.run")
    def test_ordinary_public_launch_passes_arguments_without_querying_git(self, run, call):
        launch.main(["--rebuild"])
        self.assertEqual(call.call_args.args[0][1:], ["--rebuild"])
        self.assertEqual(call.call_args.kwargs["cwd"], launch.ROOT)
        run.assert_not_called()

    @unittest.skipUnless(os.name == "posix", "Local build profiles are a Unix launcher feature")
    @patch("desktop.launch.launch_research", return_value=0)
    @patch("desktop.launch.subprocess.call", return_value=0)
    def test_local_build_profile_loads_once_and_preserves_arguments(self, call, start):
        config = self.root / "robotutor"
        config.mkdir()
        (config / "pilot.env").touch()
        profile = config / "research.env"
        profile.touch()
        args = ["--research", "--terminal", "--workspace", "two words"]
        with patch("desktop.launch.os.umask"), patch.dict(os.environ, {"XDG_CONFIG_HOME": str(self.root)}, clear=True):
            launch.main(args)
            self.assertIn(str(profile), call.call_args.args[0])
            self.assertEqual(call.call_args.args[0][-len(args):], args)
            self.assertEqual(call.call_args.kwargs["env"]["ROBOTUTOR_LOADED_PROFILE"], str(profile))
            os.environ["ROBOTUTOR_LOADED_PROFILE"] = str(profile)
            launch.main(args)
            start.assert_called_once_with(launch.ROOT, args[1:])
        self.assertEqual(call.call_count, 1)
