# 02 — Run the reference server

The source in `examples/python` is the original locally tested implementation. Python 3.12 is recommended. The original prototype declared Python 3.10 or newer, but only Python 3.12.3 was verified in the recorded integration run.

Complete [00 — Environment setup](00-environment-setup.md) first for installation, cloning, directory navigation and Windows alternatives. If your environment is already prepared, skip the duplicate setup commands below.

Check installed versions without changing the system interpreter:

```sh
python3 --version
python3.12 --version
```

If Python 3.12 is missing, install it using the official Python distribution or your trusted package manager. From `examples/python`:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install -r requirements.txt
python -m pip show mcp
python -m pip check
python server.py
```

Commands above target macOS/Linux shells; Windows activation differs and has not been tested here. Leave the first terminal running. Expected endpoint: `http://127.0.0.1:8765/mcp`. It uses Streamable HTTP, stateless requests and JSON responses.

The server deliberately exposes a single read-only synthetic tool. Tool annotations describe intent; they are not access controls. It has no authentication and must remain local. Do not bind it to all interfaces or expose it publicly in this form.

The tested SDK version was 1.30.0. To reproduce that specific version in a fresh virtual environment, use `python -m pip install 'mcp==1.30.0'`. This pins the SDK only, not all transitive dependencies. Check package provenance and applicable security advisories before use.
