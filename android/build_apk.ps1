# Build a debug APK without Gradle, using only the Android SDK build tools.
#
# Prerequisites:
#   * JDK 17 or newer on PATH (javac, jar, keytool)
#   * Android SDK command-line tools
#   * SDK packages: platform-tools, platforms;android-35, build-tools;35.0.0
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File android\build_apk.ps1
#
# The APK is signed with a local debug key that is never committed.

param(
    [string]$SdkRoot = $env:ANDROID_SDK_ROOT,
    [string]$BuildToolsVersion = "35.0.0",
    [string]$PlatformVersion = "android-35"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$AppRoot = Join-Path $PSScriptRoot "app"
$BuildRoot = Join-Path $PSScriptRoot "build"
$ClassesDir = Join-Path $BuildRoot "classes"
$GenDir = Join-Path $BuildRoot "gen"
$DexDir = Join-Path $BuildRoot "dex"
$ResZip = Join-Path $BuildRoot "resources.zip"
$UnsignedApk = Join-Path $BuildRoot "unsigned.apk"
$WithDexApk = Join-Path $BuildRoot "with-dex.apk"
$AlignedApk = Join-Path $BuildRoot "aligned.apk"
$Keystore = Join-Path $BuildRoot "debug.keystore"
$OutputDir = Join-Path $BuildRoot "outputs\apk\debug"
$OutputApk = Join-Path $OutputDir "CyberScamDetection-debug.apk"

if ([string]::IsNullOrWhiteSpace($SdkRoot)) {
    $SdkRoot = Join-Path $env:LOCALAPPDATA "Android\Sdk"
}

$BuildTools = Join-Path $SdkRoot "build-tools\$BuildToolsVersion"
$AndroidJar = Join-Path $SdkRoot "platforms\$PlatformVersion\android.jar"
$aapt2 = Join-Path $BuildTools "aapt2.exe"
$d8 = Join-Path $BuildTools "d8.bat"
$zipalign = Join-Path $BuildTools "zipalign.exe"
$apksigner = Join-Path $BuildTools "apksigner.bat"

foreach ($tool in @($aapt2, $d8, $zipalign, $apksigner, $AndroidJar)) {
    if (-not (Test-Path $tool)) {
        throw "Missing Android SDK component: $tool. Install platform-tools, platforms;$PlatformVersion and build-tools;$BuildToolsVersion."
    }
}
foreach ($command in @("javac", "jar", "keytool")) {
    if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
        throw "$command was not found on PATH. Install a JDK 17+ and reopen the terminal."
    }
}

Remove-Item -Recurse -Force $ClassesDir, $GenDir, $DexDir, $ResZip, $UnsignedApk, $WithDexApk, $AlignedApk, $OutputApk -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path $ClassesDir, $GenDir, $DexDir, $OutputDir | Out-Null

Write-Host "1/7 Compiling Android resources"
& $aapt2 compile --dir (Join-Path $AppRoot "src\main\res") -o $ResZip
if ($LASTEXITCODE -ne 0) { throw "aapt2 compile failed" }

Write-Host "2/7 Linking resources and generating R.java"
& $aapt2 link `
    -o $UnsignedApk `
    -I $AndroidJar `
    --manifest (Join-Path $AppRoot "src\main\AndroidManifest.xml") `
    -R $ResZip `
    --java $GenDir `
    --min-sdk-version 24 `
    --target-sdk-version 35 `
    --version-code 8 `
    --version-name "4.0.0" `
    --auto-add-overlay
if ($LASTEXITCODE -ne 0) { throw "aapt2 link failed" }

Write-Host "3/7 Compiling Java sources"
$sources = @(Get-ChildItem -Recurse -Filter *.java -Path (Join-Path $AppRoot "src\main\java"), $GenDir | Select-Object -ExpandProperty FullName)
$javacArgs = @("-encoding", "UTF-8", "--release", "17", "-classpath", $AndroidJar, "-d", $ClassesDir) + $sources
& javac $javacArgs
if ($LASTEXITCODE -ne 0) { throw "javac failed" }

Write-Host "4/7 Converting bytecode to DEX"
$classesJar = Join-Path $BuildRoot "classes.jar"
& jar --create --file $classesJar -C $ClassesDir .
if ($LASTEXITCODE -ne 0) { throw "jar failed" }
& $d8 --lib $AndroidJar --min-api 24 --output $DexDir $classesJar
if ($LASTEXITCODE -ne 0) { throw "d8 failed" }

Copy-Item $UnsignedApk $WithDexApk
& jar --update --file $WithDexApk -C $DexDir classes.dex
if ($LASTEXITCODE -ne 0) { throw "adding classes.dex failed" }

Write-Host "5/7 Aligning APK"
& $zipalign -f -p 4 $WithDexApk $AlignedApk
if ($LASTEXITCODE -ne 0) { throw "zipalign failed" }

Write-Host "6/7 Signing with a local debug key"
if (-not (Test-Path $Keystore)) {
    & keytool -genkeypair -v `
        -keystore $Keystore `
        -storepass android `
        -alias androiddebugkey `
        -keypass android `
        -dname "CN=Android Debug,O=Android,C=US" `
        -keyalg RSA `
        -keysize 2048 `
        -validity 10000
    if ($LASTEXITCODE -ne 0) { throw "keytool failed" }
}
& $apksigner sign `
    --ks $Keystore `
    --ks-key-alias androiddebugkey `
    --ks-pass pass:android `
    --key-pass pass:android `
    --out $OutputApk `
    $AlignedApk
if ($LASTEXITCODE -ne 0) { throw "apksigner sign failed" }

Write-Host "7/7 Verifying APK"
& $apksigner verify --verbose --print-certs $OutputApk
if ($LASTEXITCODE -ne 0) { throw "apksigner verify failed" }
& $aapt2 dump badging $OutputApk | Select-String -Pattern "^package:|^application-label:|^uses-permission:|^launchable-activity:|^sdkVersion:|^targetSdkVersion:"

Write-Host ""
Write-Host "APK: $OutputApk"
Write-Host "Keystore (debug only, do not commit): $Keystore"
