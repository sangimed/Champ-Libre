"""Run Studio with a private copy of Python and separately installed dependencies."""

import ctypes
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from camlink import __version__

RUN_PIP = "import runpy, sys; sys.path.insert(0, sys.argv.pop(1)); runpy.run_module('pip', run_name='__main__')"
RUN_APP = (
    "import runpy, site, sys; site.addsitedir(sys.argv.pop(1)); "
    "sys.path.insert(0, sys.argv.pop(1)); runpy.run_module('champs_libre', run_name='__main__', alter_sys=True)"
)


def dependencies(python, runtime, env):
    lock = runtime / "requirements.lock"
    key = hashlib.sha256(lock.read_bytes()).hexdigest()[:16]
    root = Path(env["LOCALAPPDATA"]) / "osmo-pc" / "runtime"
    root.mkdir(exist_ok=True, parents=True)
    packages = root / f"cp314-{key}"
    if not packages.is_dir():
        print("First launch: downloading Champs-Libre dependencies from PyPI...", flush=True)
        with tempfile.TemporaryDirectory(prefix="setup-", dir=root) as temp:
            staging = Path(temp) / "packages"
            subprocess.run(
                [str(python), "-c", RUN_PIP, str(runtime / "pip.whl"), "--isolated", "install",
                 "--disable-pip-version-check", "--no-input", "--require-hashes", "--no-deps",
                 "--only-binary=:all:", "--index-url", "https://pypi.org/simple", "--target",
                 str(staging), "-r", str(lock)],
                check=True,
                env=env,
            )
            try:
                staging.rename(packages)
            except FileExistsError:
                if not packages.is_dir():
                    raise
    return packages


def main():
    args = sys.argv[1:]
    if args == ["--version"]:
        print(f"Champs-Libre {__version__}")
        return 0
    runtime = Path(__file__).with_name("runtime")
    python = runtime / "python" / "python.exe"
    # Do not let the private interpreter load DLLs from the PyInstaller launcher.
    ctypes.windll.kernel32.SetDllDirectoryW(None)
    env = dict(os.environ, PYTHONNOUSERSITE="1")
    env.setdefault("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    try:
        packages = dependencies(python, runtime, env)
    except (OSError, subprocess.CalledProcessError) as error:
        message = "Champs-Libre could not install its dependencies. Check your internet connection and try again."
        print(f"{message}\n{error}", file=sys.stderr)
        if not args:
            ctypes.windll.user32.MessageBoxW(None, message, "Champs-Libre Studio", 0x10)
        return 1
    return subprocess.call(
        [str(python), "-c", RUN_APP, str(packages), str(runtime / "app"),
         *(args or ["--studio", "--studio-port", "0"])],
        env=env,
    )


if __name__ == "__main__":
    sys.exit(main())
