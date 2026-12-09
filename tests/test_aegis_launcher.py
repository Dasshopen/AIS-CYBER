import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import aegis


class FakeRunner:
    def __init__(self):
        self.runs = []
        self.captures = []
        self.capture_results = {}

    def run(self, args, *, interactive=False):
        self.runs.append((list(args), interactive))
        return 0

    def capture(self, args):
        command = list(args)
        self.captures.append(command)
        key = tuple(command)
        return self.capture_results.get(
            key,
            subprocess.CompletedProcess(command, 1, "", ""),
        )


class LauncherTests(unittest.TestCase):
    def make_launcher(self, answers=()):
        iterator = iter(answers)
        output = io.StringIO()
        pages = []
        console = aegis.Console(
            input_fn=lambda prompt: next(iterator),
            stream=output,
            pager=pages.append,
            color=False,
        )
        runner = FakeRunner()
        return aegis.AegisLauncher(console=console, runner=runner), runner, output, pages

    def training_command(self, *args):
        return [sys.executable, str(aegis.TRAINING), *args]

    def aisctl_command(self, *args):
        return [sys.executable, str(aegis.AISCTL), *args]

    def test_mission_catalog_matches_existing_five_exercises(self):
        self.assertEqual(list(aegis.MISSIONS), ["1", "2", "3", "4", "5"])
        for mission in aegis.MISSIONS.values():
            self.assertTrue((aegis.ROOT / "exercises" / mission.directory / "README.md").is_file())

    def test_status_uses_existing_verify_command(self):
        launcher, runner, _, _ = self.make_launcher()
        launcher.laboratory_status()
        self.assertIn((self.aisctl_command("verify"), False), runner.runs)
        self.assertTrue(any(command[0] == "docker" and command[-1] == "ps" for command, _ in runner.runs))

    def test_enable_prepares_missing_runtime_then_enables(self):
        launcher, runner, _, _ = self.make_launcher(["yes"])
        with patch.object(launcher, "training_enabled", return_value=False), patch.object(
            launcher, "training_prepared", return_value=False
        ):
            self.assertTrue(launcher.enable_training())
        self.assertEqual(
            runner.runs,
            [
                (self.training_command("prepare", "--apply"), False),
                (self.training_command("enable", "--apply"), False),
            ],
        )

    def test_enable_does_not_prepare_existing_runtime(self):
        launcher, runner, _, _ = self.make_launcher(["y"])
        with patch.object(launcher, "training_enabled", return_value=False), patch.object(
            launcher, "training_prepared", return_value=True
        ):
            self.assertTrue(launcher.enable_training())
        self.assertEqual(runner.runs, [(self.training_command("enable", "--apply"), False)])

    def test_segmentation_start_arms_session_then_opens_player_shell(self):
        launcher, runner, _, _ = self.make_launcher()
        mission = aegis.MISSIONS["3"]
        with patch.object(launcher, "enable_training", return_value=True):
            launcher.start_mission(mission)
        self.assertEqual(
            runner.runs,
            [
                (self.training_command("start-03"), False),
                (self.training_command("shell"), True),
            ],
        )

    def test_database_start_requires_confirmation_and_opens_database_shell(self):
        launcher, runner, _, _ = self.make_launcher(["yes"])
        launcher.start_mission(aegis.MISSIONS["4"])
        self.assertEqual(
            runner.runs,
            [
                (self.training_command("database-start", "--apply"), False),
                (self.training_command("database-shell"), True),
            ],
        )

    def test_validators_use_existing_training_commands(self):
        launcher, runner, _, _ = self.make_launcher()
        launcher.validate_mission(aegis.MISSIONS["3"])
        launcher.validate_mission(aegis.MISSIONS["5"])
        self.assertEqual(
            runner.runs,
            [
                (self.training_command("validate-03"), False),
                (self.training_command("validate-05"), False),
            ],
        )

    def test_solution_requires_confirmation(self):
        launcher, _, _, pages = self.make_launcher(["no", "yes"])
        mission = aegis.MISSIONS["1"]
        launcher.view_solution(mission)
        self.assertEqual(pages, [])
        launcher.view_solution(mission)
        self.assertIn("Operator solution", pages[0])

    def test_global_reset_uses_only_existing_scoped_resets(self):
        launcher, runner, _, _ = self.make_launcher(["yes"])
        with patch.object(launcher, "training_prepared", return_value=True), patch.object(
            launcher, "training_database_exists", return_value=True
        ):
            launcher.reset_training_environment()
        self.assertEqual(
            runner.runs,
            [
                (self.training_command("reset-session", "--apply"), False),
                (self.training_command("reset-case", "--apply"), False),
                (self.training_command("database-reset", "--apply"), False),
            ],
        )

    def test_invalid_main_selection_then_exit(self):
        launcher, runner, output, _ = self.make_launcher(["invalid", "12"])
        self.assertEqual(launcher.main_menu(), 0)
        self.assertEqual(runner.runs, [])
        self.assertIn("Invalid selection.", output.getvalue())
        self.assertIn(aegis.PORTAL_URL, output.getvalue())

    def test_command_runner_handles_keyboard_interrupt(self):
        output = io.StringIO()
        console = aegis.Console(stream=output, color=False)
        runner = aegis.CommandRunner(console)
        with patch("aegis.subprocess.run", side_effect=KeyboardInterrupt):
            self.assertEqual(runner.run(["example"], interactive=True), 130)
        self.assertIn("Returning to the menu", output.getvalue())

    def test_open_portal_uses_default_browser(self):
        launcher, _, output, _ = self.make_launcher()
        with patch("aegis.webbrowser.open", return_value=True) as opener:
            launcher.open_corporate_portal()
        opener.assert_called_once_with(aegis.PORTAL_URL, new=2)
        self.assertIn("opened in the default browser", output.getvalue())

    def test_open_portal_reports_manual_fallback(self):
        launcher, _, output, _ = self.make_launcher()
        with patch("aegis.webbrowser.open", return_value=False):
            launcher.open_corporate_portal()
        self.assertIn(
            f"Open {aegis.PORTAL_URL} manually",
            output.getvalue(),
        )


if __name__ == "__main__":
    unittest.main()
