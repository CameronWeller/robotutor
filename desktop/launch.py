"""Launch the public desktop or the tutor from the paired research checkout."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("research/tutor", "research/foundation")


def initialize_research(root):
    """Check out missing modules and protect an existing checkout at another revision."""
    status = subprocess.run(
        ["git", "submodule", "status", "--", *MODULES],
        cwd=root, check=True, capture_output=True, text=True,
    ).stdout.splitlines()
    missing = []
    seen = set()
    for line in status:
        path = line[1:].split()[1]
        seen.add(path)
        if line.startswith("-"):
            missing.append(path)
        elif not line.startswith(" "):
            raise ValueError(
                f"{path} differs from the recorded commit. Save your work, then "
                f"run 'git submodule update --init --checkout -- {path}' from the project."
            )
    if seen != set(MODULES):
        raise ValueError("The personal repository must contain both research module pins.")
    if missing:
        subprocess.run(
            ["git", "submodule", "update", "--init", "--checkout", "--", *missing],
            cwd=root, check=True, stdout=sys.stderr,
        )


def research_state(env):
    if "XDG_STATE_HOME" in env:
        return Path(env["XDG_STATE_HOME"])
    if os.name == "nt":
        return Path(env.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    return Path.home() / ("Library/Application Support" if sys.platform == "darwin" else ".local/state")


def launch_research(root, args):
    initialize_research(root)
    tutor = root / "research" / "tutor"
    edition = root / "research" / "foundation" / "research" / "reading" / "foundation.json.gz"
    if not edition.is_file():
        raise ValueError(f"The research edition is missing from the foundation checkout at {edition}.")
    env = os.environ.copy()
    env["ROBOTUTOR_ROOT"] = str(tutor)
    env["ROBOTUTOR_RESEARCH_EDITION"] = str(edition)
    env["CARGO_TARGET_DIR"] = str(Path(env.get("CARGO_TARGET_DIR") or tutor / "lab" / "target").resolve())
    env.pop("ROBOTUTOR_BIN", None)
    env.pop("ROBOTUTOR_LMS_BIN", None)
    if "ROBOTUTOR_WORKSPACE" not in env:
        state = research_state(env) / "robotutor"
        env["ROBOTUTOR_WORKSPACE"] = str(state / "source-search-harness")
        env["XDG_STATE_HOME"] = str(state / "source-search-harness-app")
    env.setdefault("ROBOTUTOR_PORT", "47324")
    if args[:1] == ["--review"]:
        env["ROBOTUTOR_RECALL_REVIEW"] = "1"
        args = args[1:]
    services = tutor / "research" / "graders" / "services.py"
    terminal = args[:1] == ["--terminal"]
    readonly = terminal and len(args) > 1 and args[1] in {
        "--replay","--recall-comparison","--inspect-journal","--pilot-report","--course-catalog"
    }
    if services.is_file():
        env["ROBOTUTOR_COURSE_GRADING"] = "1"
        if not readonly:
            action = "status" if env.get("ROBOTUTOR_GRADER_AUTOSTART") == "0" else "start"
            try:
                checks = subprocess.run([sys.executable, str(services), action], env=env, capture_output=True, text=True)
                states = json.loads(checks.stdout.splitlines()[-1])
            except (IndexError, OSError, ValueError):
                states = {}
            env["ROBOTUTOR_GRADER_STATUS"] = ", ".join(
                name + (" ready" if states.get(key) is True else " unavailable")
                for key,name in (("sympy","SymPy"),("stack","STACK"))
            )
            print(env["ROBOTUTOR_GRADER_STATUS"],file=sys.stderr)
    if terminal:
        manifest, binary = tutor / "lab" / "Cargo.toml", "tutor"
        args = args[1:] or ["--workspace", env["ROBOTUTOR_WORKSPACE"]]
    else:
        for project, name in (("lab", "tutor"), ("lms", "robotutor-lms")):
            subprocess.run(
                ["cargo", "build", "--quiet", "--locked", "--manifest-path",
                 str(tutor / project / "Cargo.toml"), "--bin", name],
                env=env, cwd=tutor, check=True,
            )
        manifest, binary = tutor / "desktop" / "native" / "Cargo.toml", "robotutor-desktop"
    command = ["cargo", "run", "--quiet", "--locked", "--manifest-path", str(manifest),
               "--bin", binary, "--", *args]
    return subprocess.call(command, env=env)


def main(args):
    if args[:1] != ["--research"]:
        launcher = ROOT / ("Robotutor.cmd" if os.name == "nt" else "Robotutor.command")
        return subprocess.call([str(launcher), *args], cwd=ROOT)
    if os.name == "posix":
        os.umask(0o077)
    try:
        if os.name == "posix":
            config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "robotutor"
            for profile in (config / "research.env", config / "pilot.env"):
                if profile.is_file():
                    if os.environ.get("ROBOTUTOR_LOADED_PROFILE") != str(profile):
                        env = dict(os.environ, ROBOTUTOR_LOADED_PROFILE=str(profile))
                        return subprocess.call(
                            ["bash", "-c", 'set -a; source "$1" || exit $?; shift; exec "$@"',
                             "robotutor", str(profile), sys.executable, str(ROOT / "desktop" / "launch.py"), *args],
                            env=env,
                        )
                    break
        return launch_research(ROOT, args[1:])
    except subprocess.CalledProcessError as error:
        if error.stderr:
            print(error.stderr.strip(), file=sys.stderr)
        if error.cmd[0] == "git":
            print("Research startup requires Git access to both private module repositories.", file=sys.stderr)
        return error.returncode
    except FileNotFoundError as error:
        print(f"Research startup needs {error.filename}. Install it or add it to your build PATH.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Research startup failed. {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
