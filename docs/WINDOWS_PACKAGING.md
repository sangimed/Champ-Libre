# Build the Windows packages

Use x64 Windows, x64 CPython 3.12 or newer supported by the runtime dependencies, and Inno Setup 6.3 or newer.
From the repository root in PowerShell, create a build environment and install the app and build
dependencies into it.

```powershell
py -3.12 -m venv .venv-windows-build
.\.venv-windows-build\Scripts\python.exe -m pip install "PyInstaller>=6.11,<7"
.\tools\windows\build.ps1 -Python .\.venv-windows-build\Scripts\python.exe -InnoCompiler "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
```

Pass the actual path to `ISCC.exe` if Inno Setup is installed somewhere else. Build outputs are in
`dist/windows-x64`, along with SHA-256 checksums. The version in the filenames comes from
`camlink/__init__.py`.

- **Portable EXE** opens Studio without an installation. An explicit argument such as `--scan` or
  `--help` uses the normal CLI.
- **Setup EXE** installs the same app for the current Windows user, adds a Start menu shortcut, and
  registers the uninstaller. Personal settings and vault credentials stay in their per-user stores
  after uninstall.

Both EXEs include CPython and pip. On first launch, the app installs the application dependencies
from PyPI into a per-user cache. The build resolves Windows wheels, records their versions and
SHA-256 digests, and includes only the lock file in the release payload. Build and first launch
require internet access. Subsequent launches reuse the cached dependencies.

OBS Virtual Camera and the FFmpeg command-line executable are separate prerequisites for optional
virtual-camera and RTMP features. The build produces unsigned executables.
