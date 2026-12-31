"""Prepare the redistributable Windows runtime and lock its PyPI dependencies."""

import hashlib
from importlib.metadata import distribution
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

PYTHON_VERSION = "3.14.11"
PYTHON_HASH = "52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964"
PIP_VERSION = "26.3.1"
PIP_HASH = "5a08f47025d7d2502ca1434017098ba9ad26ab253cbfde8065aa4accc0d22afb"
RUN_PIP = "import runpy, sys; sys.path.insert(0, sys.argv.pop(1)); runpy.run_module('pip', run_name='__main__')"


def verify(path, expected):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != expected:
            raise RuntimeError(f"SHA-256 mismatch for {path.name}.")


def prepare(work, payload):
    root = Path(__file__).resolve().parents[2]
    downloads = work / "downloads"
    downloads.mkdir(exist_ok=True)
    python_zip = downloads / f"python-{PYTHON_VERSION}-embed-amd64.zip"
    if not python_zip.exists():
        url = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/{python_zip.name}"
        with urllib.request.urlopen(url, timeout=60) as response, python_zip.open("wb") as file:
            shutil.copyfileobj(response, file)
    verify(python_zip, PYTHON_HASH)

    pip_wheel = downloads / f"pip-{PIP_VERSION}-py3-none-any.whl"
    if not pip_wheel.exists():
        subprocess.run(
            [sys.executable, "-m", "pip", "--isolated", "download", "--no-deps", "--only-binary=:all:",
             "--index-url", "https://pypi.org/simple", "--dest", str(downloads), f"pip=={PIP_VERSION}"],
            check=True,
        )
    verify(pip_wheel, PIP_HASH)
    with zipfile.ZipFile(python_zip) as archive:
        archive.extractall(payload / "python")
    shutil.copyfile(pip_wheel, payload / "pip.whl")
    licenses = payload / "licenses"
    licenses.mkdir()
    shutil.copyfile(Path(sys.base_prefix) / "LICENSE.txt", licenses / "launcher-python.txt")
    pyinstaller = distribution("PyInstaller")
    terms = next(file for file in pyinstaller.files if file.name == "COPYING.txt")
    shutil.copyfile(pyinstaller.locate_file(terms), licenses / "pyinstaller.txt")

    wheel_dir = payload.parent / "wheels"
    wheel_dir.mkdir()
    subprocess.run(
        [str(payload / "python" / "python.exe"), "-c", RUN_PIP, str(pip_wheel), "--isolated",
         "download", "--only-binary=:all:", "--index-url", "https://pypi.org/simple",
         "--dest", str(wheel_dir), "-r", str(root / "requirements.txt")],
        check=True,
    )
    wheels = sorted(wheel_dir.glob("*.whl"))
    if not wheels:
        raise RuntimeError("The Windows dependency resolver returned no wheels.")
    locks = []
    for wheel in wheels:
        name, version, *_ = wheel.name.split("-")
        with wheel.open("rb") as file:
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        locks.append(f"{name}=={version} --hash=sha256:{digest}\n")
    (payload / "requirements.lock").write_text("".join(locks), encoding="ascii")

    app = payload / "app"
    shutil.copytree(root / "camlink", app / "camlink", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(root / "champs_libre.py", app / "champs_libre.py")


if __name__ == "__main__":
    prepare(*(Path(arg).resolve() for arg in sys.argv[1:]))
