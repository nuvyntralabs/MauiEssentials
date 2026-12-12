# TFM migration checklist

Use this when moving the catalog from one .NET TFM to the next (the .NET 11 move, and later .NET 12). Every item below was a real edit, a real restore failure, or a real verification step on the .NET 10 → .NET 11 pass. Tick the box only after the file or the command has been checked, including the small ones.

Replace the numbers for the next move:

| This pass | Next pass |
| --- | --- |
| Keep `net10.0` | Keep the previous TFM (`net11.0`) |
| Add or move to `net11.0` | Add or move to `net12.0` |
| SDK `10.0.x` and `11.0.x` | SDK of the kept TFM and the new TFM |
| MAUI `10.0.90` / `10.0.110` and `11.0.0` | The workload versions that match each TFM |
| Android API 21 on the old TFM, API 24 on `net11` | Confirm the new MAUI workload’s Android floor (`XA4216` on this pass) |
| Package patch bump (`1.0.8` → `1.0.9`) | One patch on every packable library |

Repos: `MauiEssentials` (submodules), `NETEssentials` (`ApiLens`), `NuvexaMQ`, `nuvyntralabs.github.io`. The workspace is not one git repo. Do not commit unless asked.

## 1. Rules before any edit

- [ ] Multi-target projects **keep** every existing TFM and **add** the new one. `net8.0` and `net9.0` stay. Platform TFMs are twinned too: `net10.0-android` stays and `net11.0-android` is added. Same for `ios`, `maccatalyst`, `windows10.0.*`, and `desktop`.
- [ ] A project with a single `<TargetFramework>` moves from the old TFM to the new one (`net10.0` → `net11.0`, `net10.0-android` → `net11.0-android`, `net10.0-windows10.0.17763.0` → `net11.0-windows10.0.17763.0`).
- [ ] A `<TargetFrameworks>` value with **no semicolon** is a single target. `retarget.py` does not twin it. Move it with the single-target rule. This bit `templates/uno-app` when it was only `net10.0-desktop`.
- [ ] If a multi-target host still lists the old TFM and project-references a library, that library must keep the old TFM as well. Moving the library to the new TFM only fails restore with `NU1201`. Windows `\` in `ProjectReference` is not normalized on macOS. Replace `\` with `/` before comparing paths.
- [ ] A `net11.0-windows*` project can reference a `net11.0` library. WPF, WinUI, and Avalonia hosts were single-target, so the whole family moved to the new TFM. Their docs must say the new TFM only, not “old and new”.
- [ ] Do not retarget these. They are correct without the new TFM:
  - Source generators: `netstandard2.0` (ObjectKit, HttpForge, MVVMExpress, LocalStore).
  - Visual Studio extension projects: `net472`.
  - NuvexaDB Visual Studio **VSIX publish** stays `net8.0-windows` because `Microsoft.VisualStudio.SDK` 17.x is a Windows package. The non-Windows TFMs of that project are `net8.0` and `net11.0`. The job must still install SDK 8, 9, 10, and 11 because it restores `Nuventra.NuvexaDB.Tools`, which is `net8.0;net9.0;net10.0;net11.0`.
- [ ] `dotnet build -f net11.0-android` still restores every TFM in the project. A failure on the old TFM fails the new TFM too.
- [ ] Do not pass `-p:TargetFrameworks=net11.0-android` when a `netstandard2.0` source generator is in the graph. That property rewrites the generator’s `project.assets.json` and the build fails with `NETSDK1005`. Build with `-f` only.
- [ ] Do not blanket-replace the string `net10.0` in markdown. That turns a valid `-f net10.0-android` into an invalid `-f net10.0-android, net11.0-android`. One `-f` flag takes one TFM.

## 2. Machine before the first build

- [ ] Install the new SDK. This pass used SDK `11.0.100` and MAUI workload `11.0.0`.
- [ ] MAUI builds use `/usr/local/share/dotnet/dotnet`. That install is root-owned. It has the MAUI workload. It does not have the .NET 8 or 9 targeting packs.
- [ ] Non-MAUI multi-target (`net8` through the new TFM) uses `~/.dotnet/dotnet`, which has 8.0.428, 9.0.321, 10.0.404, and 11.0.100 and no MAUI workload.
- [ ] An SDK that is older than the new TFM cannot evaluate a project that lists the new TFM (`NETSDK1045`). Always host the build with the newest SDK.
- [ ] Set `NUGET_HTTP_CACHE_PATH` to a writable directory such as `/tmp/nuvyntra-nuget-http`. `~/.local/share/NuGet` is root-owned and restore fails with `NU1900`.
- [ ] `adb` is `~/Library/Android/sdk/platform-tools/adb`, not on `PATH`. `ANDROID_HOME` is `~/Library/Android/sdk`. Device used for smoke: moto g32 `ZD222DQMQ3`.
- [ ] Sandbox blocks `dotnet` (“CPU missing AdvSimd”). Run `dotnet` outside the sandbox.
- [ ] Shell is zsh. There is no `mapfile`. Use zsh arrays for test project lists.
- [ ] Node and npm are not on `PATH`. The docs site cannot be built here until they are installed.

## 3. Target frameworks in project files

For every `*.csproj`, `Directory.Build.props`, and `Directory.Build.targets` under `src`, `tests`, `samples`, `templates`, `payload`, and `benchmarks`:

- [ ] Multi-target list: insert the new TFM immediately after each old one. Example: `net8.0;net9.0;net10.0;net11.0`.
- [ ] Platform list example: `net10.0-android;net11.0-android;net10.0-ios;net11.0-ios;net10.0-maccatalyst;net11.0-maccatalyst`.
- [ ] Windows condition adds both: `net10.0-windows10.0.19041.0;net11.0-windows10.0.19041.0`. WPF uses `10.0.17763.0`. WinUI and MAUI hosts use `10.0.19041.0`.
- [ ] Linux override that drops Apple TFMs must list both Android TFMs: `net10.0-android;net11.0-android`. See `Nuvyn/payload/host/MauiApp1/MauiApp1.csproj`.
- [ ] Single `<TargetFramework>net10.0</TargetFramework>` becomes the new TFM. This covered ApiLens, Nuvyn CLI, MauiDev CLI and Core, NuvLoc CLI and Core, Pulse CLI and Core, Avalonia (all projects), WinUI and WPF hosts and their shared libraries, NuvexaDB CLI, Native, and Explorer, and every unit-test project that was a single TFM.
- [ ] Test projects that inherit `<TargetFramework>` from `tests/Directory.Build.props` need that props file updated. MVVMExpress tests inherit `net11.0` from there.
- [ ] `global.json` SDK pin moves to the new SDK. `SecureStoragePlus/global.json` is `"version": "11.0.100"`.
- [ ] After the edit, scan all `*.csproj`. Every `net10.0*` token has a `net11.0*` twin, or the project was a single target and no longer mentions `net10.0`. This pass: 342 projects, 0 gaps. The 10 projects with no `net11` are the generators, the `net472` extensions, and the NuvexaDB VSIX’s Windows TFM.

### Families and what their TFMs actually are

- [ ] Shared libraries (Guard, Result, TimeKit, DataMask, Identifiers, ObjectKit) and NuvexaMQ: `net8.0;net9.0;net10.0;net11.0`. Samples and the NuvexaMQ self-contained publish are the new TFM only.
- [ ] ApiLens: every project is the new TFM only.
- [ ] MAUI plugins: keep old platform TFMs and add the new ones. Test projects are the new TFM only.
- [ ] MAUI MVVMExpress Core, Pagination, Validation, Reactive, Compatibility, Samples.Shared, template Core: `net10.0;net11.0`. Host, Navigation, Dialogs: both shared TFMs plus both Android, iOS, Mac Catalyst, and Windows TFMs. Testing, templates, benchmarks, and tests: new TFM only. Source generators stay `netstandard2.0`.
- [ ] Avalonia: every library is the new TFM only. Template app is the new TFM only.
- [ ] Uno Core: both TFMs. Host, Navigation, Dialogs: both plus `net10.0-desktop` and `net11.0-desktop`. Template app: `net11.0-desktop`.
- [ ] WinUI host, navigation, dialogs: `net11.0-windows10.0.19041.0`. Core and the other shared packages: `net11.0`.
- [ ] WPF host, navigation, dialogs: `net11.0-windows10.0.17763.0`. Core and the other shared packages: `net11.0`.
- [ ] UIKit library and sample: both TFMs plus Android, iOS, Mac Catalyst, and both Windows TFMs under the Windows condition.
- [ ] Pulse library: `net10.0;net11.0` because the sample multi-targets. Pulse CLI and Pulse.Core: new TFM only.
- [ ] Lumina apps: both Android, iOS, and Mac Catalyst TFMs. `NuvyntraLabs.Lumina.Core`: `net10.0;net11.0`.
- [ ] CommunityToolkitPlus: both shared, Android, and iOS TFMs.
- [ ] NuvexaDB engine and Tools: `net8.0;net9.0;net10.0;net11.0`. CLI, Native, Explorer: new TFM only. Visual Studio project: `net8.0;net11.0`, and on Windows also `net8.0-windows`.
- [ ] Nuvyn, MauiDev, NuvLoc CLIs: new TFM only. Nuvyn payload host and NuvLoc sample: both platform TFMs.
- [ ] NuvexaDB samples: Console and Avalonia are `net11.0`. WPF is `net11.0-windows10.0.17763.0`. WinUI is `net11.0-windows10.0.19041.0`. Uno is `net11.0-desktop`. MAUI sample keeps both platform TFMs.

## 4. Package and restore fixes

Do these when the new TFM fails restore or compile. The old TFM must keep the package when it still needs it.

- [ ] `NU1510` — the new shared framework already contains the assembly. Remove the direct `PackageReference` on a new-TFM-only project. On a multi-target project, condition it off the new TFM: `Condition="!$(TargetFramework.StartsWith('net11'))"`. Types still compile from the shared framework. This pass hit `Microsoft.Extensions.Hosting.Abstractions`, `Logging.Abstractions`, `Options`, `DependencyInjection.Abstractions`, `Configuration.Abstractions`, and `System.Text.Json`.
- [ ] NuvexaDB: removing `Microsoft.Extensions.DependencyInjection.Abstractions` broke `net8.0`. The reference stays at `11.0.0` with the condition above. Re-test `net8` after that edit.
- [ ] `NU1605` — tests or libraries still pin `Microsoft.Extensions.*` 10.x while MAUI 11 pulls 11.0.0. Bump `Microsoft.Extensions.*` and `Microsoft.EntityFrameworkCore.*` from 10.x to the new major (`11.0.0` on this pass).
- [ ] ApiLens: removed `Hosting.Abstractions` from Http and EntityFrameworkCore. `Microsoft.Extensions.Http` 10.0.1 → 11.0.0. EF Relational and Sqlite 10.0.1 → 11.0.0. Removed the `SQLitePCLRaw.lib.e_sqlite3` 2.1.13 pin. EF 11 uses `SQLitePCLRaw.bundle_e_sqlite3` 3.0.5 and `SQLite` 3.53.4.
- [ ] ApiCache, ApiResilience, HttpForge: removed the inbox references listed above. Kept `Microsoft.Extensions.Http` 11.0.0 where the project calls `IHttpClientFactory`.
- [ ] `NU1903` / GHSA on `System.Text.Json`: patched versions on this pass were 10.0.16 and 11.0.1. A direct reference on the new TFM is `NU1510`. Use `ManagePackageVersionsCentrally` plus `CentralPackageTransitivePinningEnabled` and a `PackageVersion` of `System.Text.Json` 11.0.1 with no direct `PackageReference`. Uno is the project that needed this.
- [ ] AppReview Play Review. Do not copy the first split. `2.0.1.11` is only `net8.0-android34.0`. The Android 36 compiler still `/reference`s that DLL and then drops it (`nowarn` 1701, 1702), so the error is `CS0234` (`Google.Android.Play` does not exist), not a missing package. `2.0.2.8` has `net10.0-android36.0` and `net9.0-android35.0` and **no** `net11` asset. `AssetTargetFallback` to `net10.0-android36.0` made a local `net11.0-android` build succeed and the GitHub macOS pack still failed with `CS0234`. Final shape:
  - Package: `Xamarin.Google.Android.Play.Review` `2.0.2.8` only when `!$(TargetFramework.StartsWith('net11'))`, inside the Android `ItemGroup`.
  - `NoWarn` includes `NU1608`. Basement 118.10.0.1 pulls LiveData.Core 2.10.0.2 outside MAUI 10’s `>= 2.9.2.1 && < 2.9.3` range. The library does not set `TreatWarningsAsErrors`, so the warning does not fail a normal pack. `NU1608` in `NoWarn` keeps a `-warnaserror` build green. This is a warning, not the earlier `NU1107` hard failure.
  - Code: `#if !NET11_0` around `using Google.Android.Play.Core.Review`, `AwaitPlayTask`, and the listeners. `NET11_0` is defined for `net11.0` and `net11.0-android`. On `NET11_0`, `RequestAsync` calls `OpenStoreListingAsync`. `net10` still uses `ReviewManager`.
  - `MauiVersion`: `10.0.90` for `net10`, `11.0.0` for `net11`. An empty `$(MauiVersion)` floats to the workload.
  - Verify both `dotnet build -c Release -f net10.0-android -warnaserror` and `-f net11.0-android -warnaserror` with `/usr/local/share/dotnet/dotnet`.
- [ ] `NU1605` Nuvyn host — plugins resolve `Microsoft.Maui.Controls` >= 10.0.110. A host pin of 10.0.90 is a downgrade. The payload host uses `10.0.110` on the old TFM and `11.0.0` on the new TFM, each with a `Condition` on `StartsWith('net11')`.
- [ ] `MauiVersion` must be conditional wherever one property feeds both TFMs. A single `<MauiVersion>10.0.90</MauiVersion>` makes the new TFM compile against MAUI 10. Pattern in `Directory.Build.props` for MVVMExpress, CommunityToolkitPlus, LuminaPlayground, and the AppReview projects:

```xml
<MauiVersion Condition="$(TargetFramework.StartsWith('net10'))">10.0.90</MauiVersion>
<MauiVersion Condition="$(TargetFramework.StartsWith('net11'))">11.0.0</MauiVersion>
```

- [ ] UIKit does not set `MauiVersion`. Its sample references `Microsoft.Maui.Controls` with `Version="$(MauiVersion)"`. Confirm that property is set for both TFMs before packing UIKit.
- [ ] `NU1102` `Microsoft.NETCore.App.Runtime.Mono.osx-arm64` 10.0.15 — the MVVMExpress sample lists Mac Catalyst, so an Android build still restores that pack. It is not on nuget.org (nearest public version is a 9.0 preview) and it is not under `/usr/local/share/dotnet/packs` on this machine, even though the shared runtime `10.0.15` is installed. The next pass must install the matching `Microsoft.NETCore.App.Runtime.Mono.osx-arm64` pack with the SDK. Do not drop Mac Catalyst from the sample to hide it.

## 5. Android minimum OS

.NET 11 MAUI Android refuses a floor below API 24 (`XA4216`). The old TFM keeps its previous floor.

- [ ] Split `SupportedOSPlatformVersion` instead of one value for every TFM:

```xml
<SupportedOSPlatformVersion Condition="$([MSBuild]::GetTargetPlatformIdentifier('$(TargetFramework)')) == 'android' And !$(TargetFramework.StartsWith('net11'))">21.0</SupportedOSPlatformVersion>
<SupportedOSPlatformVersion Condition="$(TargetFramework.StartsWith('net11')) And $([MSBuild]::GetTargetPlatformIdentifier('$(TargetFramework)')) == 'android'">24.0</SupportedOSPlatformVersion>
```

- [ ] SecureSession, AppLock, and Biometric keep Android API 23 on the old TFM. The new TFM is still 24, because 23 is below the new workload floor. SecureSession’s old condition is `23.0`, not `21.0`.
- [ ] iOS and Mac Catalyst stay `15.0` on both TFMs unless the new workload raises them.
- [ ] Windows `SupportedOSPlatformVersion` stays `10.0.17763.0` unless the new workload raises it.
- [ ] Docs that say `net11.0-android (API 21+)` are wrong. Write “API 21+ on net10, API 24+ on net11”. A line that only mentions the new TFM says API 24+.
- [ ] Re-check the new workload’s floor before copying 24 into a .NET 12 move. The number comes from the workload, not from this file.

## 6. Code and content fixes that are not TFM strings

- [ ] Tests that hard-code an output folder or TFM. NuvexaMQ `CommandPathTests` expected a `net10.0` output directory. Point it at the TFM the test project builds.
- [ ] UIKit sample `appicon.svg` used `<text>N</text>` plus the Outfit font. MAUI 11 resizetizer fails with `MAUIR0001` / `MissingMethodException` on `SKTextBlobBuilder.AddPositionedRun`. Replace the text glyph with a path. Do not put the `<text>` element back. Lumina civic and field icons also contain text; they built on this pass. Re-check them on the next workload.
- [ ] Nuvyn payload host calls MVVMExpress, UIKit, HttpForge, FormValidation, and KeyboardManager. `nuvyn init` writes NuGet `PackageReference`s later, and `HostProof` warns when the template has none. For an in-repo build, add `ProjectReference`s guarded by `Exists(...)` so a copied app does not keep broken relative paths. Core needs Core, the host package, Navigation, Dialogs, and the source generator (`OutputItemType="Analyzer"` and `ReferenceOutputAssembly="false"`). The MAUI app project needs the same host packages plus UIKit, HttpForge, FormValidation, and KeyboardManager.
- [ ] `prove-host.sh` must not pass `-p:TargetFrameworks`. Hide the `.sln` and delete `obj`/`bin` so Core and Tests restore as `net11.0`, then build Core for `net10.0` and `net11.0` before the Android `--no-dependencies` builds of both Android TFMs.
- [ ] Single-target publish scripts (`-f net11.0`, NuvexaMQ self-contained publish, NuvexaDB `pack-vsix.sh -f net8.0-windows`) stay on the TFM they publish. Update them only when that TFM moved.

## 7. Package version bump

Adding a TFM is non-breaking. This pass bumped every packable library one patch. Do the same on the next move, then make the docs and the site match.

- [ ] Bump `<Version>` and `<PackageVersion>` in `Directory.Build.props` and in each packable `src/*.csproj` that sets its own version. Skip tests, samples, generators that are not packed, and `IsPackable=false` projects.
- [ ] MauiDev is special. `Directory.Build.props` and `MauiDev.Cli.csproj` can disagree because the CLI sets `<Version>` itself. Set both to the same new version. This pass they landed on `1.2.4` (props had been 1.2.3, CLI had been 1.2.2).
- [ ] Prepend `PackageReleaseNotes` with the new version and one sentence. Leave the previous notes in place.
- [ ] MVVMExpress, WPF, WinUI, Avalonia, and Uno also version the IDE wrappers. Update all of these to the same number, or `check-versions.py` fails:
  - `extensions/vscode/package.json` `"version"`
  - `extensions/vscode/package-lock.json` the root version and the empty-path package version (first two only)
  - `extensions/vscode/src/constants.ts` `templatePackageVersion`
  - `extensions/visualstudio/source.extension.vsixmanifest` `Identity Version`
  - `extensions/visualstudio/DotnetTemplates.cs` `PackageVersion`
  - `*Package.cs` `InstalledProductRegistration` version argument
  - template `Directory.Build.props` property (`WpfMvvmExpressVersion`, `AvaloniaMvvmExpressVersion`, `UnoMvvmExpressVersion`, `WinUIMvvmExpressVersion`)
- [ ] NuvexaDB: bump `Directory.Build.props`, then run `NuvexaDB/.github/scripts/check-versions.py --write`. That copies the version into VS Code `package.json`, `extension.ts` About text, Data Studio `app.manifest` (`version` plus `.0`), README `**Version:**` and `vX.Y.Z` tags, VSIX identity, Java, Android `versionName`, Python, Node, React Native, Flutter, CMake, Go, Swift, and Android `versionCode` (`major * 10000 + minor * 100 + patch`).
- [ ] Plugin `check-versions.py` scripts compare packable projects with `Directory.Build.props`. Run them after the bump. They do not update README text.
- [ ] Do not change test fixtures that use a version as sample data (`ToolUpdateCheck` JSON, AppUpdate “store has 1.2.0”, “maui-dev 1.2.0+” as a compatibility floor).
- [ ] Do update a test that asserts the version the CLI prints from its own assembly. Pulse `CliHostTests.VersionPrintsSemVer` expected `maui-pulse 1.0.1` because `ToolUpdateCheck.ReadAssemblyVersion` prints `<Version>`. After the patch it must expect `maui-pulse 1.0.2`. A local `dotnet test` of other projects will not catch this. The GitHub unit-test job will.
- [ ] Current versions after this pass are in each project’s `<Version>`. Shared libraries and NuvexaMQ are `0.1.2`. ApiLens is `0.1.1`. MVVMExpress is `1.3.1`. WPF is `1.0.1`. Avalonia, Uno, WinUI, and Pulse are `1.0.2`. UIKit is `1.6.1`. NuvexaDB is `1.0.8`. Nuvyn is `1.2.1`. NuvLoc is `1.1.3`. MauiDev is `1.2.4`. Every plugin is its previous patch plus one.

## 8. CI and scripts

Walk `.github` on purpose. A scan that skips directories whose name starts with `.git` also skips `.github` and reports a false clean.

- [ ] `actions/setup-dotnet` `dotnet-version` is a literal block, not a broken quote from a string replace:

```yaml
dotnet-version: |
  10.0.x
  11.0.x
```

- [ ] `retarget.py` inserts `11.0.x` only on the first `10.0.x` in a file, and the indent is a guess. Open every workflow after the script. Add `9.0.x` and `8.0.x` back where the project still targets those TFMs (NuvexaDB test and pack).
- [ ] Unit-test jobs use `frameworks: net11.0` because test projects are a single TFM.
- [ ] Pack jobs list both TFMs, including Android, iOS, Mac Catalyst, and Windows twins.
- [ ] Reusable `plugin-ci.yml` `default` is `net10.0,net11.0`. The description example for a Windows TFM uses the new TFM (`net11.0-windows`). This pass had to fix the copies under UIKit, MVVMExpress, CommunityToolkitPlus, MauiDev, and Nuvyn, plus the parent `MauiEssentials/.github/workflows/plugin-ci.yml`.
- [ ] Job display names that say `Pack (net10.0)` become `Pack (net10.0, net11.0)` when the job packs both.
- [ ] NuvexaDB `ci.yml` jobs that build Native, VS Code, Data Studio, or the engine install `10.0.x` and `11.0.x`. Pack also installs `8.0.x` and `9.0.x`. The Visual Studio job installs 8, 9, 10, and 11. `pack-vsix.sh` still publishes `-f net8.0-windows`.
- [ ] ApiLens `plugin-ci` default is the new TFM only (`net11.0`), because that product is single-target.
- [ ] `prove-host.sh` builds tests `-f net11.0`, Core `-f net10.0` and the new TFM, then both Android TFMs with `--no-restore --no-dependencies`.
- [ ] Search after the edit: no `default: net10.0` with nothing after it, and no `setup-dotnet` block that installs `10.0.x` and omits `11.0.x` except a job whose projects truly cannot use the new SDK. After the Visual Studio TFM edit, that exception is gone. NuvexaDB’s Visual Studio job installs `8.0.x`, `9.0.x`, `10.0.x`, and `11.0.x`. `pack-vsix.sh` still publishes `-f net8.0-windows`.
- [ ] `plugin-ci.yml` installs MAUI workloads on every job, including unit tests. The `install_workloads` input does not gate that step. Linux installs `maui-android` only (`maui` is not a Linux workload; `NETSDK1147` “maui-tizen” means any MAUI workload is missing). macOS installs android, ios, and maccatalyst. Windows installs android and windows.
- [ ] Reproduce the unit-test job before pushing. Copy the repo to `/tmp` without `bin`, `obj`, and `.git`, then run `CI=true python3 .github/scripts/run-plugin-ci.py --plugin-root <copy> --frameworks net11.0 --configuration Release --test --no-pack` with `/usr/local/share/dotnet` on `PATH`. A plain `dotnet test -f net11.0` is not the same command.
- [ ] `run-plugin-ci.py` rewrites every `<TargetFrameworks>` to **only** the TFMs the job requested (`rewrite_target_frameworks`). Requesting `net11.0` does not also select `net11.0-android`. A package that the old TFMs still need becomes `NU1510` once the library is pinned to the new TFM, and `TreatWarningsAsErrors` turns that into a failed restore. `WarningsNotAsErrors` for `NU1900`–`NU1904` does not cover `NU1510`. Condition the package with `!$(TargetFramework.StartsWith('net11'))` even when the unpinned multi-target test already passes. NetworkMonitor’s `Microsoft.Extensions.DependencyInjection.Abstractions` 8.0.2 was this case. After the condition, the pinned script passed 28 tests.
- [ ] A test that boots `MauiApp.CreateBuilder()` needs a MAUI platform host. CommunityToolkitPlus unit tests do this. The Ubuntu job failed in about 40 seconds with no useful public annotation. The same script passed 109 tests on this Mac. The unit-test job `runner` is `macos-latest`.
- [ ] MauiDev `check-extension-version.py` compares `extension/vscode/package.json` `"version"` to `Directory.Build.props` `<Version>`. It does not read `package-lock.json`. This pass the extension file was still `1.2.3` after props moved to `1.2.4`, and CI failed. Set `package.json` in the same edit as props.
- [ ] After each child repo is pushed, update the gitlink in `MauiEssentials` and push the parent. Push children first. A rebase of a child after the parent commit leaves the parent pointing at a SHA that is not on the remote. Do not force-push. Parent message used here: “Point NetworkMonitor, AppReview, and CommunityToolkitPlus at the CI fixes.”
- [ ] NuvexaDB does not create a GitHub Release on a push to `main`. `publish-release` runs only when `github.ref_type == 'tag'` and every needed job succeeded. After the version bump, tag that same commit (`git tag v1.0.8 <sha>` and `git push origin v1.0.8`). Previous tags on this repo are lightweight. If a **published** release `v<Version>` already exists, CI stops after version alignment. A tag with no release yet still builds. Tagging the SHA while the `main` run is still going cancels that run (concurrency group is the commit). Tagging after `main` is green starts a second full run. The Windows `--gate` step can flake: the 10k-insert check is `1.5×` LiteDB with no absolute floor, unlike the point-get checks which allow `+50ms`. The same `73a5e88` passed on `main` and failed the tag’s Windows SLO. Re-run failed jobs (`gh run rerun <run> --failed`) rather than moving the tag. The public Releases page stays on the previous version until that tag run is green.

## 9. Documentation in each repository

Update living docs in the same change as the code. Leave history alone.

Update:

- [ ] Product `README.md`, `AGENTS.md`, `llms.txt`, `llms-full.txt`, `USER-GUIDE.md`, `SECURITY.md`, `FEATURE-MATRIX.md`, `ARCHITECTURE.md`, `DESIGN.md`, `DESIGN-PLAN.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `docs/getting-started.md`, `docs/known-limitations.md`.
- [ ] Hub `MauiEssentials/README.md` supported-versions table, `AGENTS.md`, `llms.txt`, `llms-full.txt`, `docs/getting-started.md`, `docs/architecture.md`.
- [ ] `NETEssentials/README.md` design rule. ApiLens is the new TFM only.
- [ ] Package `src/**/README.md` “Target framework” and `Version \`x.y.z\`` lines.
- [ ] Current version labels only: `**Version:**`, `**Status:**`, `Version \`…\``, `Supported:`, extension README “version is”.
- [ ] Nuvyn payload templates that agents copy into apps: `constitution.md`, `templates/plan.md`, `templates/quickstart.md`, `reference/constraints.md`. List both platform TFMs. Android floor is split. Quickstart `-f` for Windows is the new TFM (`net11.0-windows10.0.19041.0`). Other `-f` examples are one TFM, the new one, when the command is the primary sample.
- [ ] NuvexaDB `docs/architecture.md`, `docs/whitepaper.md`, `docs/Integration/dotnet.md`. Native iOS stays on the plain TFM (`net11.0`) with `PublishAotUsingRuntimePack`. Do not retarget Native to `net11.0-ios` (`NETSDK1203`). Console sample command is `-f net11.0`. README sample lines match the csproj: WPF, WinUI, and Uno samples are the new TFM only.
- [ ] `docs/getting-started.md` pack matrix: Ubuntu, macOS, and Windows rows list both TFMs. WPF and WinUI pack lines name the new Windows TFM only. Avalonia packs the new TFM. Uno packs both.

Leave unchanged:

- [ ] `CHANGELOG.md` old sections. Prepend a new section for the new version. Do not rewrite the old version’s bullets.
- [ ] `content/blogs/*` and `hardened-releases` pages. They describe the release that shipped.
- [ ] Sentences that name an old version as a compatibility floor (`maui-dev 1.2.0+`, “`--no-update-check` shipped in 1.2.2”).
- [ ] `docs/plans/*` and `docs/tool-ideas/*` unless they are the current support statement a developer follows. This pass left them as historical plans.

Wording traps:

- [ ] WPF, WinUI, and Avalonia READMEs, AGENTS, architecture, and known limitations say the new TFM only. A script that appends `, net11.0` onto `net10.0` makes those pages wrong.
- [ ] Uno keeps both TFMs, including both `*-desktop` TFMs.
- [ ] MAUI MVVMExpress Core and hosts keep both. Testing and the test projects are the new TFM only.
- [ ] “API 21+” next to a `net11.0-android` token is wrong. Use the split sentence.
- [ ] NuvexaDB sample README must not say the WPF sample is both `net10.0-windows` and `net11.0-windows`. The sample csproj is the new Windows TFM only.

## 10. Website (`nuvyntralabs.github.io`)

Living pages, not the blog:

- [ ] `content/packages.ts` — each package `"version"` matches the csproj `PackageId`. `"Current NuGet is X"` and `"the same X pack"` move to the new version. A release note that is only `"X. Current nuget.org pack."` becomes the new version plus “Adds .NET 11 targets.” Catalog sentence for CLIs and “Shared libraries at 0.1.x” moves too.
- [ ] `content/mvvmexpress.ts`, `wpf-mvvmexpress.ts`, `desktop-mvvmexpress.ts` `version` fields and `hostTfms`. Avalonia `net11.0`. Uno both TFMs plus both desktop TFMs. WinUI `net11.0-windows10.0.19041.0`. WPF `net11.0-windows10.0.17763.0`. Testing text says the new TFM.
- [ ] `content/uikit.ts`, `nuvyn.ts`, `nuvexadb.ts`, `toolkits.ts`, `ecosystem-whitepaper.ts` current version fields. NuvexaDB `publishedTag` / `releaseTag` follow the new version. One whitepaper sentence still said “MVVMExpress 1.3.0 is the application shell” after the version field was 1.3.1. Search the file for the old number after the field edit.
- [ ] `content/nuvexadb/source/**` is a copy of the repo docs. Update it in the same edit as `MauiEssentials/NuvexaDB/docs`. Include `architecture.md`, `whitepaper.md`, `Integration/dotnet.md`, `README.md`, and prepend `changelog.md`.
- [ ] `lib/llm-context.ts`, `app/page.tsx`, site `README.md` current product versions (MauiDev, Nuvyn, NuvLoc).
- [ ] HttpForge sentences that said “Core is net10.0” become “Core targets net10.0 and net11.0”.
- [ ] Android API wording on package and UIKit pages uses the split floor.
- [ ] Do not retarget `content/blogs/**` or `content/hardened-releases.ts`.
- [ ] Do not globally replace `1.0.1` or `1.0.7`. Several packages share an old number and the new numbers differ. Update one package object at a time from its `PackageId`.
- [ ] A chained replace of “Current NuGet is 1.0.0” → 1.0.1 and then “Current NuGet is 1.0.1” → 1.0.2 bumps WPF twice. Set WPF to its own new version in a separate edit.
- [ ] Compare `"version"` in `packages.ts` to every packable `PackageId` before finishing. This pass ended with zero mismatches on the version **fields**. Prose and tables still lagged. Search the site again for the old version standing alone (`Current packages are 1.3.0`, `Install 1.1.0`, `HttpForge 1.1.1`, `Pulse 1.0.1`, `Nuvyn CLI 1.2.0`, `0.1.1 is in source`, `ApiLens` `0.1.0`, `NuvexaMQ 0.1.1`).
- [ ] Prepend a release-note string on each package whose first note is not the new version. Wording used: “Adds .NET 11 targets alongside .NET 10. .NET 11 Android requires API 24. No API change.” Exceptions: WPF, Avalonia, and WinUI moved to `net11.0` only. AppReview’s note must say `net10` still uses Play `ReviewManager` and `net11` opens the store listing. Do not mark an older note “Current pack” after the new note is prepended.
- [ ] Getting started gained a “.NET 11” callout: keep the old TFM, add the new one, Android API 24 on the new TFM, WPF / Avalonia / WinUI are the new TFM only, Uno keeps both, shared libraries stay on `net8` and `net9`, CLI tools are the new TFM only.
- [ ] `nuvyntralabs.github.io` is its own git repo. Commit and push it separately from `MauiEssentials`. The site commit for the second docs pass is `8ba4b21`.
- [ ] After that pass these lines still say only the old TFM. Fix them before treating the site as the support statement, and do not copy them into the next move:
  - `content/desktop-mvvmexpress.ts` diagram “Testing … net10.0 fakes”, template row “net10.0 ViewModels and tests”, and the TFM table “Core, Validation, Pagination, Testing / net10.0”. Avalonia and WinUI Core are `net11.0`. Uno Core is `net10.0;net11.0`. Validation, Pagination, and Testing are `net11.0` on all three.
  - MVVMExpress testing page summary still says “net10.0 ViewModels”. The testing project is `net11.0`. The paragraph under it already says that.
  - WPF guide “shared net10.0 library”. WPF Core is `net11.0`. HttpForge Core is both TFMs.
  - `maui-dev migrate` sample and `MauiDev.Core` `MigrateEngine` still say packages target `net10.0` and the next step is `net10.0-android` / `net10.0-ios`. The site sample matches the tool. Update the tool and the sample together.
  - MVVMExpress `templates/maui-app` `PackageReference` versions are still `1.3.0`. The library and the IDE extension are `1.3.1`. The site says the scaffold still references `1.3.0`. Bump those references on the next move, or in a follow-up, and then delete that sentence.
- [ ] One website commit changed historical `content/blogs/` posts from Android API 21 to API 24 while the posts still say they target `net10.0`. That is wrong for `net10`. Do not edit those posts on the next move. A checkout to restore them was blocked after they had already been pushed.
- [ ] The site was not built. `npm` is not installed. After Node is available, build and open the package page, UIKit page, Nuvyn page, NuvexaDB page, getting started, and one desktop MVVMExpress page.

## 11. Build matrix

Run these. Record the command and the result in `REPORT.md`.

- [ ] Non-MAUI multi-target library: `~/.dotnet/dotnet build -c Release` with no `-f`, so net8, net9, net10, and net11 all build.
- [ ] Single-target library and CLI: build the new TFM.
- [ ] MAUI library: `/usr/local/share/dotnet/dotnet build -c Release -f net11.0-android`. Then a second build or restore that still includes the old TFM, because `-f` does not prove the old TFM restores.
- [ ] Project that references a `netstandard2.0` generator: build with `-f` only.
- [ ] WPF and WinUI Windows TFMs: build on Windows. This Mac stops with `NETSDK1100`. Core test projects for those families do build here.
- [ ] NuvexaDB Visual Studio: `dotnet build -f net11.0` on the non-Windows TFM. VSIX publish stays `-f net8.0-windows` on the Windows runner.
- [ ] Nuvyn payload `MauiApp1` `-f net11.0-android` with the in-repo `ProjectReference`s.
- [ ] AppReview sample restore with both Android TFMs in the project (no `-p:TargetFrameworks` override).

## 12. Tests

- [ ] `dotnet test -c Release -f net11.0` on every test project. Test projects are single-target on the new TFM.
- [ ] Multi-target libraries that have multi-target tests (NuvexaMQ, and any test csproj that lists four TFMs): run the suite once per TFM, not only the new one.
- [ ] LocalStore: two tests need Firebird 5 `isql`. This machine does not have it. The other LocalStore tests passed. Re-run those two when `isql` exists.
- [ ] WinUI and WPF window test projects do not run on macOS. Run them on Windows.
- [ ] After a version bump, re-run Nuvyn, MauiDev, and Performance tool-update tests. They use hard-coded version JSON on purpose. Do not edit that JSON to match the package version.
- [ ] Nuvyn `HostProofTests` still expect the **copied** template to warn “no Nuvyntra PackageReference”. The `Exists` project references are for the repo tree. A test that copies the template to a temp folder must still pass.

## 13. Sample apps

- [ ] Build every MAUI sample `-f net11.0-android` with the system `dotnet`.
- [ ] Signed APK path: `bin/Release/net11.0-android/*-Signed.apk`. Package id is the file name without `-Signed.apk`.
- [ ] Device smoke, then uninstall: `adb uninstall`, `adb install -r`, `logcat -c`, monkey launcher, wait, fail if `FATAL EXCEPTION` or process death names the package, `adb uninstall` again.
- [ ] Samples that failed a combined restore on this pass and still need a check on a machine with the missing pack: MVVMExpress `Plugin.Maui.MVVMExpress.Sample` (`Microsoft.NETCore.App.Runtime.Mono.osx-arm64` 10.0.15). AppReview’s combined restore was fixed by the Play Review split. Confirm it still restores after the next workload update.
- [ ] Desktop samples (WPF, WinUI, Avalonia, Uno, NuvexaDB WPF/WinUI/Uno): build on a machine that has those workloads. Avalonia `net11.0` can build on macOS. WPF and WinUI cannot.
- [ ] NuvexaDB console sample is `net11.0` and can build with `~/.dotnet/dotnet`.

## 14. Order of work for the next TFM

1. [ ] Read this file, `STATUS.md`, and `REPORT.md`. If `STATUS.md` disagrees with the tree, fix the status file before editing products.
2. [ ] Install the new SDK and the MAUI workload. Read the workload’s Android minimum (`XA4216` was API 24 on .NET 11). Do not copy 24 forward without that check.
3. [ ] Retarget one product at a time. Multi-target keeps the previous TFM, including every platform twin. Single-target moves. A `TargetFrameworks` value with no semicolon is single-target.
4. [ ] Fix `NU1510` (including after the CI pin in section 8), `NU1605`, `NU1201`, `NU1903`, `XA4216`, Play binding `CS0234`, and resizetizer failures before calling the product done.
5. [ ] Bump one patch on every packable library. Run `check-versions.py` and MauiDev `check-extension-version.py`. Update any test that prints `ReadAssemblyVersion`.
6. [ ] Update that product’s living docs and the matching website pages in the same change. Prepend changelog and release notes. Leave old changelog sections and `content/blogs/` alone.
7. [ ] Build with the same command CI will use: the pinned `run-plugin-ci.py` for unit tests, both Android TFMs for MAUI libraries, and `-warnaserror` where the project treats warnings as errors.
8. [ ] Device-smoke MAUI samples on the new Android TFM, then uninstall.
9. [ ] Update parent workflows last. Push each child repo, then move the `MauiEssentials` gitlink and push the parent.
10. [ ] Diff `packages.ts` `"version"` fields and the surrounding sentences against `PackageId` versions. Search for the old TFM used as the only target.
11. [ ] For NuvexaDB, tag `v<Version>` on the release commit and wait until `publish-release` is green. A green `main` run does not publish the release.
12. [ ] Write the results into `REPORT.md` and replace the Pending list in `STATUS.md`.

## 15. Still open after the .NET 11 pass

These are not reasons to redo the retarget. They are the gaps a .NET 12 pass must not copy forward as if they were finished.

- [ ] WinUI and WPF Windows TFMs were not built or tested on this Mac (`NETSDK1100`).
- [ ] The docs site was not built or opened in a browser. Node and npm are not on `PATH`. The source is on `main` at `8ba4b21`.
- [ ] LocalStore Firebird tests need Firebird 5 `isql`.
- [ ] MVVMExpress sample Android restore still asks for `Microsoft.NETCore.App.Runtime.Mono.osx-arm64` 10.0.15. Do not drop Mac Catalyst.
- [ ] `nuvyn init` still writes published NuGet versions. Those feeds do not include the new TFM until the packages are published.
- [ ] Desktop guide TFM table, MVVMExpress testing summary, and `maui-dev migrate` still describe `net10.0` as the current target. See section 10.
- [ ] MVVMExpress scaffold `PackageReference` versions are still `1.3.0`.
- [ ] Some historical blog posts say Android API 24 while they still claim `net10.0`. Leave them. Do not “fix” them by editing the old post body.
- [ ] `docs/plans/` and `docs/tool-ideas/` still mention only `net10.0`. They were left on purpose.
- [ ] NuvexaDB `v1.0.8` was tagged on `73a5e88`. The first tag run failed the Windows SLO gate. Failed jobs were re-run. Confirm https://github.com/nuvyntralabs/NuvexaDB/releases/tag/v1.0.8 exists before calling that release done.
- [ ] GitHub Actions for the three plugin fixes is on `main` (`NetworkMonitor` `2d9f184`, `AppReview` `4e5ad48`, `CommunityToolkitPlus` `92d3d39`, catalog `6a63ff6`). Re-check those three workflows if a later commit moved the same files.
