param(
    [Parameter(Mandatory=$true)][string]$GameDirectory,
    [Parameter(Mandatory=$true)][string]$JavaDirectory,
    [string]$LibraryDirectory = ''
)
$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($LibraryDirectory)) {
    $libraryDirectory = Join-Path (Split-Path (Split-Path $GameDirectory)) 'libraries'
}
$compiler = Join-Path $JavaDirectory 'bin/javac.exe'
$runtime = Join-Path $JavaDirectory 'bin/java.exe'
$archiver = Join-Path $JavaDirectory 'bin/jar.exe'
$buildDirectory = Join-Path $projectRoot 'build'
$classesDirectory = Join-Path $buildDirectory 'classes'
$testsDirectory = Join-Path $buildDirectory 'tests'
New-Item -ItemType Directory -Path $classesDirectory,$testsDirectory -Force | Out-Null

$gson = Join-Path $libraryDirectory 'com/google/code/gson/gson/2.10.1/gson-2.10.1.jar'
$client = Join-Path $libraryDirectory 'net/minecraft/client/1.21.1-20240808.144430/client-1.21.1-20240808.144430-srg.jar'
$neo = Join-Path $libraryDirectory 'net/neoforged/neoforge/21.1.241/neoforge-21.1.241-universal.jar'
$libraries = @($gson,$client,$neo)
$libraries += @(Get-ChildItem -LiteralPath $libraryDirectory -Filter '*.jar' -Recurse -File | Select-Object -ExpandProperty FullName)
$modsDirectory = Join-Path $GameDirectory 'mods'
$libraries += @(Get-ChildItem -LiteralPath $modsDirectory -Filter 'xaero*.jar' -File | Select-Object -ExpandProperty FullName)
$libraries += @(Get-ChildItem -LiteralPath $modsDirectory -Filter '*mapsyncer*.jar' -File | Select-Object -ExpandProperty FullName)
$xaeroLib = Join-Path $buildDirectory 'xaerolib.jar'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$worldMap = Get-ChildItem -LiteralPath $modsDirectory -Filter 'xaeroworldmap*.jar' -File | Select-Object -First 1
$zip = [IO.Compression.ZipFile]::OpenRead($worldMap.FullName)
try {
    $entry = $zip.Entries | Where-Object { $_.FullName -match '/xaerolib-.*\.jar$' } | Select-Object -First 1
    [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $xaeroLib, $true)
} finally { $zip.Dispose() }
$libraries += $xaeroLib
$classpath = $libraries -join ';'

function Quote-ArgFile([string]$value) {
    return '"' + $value.Replace('\','/') + '"'
}
function Compile-Classes([string]$source, [string]$out, [string]$cp, [string]$argFile) {
    $argsForCompiler = @('-encoding','UTF-8','--release','21','-proc:none','-classpath',(Quote-ArgFile $cp),'-d',(Quote-ArgFile $out))
    $argsForCompiler += @(Get-ChildItem -LiteralPath $source -Filter '*.java' -Recurse -File | ForEach-Object { Quote-ArgFile $_.FullName })
    [IO.File]::WriteAllLines($argFile, $argsForCompiler, [Text.UTF8Encoding]::new($false))
    & $compiler "@$argFile"
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed: $source" }
}

Compile-Classes (Join-Path $projectRoot 'src/main/java') $classesDirectory $classpath (Join-Path $buildDirectory 'main.args')
Compile-Classes (Join-Path $projectRoot 'src/test/java') $testsDirectory "$classesDirectory;$classpath" (Join-Path $buildDirectory 'test.args')
foreach ($test in 'MigrationTest','ServerFilesTest','Shared322MigrationTest','Shared323MigrationTest','DhCacheMigrationTest','MapDownloadControllerTest','MapDownloadCustomTest','MapDownloadStartSchedulerTest','NativeMapReloadQueueTest','NativeMapCommitTest','NativeReloadNoticeQueueTest','ShaderResizeSchedulerTest','MapUpdateRefreshTest','ColdMapCacheTest','MapTileFreshnessTest','NativeXaeroRegionCodecTest','NativeMapMergeTest','MapObservationClockTest','MapFreshnessJournalTest','NativeMapWriteRequestTest') {
    & $runtime "-Djava.io.tmpdir=$testsDirectory" -cp "$classesDirectory;$testsDirectory;$classpath" "org.motiquies.client.$test"
    if ($LASTEXITCODE -ne 0) { throw "Test failed: $test" }
}

$artifact = Join-Path $buildDirectory 'motiquies-client-migration-0.3.15.jar'
$resources = Join-Path $projectRoot 'src/main/resources'
& python -X utf8 (Join-Path $projectRoot 'package_jar.py')
if ($LASTEXITCODE -ne 0) { throw 'JAR packaging failed.' }
Get-Item -LiteralPath $artifact | Select-Object FullName, Length
