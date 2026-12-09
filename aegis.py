#!/usr/bin/env python3
"""Interactive operator launcher for the Aegis Industries Cyber Range."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import pydoc
import subprocess
import sys
from typing import Callable, Iterable, Sequence, TextIO
import webbrowser


ROOT = Path(__file__).resolve().parent
AISCTL = ROOT / "tool" / "aisctl.py"
TRAINING = ROOT / "tool" / "training.py"
TRAINING_STATE = ROOT / "runtime" / "training"
PORTAL_URL = "http://localhost:8080"


@dataclass(frozen=True)
class Mission:
    number: str
    title: str
    directory: str
    validator: str | None = None
    resetter: str | None = None
    database: bool = False


MISSIONS = {
    "1": Mission("1", "Network Reconnaissance", "01-network-reconnaissance"),
    "2": Mission("2", "Hidden Corporate Portal", "02-hidden-corporate-portal"),
    "3": Mission(
        "3",
        "Firewall and Network Segmentation",
        "03-firewall-segmentation",
        validator="validate-03",
        resetter="reset-session",
    ),
    "4": Mission(
        "4",
        "Database Security",
        "04-database-security",
        resetter="database-reset",
        database=True,
    ),
    "5": Mission(
        "5",
        "SOC and Incident Investigation",
        "05-incident-investigation",
        validator="validate-05",
        resetter="reset-case",
    ),
}


class Palette:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    CYAN = "\033[36m"
    BLUE = "\033[34m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    RED = "\033[31m"
    DIM = "\033[2m"


class Console:
    """Small terminal abstraction that keeps the launcher unit-testable."""

    def __init__(
        self,
        *,
        input_fn: Callable[[str], str] = input,
        stream: TextIO = sys.stdout,
        pager: Callable[[str], object] = pydoc.pager,
        color: bool | None = None,
    ) -> None:
        self.input_fn = input_fn
        self.stream = stream
        self.pager_fn = pager
        self.color = (
            bool(getattr(stream, "isatty", lambda: False)())
            and "NO_COLOR" not in os.environ
            if color is None
            else color
        )

    def styled(self, text: str, *styles: str) -> str:
        if not self.color or not styles:
            return text
        return "".join(styles) + text + Palette.RESET

    def write(self, text: str = "", *styles: str) -> None:
        print(self.styled(text, *styles), file=self.stream)

    def info(self, text: str) -> None:
        self.write(f"[i] {text}", Palette.CYAN)

    def success(self, text: str) -> None:
        self.write(f"[+] {text}", Palette.GREEN)

    def warning(self, text: str) -> None:
        self.write(f"[!] {text}", Palette.YELLOW)

    def error(self, text: str) -> None:
        self.write(f"[-] {text}", Palette.RED)

    def prompt(self, text: str) -> str | None:
        try:
            return self.input_fn(self.styled(text, Palette.CYAN, Palette.BOLD)).strip()
        except (KeyboardInterrupt, EOFError):
            self.write()
            return None

    def confirm(self, text: str) -> bool:
        answer = self.prompt(f"{text} [y/N]: ")
        return answer is not None and answer.lower() in {"y", "yes"}

    def page(self, path: Path) -> bool:
        try:
            content = path.read_text(encoding="utf-8")
        except OSError as exc:
            self.error(f"Cannot read {path.relative_to(ROOT)}: {exc}")
            return False
        self.pager_fn(content)
        return True

    def banner(self) -> None:
        self.write("╔══════════════════════════════════════════════════════════════╗", Palette.BLUE)
        self.write("║              AEGIS INDUSTRIES CYBER RANGE                  ║", Palette.CYAN, Palette.BOLD)
        self.write("║       Secure Infrastructure Administration Laboratory      ║", Palette.BLUE)
        self.write("╚══════════════════════════════════════════════════════════════╝", Palette.BLUE)
        self.write("Operator console • Local authorized training only", Palette.DIM)


class CommandRunner:
    """Execute operator commands without using a shell."""

    def __init__(self, console: Console) -> None:
        self.console = console

    def run(self, args: Sequence[str], *, interactive: bool = False) -> int:
        self.console.info("Running: " + self._display(args))
        try:
            if interactive:
                return subprocess.run(list(args), cwd=ROOT, check=False).returncode
            result = subprocess.run(
                list(args),
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
        except KeyboardInterrupt:
            self.console.warning("Command interrupted. Returning to the menu.")
            return 130
        except OSError as exc:
            self.console.error(f"Unable to start command: {exc}")
            return 127

        if result.stdout:
            self.console.write(result.stdout.rstrip())
        if result.stderr:
            self.console.write(result.stderr.rstrip(), Palette.RED)
        if result.returncode:
            self.console.error(f"Command exited with status {result.returncode}.")
        return result.returncode

    def capture(self, args: Sequence[str]) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                list(args),
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError as exc:
            return subprocess.CompletedProcess(list(args), 127, "", str(exc))

    @staticmethod
    def _display(args: Sequence[str]) -> str:
        rendered = [Path(arg).name if arg in {str(AISCTL), str(TRAINING)} else arg for arg in args]
        return " ".join(rendered)


class AegisLauncher:
    def __init__(
        self,
        *,
        console: Console | None = None,
        runner: CommandRunner | None = None,
    ) -> None:
        self.console = console or Console()
        self.runner = runner or CommandRunner(self.console)
        self.python = sys.executable or "python3"

    def tool(self, tool: Path, *args: str, interactive: bool = False) -> bool:
        return self.runner.run(
            [self.python, str(tool), *args],
            interactive=interactive,
        ) == 0

    def training(self, *args: str, interactive: bool = False) -> bool:
        return self.tool(TRAINING, *args, interactive=interactive)

    def aisctl(self, *args: str) -> bool:
        return self.tool(AISCTL, *args)

    def training_enabled(self) -> bool:
        result = self.runner.capture(
            [
                "docker",
                "inspect",
                "ais-dmz-web",
                "--format",
                '{{index .Config.Labels "com.docker.compose.project.config_files"}}',
            ]
        )
        return result.returncode == 0 and "compose.training.yaml" in result.stdout

    def training_database_exists(self) -> bool:
        return self.runner.capture(["docker", "inspect", "ais-training-db"]).returncode == 0

    @staticmethod
    def training_prepared() -> bool:
        return (
            (TRAINING_STATE / "case" / "manifest.json").is_file()
            and (TRAINING_STATE / "results").is_dir()
        )

    def enable_training(self) -> bool:
        if self.training_enabled():
            if not self.training_prepared():
                self.console.error("Training containers are active but runtime preparation is incomplete.")
                return False
            self.console.success("Training mode is already enabled.")
            return True

        if not self.console.confirm(
            "Enabling training may recreate Nginx and the audit workstation, causing a short interruption. Continue?"
        ):
            self.console.warning("Training enable cancelled.")
            return False

        if not self.training_prepared():
            if not self.training("prepare", "--apply"):
                return False
        if self.training("enable", "--apply"):
            self.console.success("Training mode enabled.")
            return True
        return False

    def disable_training(self) -> bool:
        if not self.training_enabled() and not self.training_database_exists():
            self.console.info("Secure reference mode is already active.")
            return True
        if not self.console.confirm(
            "Disabling training recreates Nginx and the audit workstation and removes the ephemeral training database. Continue?"
        ):
            self.console.warning("Training disable cancelled.")
            return False
        if self.training("disable", "--apply"):
            self.console.success("Secure reference mode restored.")
            return True
        return False

    def laboratory_status(self) -> None:
        self.console.write("\nLaboratory status", Palette.BOLD, Palette.BLUE)
        self.aisctl("verify")
        self.runner.run(
            [
                "docker",
                "compose",
                "--project-directory",
                str(ROOT),
                "-p",
                "ais-lab",
                "-f",
                str(ROOT / "compose.yaml"),
                "ps",
            ]
        )
        mode = "training" if self.training_enabled() else "secure reference"
        database = "present" if self.training_database_exists() else "absent"
        self.console.info(f"Mode: {mode}; ephemeral training database: {database}.")

    def open_corporate_portal(self) -> None:
        self.console.info(f"Opening corporate portal: {PORTAL_URL}")
        try:
            opened = webbrowser.open(PORTAL_URL, new=2)
        except (OSError, webbrowser.Error) as exc:
            self.console.warning(f"Could not start a browser: {exc}")
            opened = False
        if opened:
            self.console.success("Corporate portal opened in the default browser.")
        else:
            self.console.warning(
                f"Browser launch was unavailable. Open {PORTAL_URL} manually."
            )

    def reset_training_environment(self) -> None:
        if not self.console.confirm(
            "Reset session metadata and the synthetic SOC case, and recreate the ephemeral training database if it exists?"
        ):
            self.console.warning("Training reset cancelled.")
            return

        ok = self.training("reset-session", "--apply")
        if self.training_prepared():
            ok = self.training("reset-case", "--apply") and ok
        else:
            ok = self.training("prepare", "--apply") and ok
        if self.training_database_exists():
            ok = self.training("database-reset", "--apply") and ok
        if ok:
            self.console.success("Training environment reset with existing scoped mechanisms.")

    def start_mission(self, mission: Mission) -> None:
        if mission.database:
            if not self.console.confirm(
                "Starting Database Security may build or recreate only the ephemeral networkless training database. Continue?"
            ):
                self.console.warning("Mission start cancelled.")
                return
            if self.training("database-start", "--apply"):
                self.training("database-shell", interactive=True)
            return

        if not self.enable_training():
            return
        if mission.number == "3" and not self.training("start-03"):
            return
        self.training("shell", interactive=True)

    def validate_mission(self, mission: Mission) -> None:
        if not mission.validator:
            self.console.info("This mission uses manual evidence review and has no operator validator.")
            return
        if self.training(mission.validator):
            self.console.success(f"{mission.title} validation completed.")

    def reset_mission(self, mission: Mission) -> None:
        if not mission.resetter:
            self.console.info("This mission uses static resources and needs no reset.")
            return
        descriptions = {
            "reset-session": "Remove only Exercise 03 session metadata and its result file?",
            "database-reset": "Recreate only the ephemeral training database and discard its exercise data?",
            "reset-case": "Regenerate the deterministic synthetic SOC case files?",
        }
        if not self.console.confirm(descriptions[mission.resetter]):
            self.console.warning("Mission reset cancelled.")
            return
        if self.training(mission.resetter, "--apply"):
            self.console.success(f"{mission.title} reset completed.")

    def mission_document(self, mission: Mission, name: str) -> None:
        self.console.page(ROOT / "exercises" / mission.directory / name)

    def view_solution(self, mission: Mission) -> None:
        if self.console.confirm("The solution contains spoilers. Display it?"):
            self.mission_document(mission, "solution.md")
        else:
            self.console.info("Solution hidden.")

    def mission_menu(self, mission: Mission) -> None:
        while True:
            self.console.write(f"\nMission {mission.number}: {mission.title}", Palette.BOLD, Palette.BLUE)
            actions: list[tuple[str, Callable[[], None]]] = [
                ("Start mission", lambda: self.start_mission(mission)),
                ("Read instructions", lambda: self.mission_document(mission, "README.md")),
                ("View progressive hints", lambda: self.mission_document(mission, "hints.md")),
            ]
            if mission.validator:
                actions.append(("Validate mission", lambda: self.validate_mission(mission)))
            actions.append(("View solution", lambda: self.view_solution(mission)))
            if mission.resetter:
                actions.append(("Reset mission", lambda: self.reset_mission(mission)))
            actions.append(("Back to main menu", lambda: None))

            for index, (label, _) in enumerate(actions, 1):
                self.console.write(f"  {index}. {label}")
            choice = self.console.prompt("Select an option: ")
            if choice is None:
                self.console.info("Returning to the main menu.")
                return
            if not choice.isdigit() or not 1 <= int(choice) <= len(actions):
                self.console.warning("Invalid selection.")
                continue
            if int(choice) == len(actions):
                return
            actions[int(choice) - 1][1]()

    def documentation_menu(self) -> None:
        documents = [
            ("Project README", ROOT / "README.md"),
            ("Operations guide", ROOT / "documentation" / "operations.md"),
            ("Validation record", ROOT / "documentation" / "validation.md"),
            ("Exercise index", ROOT / "exercises" / "README.md"),
        ]
        while True:
            self.console.write("\nDocumentation and help", Palette.BOLD, Palette.BLUE)
            for index, (label, _) in enumerate(documents, 1):
                self.console.write(f"  {index}. {label}")
            self.console.write(f"  {len(documents) + 1}. Back to main menu")
            choice = self.console.prompt("Select an option: ")
            if choice is None:
                return
            if choice.isdigit() and 1 <= int(choice) <= len(documents):
                self.console.page(documents[int(choice) - 1][1])
            elif choice == str(len(documents) + 1):
                return
            else:
                self.console.warning("Invalid selection.")

    def main_menu(self) -> int:
        while True:
            self.console.banner()
            options: list[tuple[str, Callable[[], None] | None]] = [
                *[(mission.title, lambda m=mission: self.mission_menu(m)) for mission in MISSIONS.values()],
                ("Open corporate web portal", self.open_corporate_portal),
                ("Laboratory status", self.laboratory_status),
                ("Enable training mode", self.enable_training),
                ("Disable training mode", self.disable_training),
                ("Reset training environment", self.reset_training_environment),
                ("Documentation and help", self.documentation_menu),
                ("Exit", None),
            ]
            self.console.write(f"Corporate portal: {PORTAL_URL}", Palette.GREEN)
            self.console.write("\nMain menu", Palette.BOLD, Palette.BLUE)
            for index, (label, _) in enumerate(options, 1):
                self.console.write(f"  {index:>2}. {label}")
            choice = self.console.prompt("Select an option: ")
            if choice is None:
                self.console.info("Interrupted. Exiting safely.")
                return 130
            if not choice.isdigit() or not 1 <= int(choice) <= len(options):
                self.console.warning("Invalid selection.")
                continue
            action = options[int(choice) - 1][1]
            if action is None:
                self.console.success("Goodbye.")
                return 0
            action()


def main(argv: Iterable[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments:
        if arguments in (["-h"], ["--help"]):
            print("Usage: python3 aegis.py\n\nInteractive Aegis Industries Cyber Range operator console.")
            return 0
        print("Usage: python3 aegis.py", file=sys.stderr)
        return 2
    return AegisLauncher().main_menu()


if __name__ == "__main__":
    raise SystemExit(main())
