# Thin PowerShell wrapper for build.py: forwards the external SDK, JDK 21 home
# and a new output directory outside the repository.
param([Parameter(Mandatory=$true)][string]$SdkRoot,[Parameter(Mandatory=$true)][string]$JavaHome,[Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference='Stop'
& python (Join-Path $PSScriptRoot 'build.py') --sdk-root $SdkRoot --java-home $JavaHome --output $Output
exit $LASTEXITCODE
