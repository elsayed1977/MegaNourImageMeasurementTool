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
    "-B", "-m", "PyInstaller", "--noconfirm", "--onedir", "--windowed",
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

$folderPath = Join-Path $OutputDirectory $name
$exePath = Join-Path $folderPath "$name.exe"
if (-not (Test-Path -LiteralPath $exePath -PathType Leaf)) {
    throw "Expected executable was not produced: $exePath"
}
Copy-Item -LiteralPath (Join-Path $PSScriptRoot "PORTABLE_README.txt") `
    -Destination (Join-Path $folderPath "README_FIRST.txt") -Force
$hash = (Get-FileHash -LiteralPath $exePath -Algorithm SHA256).Hash.ToLowerInvariant()
Set-Content -LiteralPath (Join-Path $folderPath "SHA256SUMS.txt") `
    -Value "$hash *$name.exe" -Encoding ascii

# Publish a single portable archive. The complete folder must be extracted before
# running; the executable needs its adjacent _internal directory.
$zipName = "$name-portable.zip"
$zipPath = Join-Path $OutputDirectory $zipName
Compress-Archive -LiteralPath $folderPath -DestinationPath $zipPath -CompressionLevel Optimal -Force
if (-not (Test-Path -LiteralPath $zipPath -PathType Leaf)) {
    throw "Expected portable archive was not produced: $zipPath"
}
$zipHash = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()
$zipSumPath = "$zipPath.sha256"
Set-Content -LiteralPath $zipSumPath -Value "$zipHash *$zipName" -Encoding ascii
$files = Get-ChildItem -LiteralPath $folderPath -Recurse -File
$totalBytes = ($files | Measure-Object Length -Sum).Sum

[pscustomobject]@{
    Executable = $exePath
    Bytes = (Get-Item -LiteralPath $exePath).Length
    SHA256 = $hash
    BundleFiles = $files.Count
    BundleBytes = $totalBytes
    PortableZip = $zipPath
    ZipBytes = (Get-Item -LiteralPath $zipPath).Length
    ZipSHA256 = $zipHash
    ChecksumFile = $zipSumPath
} | Format-List
