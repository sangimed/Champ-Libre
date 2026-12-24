param(
    [Parameter(Mandatory)]
    [string] $Python,
    [string] $InnoCompiler = 'ISCC.exe'
)

$ErrorActionPreference = 'Stop'
$Python = (Get-Command $Python -ErrorAction Stop).Source
$InnoCompiler = (Get-Command $InnoCompiler -ErrorAction Stop).Source
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$output = Join-Path $root 'dist\windows-x64'
$work = Join-Path $root 'dist\windows-build'

Push-Location $root
try {
    $version = & $Python -c "import platform, struct, sys; from camlink import __version__; sys.exit('Use x64 Python on Windows') if sys.platform != 'win32' or struct.calcsize('P') != 8 or platform.machine().upper() != 'AMD64' else print(__version__)"
    if ($LASTEXITCODE -ne 0) { throw 'Could not determine the Windows package version.' }

    $portableName = "OsmoCam-$version-Windows-x64-Portable"
    $portableExe = Join-Path $output "$portableName.exe"
    $setupExe = Join-Path $output "OsmoCam-$version-Windows-x64-Setup.exe"
    New-Item -ItemType Directory -Force -Path $output, $work | Out-Null

    & $Python -m PyInstaller --noconfirm --clean --onefile --console --noupx `
        --name $portableName --distpath $output --workpath $work --specpath $work `
        --additional-hooks-dir (Join-Path $PSScriptRoot 'hooks') `
        --paths $root --add-data "${root}\camlink\studio:camlink/studio" `
        --add-data "${root}\LICENSE:." --add-data "${root}\NOTICE.md:." `
        --recursive-copy-metadata bleak --recursive-copy-metadata keyring `
        --copy-metadata av --copy-metadata numpy --copy-metadata pillow --copy-metadata pyvirtualcam `
        --hidden-import bleak.backends.winrt.client --hidden-import bleak.backends.winrt.scanner `
        --hidden-import keyring.backends.Windows --collect-submodules win32ctypes.core.ctypes `
        --collect-submodules pyvirtualcam `
        (Join-Path $PSScriptRoot 'launch_studio.py')
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }

    & $portableExe --version
    if ($LASTEXITCODE -ne 0) { throw 'The packaged executable failed its startup check.' }

    & $InnoCompiler "/DAppVersion=$version" "/DPortableExe=$portableExe" "/DOutputPath=$output" `
        (Join-Path $PSScriptRoot 'OsmoCam.iss')
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed.' }

    Get-FileHash -Algorithm SHA256 -LiteralPath $portableExe, $setupExe |
        ForEach-Object { "$($_.Hash.ToLowerInvariant())  $(Split-Path -Leaf $_.Path)" } |
        Set-Content -Encoding ascii -LiteralPath (Join-Path $output 'SHA256SUMS.txt')
    Write-Host "Windows packages are in $output"
} finally {
    Pop-Location
}
