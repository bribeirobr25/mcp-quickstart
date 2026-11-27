# 00 — Prepare your development environment

This guide starts from an empty development environment. No API key, paid hosting, or AI inference API is needed for the local example. The official documentation connectivity exercise in [01](01-connectivity.md) is optional and depends on your ChatGPT account's capabilities.

## 1. Open a terminal

- macOS: open Terminal using Spotlight.
- Linux: open your distribution's terminal application.
- Windows: open PowerShell. The Windows commands below use PowerShell, not Command Prompt.

Enter each command separately. Stop if a command fails. Do not copy the shell prompt or output into the next command.

On macOS/Linux, `pwd` shows your current directory, `ls` lists its contents, and `cd` changes directory. On Windows, the corresponding PowerShell commands are `Get-Location`, `Get-ChildItem`, and `Set-Location` (or `cd`). `cd ..` moves up one directory on all three platforms.

## 2. Check Python and Git

Python 3.12 is recommended for this reference. Python 3.12.3 and MCP SDK 1.30.0 were used in the recorded macOS integration test. Prefer a supported, security-patched Python 3.12 release for new installations. Other platforms and versions are guidance, not independently verified results.

### macOS and Linux

```sh
python3 --version
git --version
```

A default `python3` may point to an older interpreter even when a newer one is installed. Check alternatives before installing anything:

```sh
for v in python3.14 python3.13 python3.12 python3.11 python3.10; do
  command -v "$v" >/dev/null && "$v" --version
done
```

An empty result means none of these executable names was found on your PATH. If Python 3.12 is available, use `python3.12` explicitly in the following steps. Do not replace the operating system's Python.

### Windows

```powershell
py --list
py -3.12 --version
git --version
```

If the Python launcher is unavailable, try `python --version`. Use the launcher or executable that actually reports Python 3.12.

## 3. Install missing prerequisites only

Skip this section for tools already available.

### macOS

Check whether Homebrew is installed:

```sh
brew --version
```

If available, install only missing tools:

```sh
brew install python@3.12
brew install git
```

If Homebrew is missing, follow its official installation instructions at <https://brew.sh/> and its printed PATH setup instructions. Alternatively, install Python from <https://www.python.org/downloads/macos/> and Git using <https://git-scm.com/install/mac>. Open a new terminal if necessary and recheck versions.

### Linux

For Ubuntu 24.04, the standard distribution repositories provide Python 3.12:

```sh
sudo apt update
sudo apt install python3.12 python3.12-venv git
```

For other distributions or releases, use the distribution's trusted package manager or the official Python installation documentation at <https://www.python.org/downloads/>. Package names and availability vary. Do not replace system Python or add an untrusted package repository merely to satisfy this tutorial.

### Windows

Install Python 3.12 from <https://www.python.org/downloads/windows/> and Git from <https://git-scm.com/install/windows>. Enable the Python launcher if offered by the installer. Reopen PowerShell and repeat the version checks. If only `python` works, substitute it for `py -3.12` after confirming its version.

## 4. Obtain the source and navigate to the example

On the repository's GitHub page, select **Code** and copy the HTTPS clone URL. In a terminal, navigate to a directory where you want to keep this independent example. The following URL is intentionally a placeholder; replace it with the copied URL before running the command:

```sh
git clone REPOSITORY_HTTPS_URL mcp-quickstart
cd mcp-quickstart
cd examples/python
```

Alternatively, download the repository ZIP from **Code > Download ZIP**, extract it, and open a terminal in its extracted root before running `cd examples/python`. Do not extract a ZIP inside an unrelated project.

Use `ls` (macOS/Linux) or `Get-ChildItem` (Windows) to confirm that `server.py`, `requirements.txt`, `test_ping.py` and `test_transport.py` are present. If not, check your current directory. Paths containing spaces must be quoted.

## 5. Create and activate an isolated environment

### macOS and Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python --version
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

If PowerShell blocks the activation script, do not weaken machine-wide execution policy. You can use the environment's interpreter directly instead:

```powershell
.\.venv\Scripts\python.exe --version
```

In that case, replace `python` in subsequent commands with `.\.venv\Scripts\python.exe` in each terminal. The version should report Python 3.12.x. Activation usually adds `(.venv)` to the prompt, but the version check is more important.

## 6. Install and verify dependencies

From `examples/python`, using the isolated interpreter:

```sh
python -m pip install -r requirements.txt
python -m pip show mcp
python -m pip check
```

The installation requires network access to the configured package index. The example uses a version range; the recorded test resolved MCP 1.30.0. An optional SDK-only pin is described in [02](02-local-server.md). A pip update notice alone is not an installation failure. Do not use `sudo pip` or install into system Python.

## 7. Run the first tests

```sh
python -m unittest -v test_ping
```

Expected: two tests and `OK`. Next, start the local server:

```sh
python server.py
```

Leave that terminal open. In a second terminal, navigate to the same `examples/python` directory, activate the existing `.venv` (do not recreate it), and run:

```sh
python test_transport.py
```

Expected: two PONG responses with different proof IDs and `Local MCP transport check passed.` Compare both responses against the server stdout records as described in [03](03-testing.md). Stop the server with Ctrl+C. Run `deactivate` in activated terminals when finished.

## Troubleshooting and safety

- Command not found: reopen the terminal after installation and repeat the version checks.
- Wrong Python version: recreate the virtual environment with the intended interpreter, using a fresh environment directory or removing only the disposable `.venv` you created for this example.
- Missing `venv` support on Linux: install the matching distribution venv package.
- Missing requirements file: check the current directory and the extracted or cloned source tree.
- Dependency installation fails: inspect the error, network access and package compatibility before retrying.
- Connection refused: leave the server running and confirm the local endpoint `http://127.0.0.1:8765/mcp`.

Keep the server on loopback. No public exposure, tunnel, credentials, or external service configuration is needed for this exercise. Do not publish terminal prompts, personal paths, real logs, or environment files.

Continue with [01 — Connectivity](01-connectivity.md), [02 — Local server](02-local-server.md), and [03 — Testing](03-testing.md) for the detailed validation steps.
