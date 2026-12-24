[CmdletBinding()]
param(
    [string]$Python = "python",
    [string]$OutputDirectory = "",
    [switch]$NoClean
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
if ([string]::IsNullOrWhiteSpace($OutputDirectory)) {
    $OutputDirectory = Join-Path $repoRoot "dist"
}
$OutputDirectory = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null

$src = Join-Path $repoRoot "src"
$version = (& $Python -B -c "import sys; sys.path.insert(0, sys.argv[1]); import mnimt; print(mnimt.__version__)" $src).Trim()
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($version)) {
    throw "Could not read mnimt.__version__ using $Python"
}
$name = "MNIMT-v$version-win64"
$work = Join-Path $repoRoot "build\pyinstaller\work"
$spec = Join-Path $repoRoot "build\pyinstaller\spec"
$entry = Join-Path $PSScriptRoot "mnimt_launcher.py"

$arguments = @(
    "-B", "-m", "PyInstaller", "--noconfirm", "--onefile", "--windowed",
    "--name", $name, "--distpath", $OutputDirectory, "--workpath", $work,
    "--specpath", $spec, "--paths", $src, "--collect-submodules", "mnimt",
    "--collect-all", "PIL"
)
if (-not $NoClean) {
    $arguments += "--clean"
}
$arguments += $entry
$env:PYTHONDONTWRITEBYTECODE = "1"
& $Python @arguments
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

$exePath = Join-Path $OutputDirectory "$name.exe"
if (-not (Test-Path -LiteralPath $exePath -PathType Leaf)) {
    throw "Expected executable was not produced: $exePath"
}
$hash = (Get-FileHash -LiteralPath $exePath -Algorithm SHA256).Hash.ToLowerInvariant()
$sumPath = "$exePath.sha256"
Set-Content -LiteralPath $sumPath -Value "$hash *$name.exe" -Encoding ascii

[pscustomobject]@{
    Executable = $exePath
    Bytes = (Get-Item -LiteralPath $exePath).Length
    SHA256 = $hash
    ChecksumFile = $sumPath
} | Format-List
