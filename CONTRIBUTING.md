# Contributing to Robotutor

## Start with the public checkout

```sh
git clone https://github.com/CameronWeller/robotutor.git
cd robotutor
```

Don't use `--recurse-submodules` for the public contributor setup. The development archive and private research workspace are optional, and write access to this repository does not grant access to them.

## Run the desktop from source

- **macOS:** With Rust/Cargo and Node.js 22.12 or later with npm installed, run `./Robotutor.command`. The launcher builds the desktop and installs its pinned browser dependencies if needed.
- **Windows:** For a native build, install Rust/Cargo and the [MSVC C++ build tools and Windows SDK](https://rust-lang.github.io/rustup/installation/windows-msvc.html).
  - **Before you build:** The [Windows build script](tools/Publish-Windows.ps1) signs the executables. By default it reuses or creates a self-signed `Robotutor Local Development` certificate in your personal certificate store. On managed PCs, the script may also require an approved Podman or Docker engine.
  - **Build this checkout:** From the repository root, run `.\Robotutor.cmd --rebuild` in PowerShell or `Robotutor.cmd --rebuild` in Command Prompt. Without `--rebuild`, the launcher can open a previously installed release.
  - **If Windows blocks a build or launch:** Report the error and run the lab tests below in an approved environment. The launcher switches releases only after each new executable passes its `--version` check.
- **Linux desktop:** Install Rust/Cargo, Node.js 22.12 or later with npm, and the GTK 3 and WebKitGTK 4.1 development libraries. Run `./Robotutor.command` from the repository root. The public launcher builds the course window and installs Electron if needed, even without `--research`. See the [README](README.md) for Chromium sandbox requirements and the [CI workflow](.github/workflows/ci.yml) for the Ubuntu setup.
- **Headless checkout:** With Rust/Cargo installed, start with the [locked lab tests](#check-your-change). You don't need to launch the desktop for this check.

Use the normal launcher without `--research` for a first contributor pass.

A fictional lesson is not an offline mode: the ordinary tutor can call Luna via OpenRouter, even when Astra review is disabled. For a no-model-call review, start with the locked component tests below. Only exercise the live lesson UI using a verified isolated fixture that makes no external model calls; if one is unavailable, report that check as blocked.

## Check your change

Run the locked lab suite and the tests for the component you touched:

```sh
cargo test --locked --manifest-path lab/Cargo.toml --all-targets
# For changes to the native lesson desktop:
cargo test --locked --manifest-path desktop/native/Cargo.toml
# For changes to the native course window (run on a desktop build environment):
cargo test --locked --manifest-path desktop/course-window/Cargo.toml --all-targets
# For LMS changes:
cargo test --locked --manifest-path lms/Cargo.toml
```

For a lesson-reopen review, use a fictional assignment: save a draft, close the lesson, and reopen it. Check whether the lesson, draft, and next action are clear. Report the OS, commit (`git rev-parse --short HEAD`), shortest steps, expected result, and what actually happened. Use fictional data in examples and screenshots.

Keep the first PR small and target `main`. Include what you changed, what you verified, and anything you couldn't test. Update this guide or the README in the same PR if setup, test commands, or contributor access changed. See [AGENTS.md](AGENTS.md) for project-specific rules.
