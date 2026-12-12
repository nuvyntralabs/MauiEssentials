# .NET 11 migration report

The .NET 11 commits are on `main`. Later CI fixes and the docs-site follow-up are on `main` as well. See “After the first push” at the end of this file.

Machine: .NET SDK 11.0.100, MAUI workload 11.0.0, Android device moto g32 (`ZD222DQMQ3`) for later sample smoke tests.

## Rule applied

Multi-targeted projects keep `net10.0` and add `net11.0`, including platform TFMs such as `net10.0-android` and `net11.0-android`. Libraries that also target `net8.0` and `net9.0` still do. A project with one `TargetFramework` moves from `net10.0` to `net11.0`. Workflows that build the multi-target set install both `10.0.x` and `11.0.x`. Package versions were changed only where .NET 11 refused the .NET 10 package.

## Phase 1 — shared libraries

Verified with `~/.dotnet/dotnet` (SDKs 8.0.428, 9.0.321, and 11.0.100) so every targeted framework was built.

| Repository | Change | Verification |
| --- | --- | --- |
| Guard | `net8.0;net9.0;net10.0;net11.0`. Sample stays single-target `net11.0`. CI installs SDK 10 and 11. | Build and tests rechecked after `net10.0` was added back. |
| Result | Same four TFMs. | Tests 18/18 on each TFM. |
| TimeKit | Same four TFMs. | Tests 18/18 on each TFM. |
| DataMask | Same four TFMs. | Tests 32/32 on each TFM. |
| Identifiers | Same four TFMs. | Tests 44/44 on each TFM. |
| ObjectKit | Same four TFMs. Source generator stays `netstandard2.0`. | Tests 15/15 on each TFM. |
| ApiLens | Every project is `net11.0`. | Core tests 7/7. ASP.NET Core tests 3/3. Sample builds. |
| NuvexaMQ | `net8.0;net9.0;net10.0;net11.0`. Self-contained publish stays on `net11.0`. Desktop (Avalonia) builds. | Tests rechecked on all four TFMs. |

### ApiLens package changes

.NET 11 treats `Microsoft.Extensions.Hosting.Abstractions` as part of the shared framework (`NU1510` if the package is referenced directly).

- Removed `Microsoft.Extensions.Hosting.Abstractions` from `NuvyntraLabs.NET.ApiLens.Http` and `NuvyntraLabs.NET.ApiLens.EntityFrameworkCore`. The projects still compile; the assembly comes from the `net11.0` targeting pack.
- `Microsoft.Extensions.Http` 10.0.1 → 11.0.0.
- `Microsoft.EntityFrameworkCore.Relational` 10.0.1 → 11.0.0.
- `Microsoft.EntityFrameworkCore.Sqlite` 10.0.1 → 11.0.0 in the sample and ASP.NET tests.
- Removed the direct `SQLitePCLRaw.lib.e_sqlite3` 2.1.13 pin. EF Core 11 uses `SQLitePCLRaw.bundle_e_sqlite3` 3.0.5 and the `SQLite` 3.53.4 package, so the old GHSA pin no longer applies.

### NuvexaMQ code change

`CommandPathTests` expected a `net10.0` build output folder. It now expects `net11.0`.

## Phase 2 — MAUI plugin libraries

Each plugin library keeps its `net10.0` TFMs and adds the matching `net11.0` TFMs. Pack and platform CI jobs build both. Unit-test projects that had a single `TargetFramework` stay on `net11.0`. README, AGENTS, and `llms.txt` list both. `CHANGELOG.md` history was not rewritten. `SecureStoragePlus/global.json` pins SDK `11.0.100`.

MAUI 11 references `Microsoft.Extensions.*` 11.0.0. Direct references that stayed on 10.x failed restore with `NU1605` (package downgrade). Those references were moved to 11.0.0.

Packages that .NET 11 now ships in the shared framework were removed, because referencing them produces `NU1510`:

- ApiCache: removed `Microsoft.Extensions.Logging.Abstractions` and `Microsoft.Extensions.Options`. Kept `Microsoft.Extensions.Http` 11.0.0. Test project `Microsoft.Extensions.DependencyInjection` is 11.0.0.
- ApiResilience: removed `Hosting.Abstractions`, `Logging.Abstractions`, and `Options`. Kept `Microsoft.Extensions.Http` 11.0.0.
- HttpForge: removed `DependencyInjection.Abstractions` and `Options`. Kept `Microsoft.Extensions.Http` 11.0.0.

`dotnet test -c Release -f net11.0` on every test project:

| Plugin | Result |
| --- | --- |
| ApiCache | 25 passed |
| ApiResilience | 13 passed |
| AppHealth | 27 passed |
| AppLock | 20 passed |
| AppReview | 13 passed |
| AppUpdate | 30 passed |
| BackgroundTasks | 10 passed |
| Biometric | 10 passed |
| BluetoothManager | 28 passed |
| BluetoothSerial | 2 passed |
| ClipboardPlus | 17 passed |
| DeepLinks | 43 passed |
| DeviceInfoPlus | 15 passed |
| DeviceOrientation | 27 passed |
| DeviceSession | 21 passed |
| Diagnostics | 16 passed |
| FeatureFlags | 45 passed |
| FileVault | 31 passed |
| FormValidation | 38 passed |
| GeoLocator | 23 passed |
| Geofence | 14 passed |
| HttpForge | 33 passed |
| JobQueue | 18 passed |
| KeepAwake | 3 passed |
| KeyboardManager | 22 passed |
| LeakAnalyser | 32 passed |
| LocalNotifications | 4 passed |
| LocalStore | 42 passed, 2 failed |
| MediaPipeline | 28 passed |
| NetworkDiagnostics | 15 passed |
| NetworkMonitor | 28 passed |
| Nfc | 32 passed |
| Observability | 23 passed |
| OfflineSync | 13 passed |
| Performance | 84 passed |
| PermissionFlow | 24 passed |
| Printing | 23 passed |
| PushRouter | 24 passed |
| RetryQueue | 22 passed |
| ScreenGuard | 3 passed |
| SecureSession | 26 passed |
| SecureStoragePlus | 20 passed |
| SharePlus | 23 passed |
| SmartUpload | 24 passed |
| TlsPin | 3 passed |
| VideoPipeline | 14 passed |
| VoipCore | 25 passed |

LocalStore's two failures are `Firebird_find_gte_and_or` and `Firebird_insert_find_replace_delete`. They throw because this Mac has no Firebird 5 tree (`bin/isql`). The migration did not change that test or the Firebird code. The other 42 LocalStore tests passed.

ApiCache still warns `IL3050` for reflection-based `JsonSerializer` in `ApiCacheClient.cs`. The project does not treat that warning as an error.

## Phase 3 — Android builds

.NET 11 MAUI rejects an Android deployment target below API 24 (`XA4216`, minimum `24.0`). Each migrated library and sample keeps its existing Android floor on `net10.0-android` (API 21, or API 23 for SecureSession) and sets `SupportedOSPlatformVersion` to 24.0 on `net11.0-android`.

`dotnet build -c Release -f net11.0-android`: 47 libraries passed. 46 samples passed. AppReview's sample failed that command because restore still evaluates `net10.0-android`, and `Xamarin.Google.Android.Play.Review` 2.0.2.8 conflicts with MAUI 10's AndroidX pin (`NU1107` on `Xamarin.AndroidX.Lifecycle.LiveData.Core`). Building that sample with only `net11.0-android` succeeded and produced the signed APK.

## Phase 4 — device smoke

All 47 signed `net11.0-android` sample APKs were installed on moto g32 `ZD222DQMQ3`, launched, and uninstalled. None logged a startup crash. UIKit was not included; that product is still on phase 5.

## Phase 5 — MVVM stacks, UIKit, Pulse, Lumina, CommunityToolkitPlus

Multi-target hosts keep `net10.0` and add `net11.0`, including Android, iOS, and Mac Catalyst. A library that a `net10.0` host still references was put back on `net10.0;net11.0` after the first retarget moved single-target projects to `net11.0` only (`NU1201`). Avalonia, WinUI, and WPF were single-target, so they moved to `net11.0`. WinUI hosts are `net11.0-windows10.0.19041.0`. WPF hosts are `net11.0-windows10.0.17763.0`. Uno Core stays `net10.0;net11.0`, and Uno hosts add `net10.0-desktop` and `net11.0-desktop`. The Uno app template is `net11.0-desktop`.

`net11.0-android` uses Android API 24. `net10.0-android` keeps API 21 (API 23 for SecureSession). `MauiVersion` is 10.0.90 on `net10` and 11.0.0 on `net11`. Direct references to assemblies that .NET 11 ships in the shared framework were removed (`NU1510`). Uno pins `System.Text.Json` 11.0.1 with central transitive pinning. A direct package reference was not added, because that is `NU1510` on `net11.0`.

`dotnet test -c Release -f net11.0`:

| Product | Result |
| --- | --- |
| MVVMExpress | 352 passed |
| AvaloniaMVVMExpress | 226 passed |
| UnoMVVMExpress | 226 passed |
| UIKit | 133 passed |
| Pulse | 31 passed |
| CommunityToolkitPlus | 109 passed |
| WinUI Core | 209 passed |
| WPF Core | 209 passed |
| LuminaPlayground | No test projects |

WinUI and WPF navigation and dialog tests target `net11.0-windows*` and stop with `NETSDK1100` on this Mac. Those hosts were not built here.

`net11.0-android` sample builds produced signed APKs for UIKit, Pulse, CommunityToolkitPlus, the three MVVMExpress samples, and the five Lumina apps. The UIKit sample icon is a path, not SVG text, because MAUI 11’s resizetizer throws `MissingMethodException` from SkiaSharp while shaping that icon. All 11 APKs were installed on moto g32 `ZD222DQMQ3`, launched, and uninstalled. None crashed at startup.

The MVVMExpress sample’s combined restore still asks for `Microsoft.NETCore.App.Runtime.Mono.osx-arm64` 10.0.15, which this machine does not have. The signed APK came from a `net11.0-android`-only build. The project file still lists both TFMs.

## Phase 6 — NuvexaDB, Nuvyn, MauiDev, NuvLoc

NuvexaDB keeps `net8.0;net9.0;net10.0;net11.0`. `Microsoft.Extensions.DependencyInjection.Abstractions` 11.0.0 is referenced only when the TFM is not `net11`, because `net11` treats that assembly as inbox (`NU1510`) and `net8` still needs the package. Nuvyn, MauiDev, and NuvLoc CLIs are `net11.0`. Their MAUI hosts keep `net10` and add `net11`.

| Product | Result |
| --- | --- |
| NuvexaDB | 80 passed on `net11.0` |
| Nuvyn | 78 passed |
| MauiDev | 61 passed |
| NuvLoc | 43 passed |

The NuvLoc sample built for `net11.0-android`, launched on the phone, and was uninstalled. `prove-host.sh` tests the generated host on `net11.0` and builds both `net10.0-android` and `net11.0-android`. The Nuvyn payload host calls MVVMExpress, UIKit, HttpForge, FormValidation, and KeyboardManager. In-repo builds use `Exists()`-guarded `ProjectReference`s. `nuvyn init` still writes published NuGet `PackageReference`s, and `HostProof` still expects a copied template to warn that none are present. The host’s Android floor is API 21 on `net10` and API 24 on `net11`. `Microsoft.Maui.Controls` is `10.0.110` on `net10` (KeyboardManager requires at least that) and `11.0.0` on `net11`.

## Phase 7 — parent workflows

`MauiEssentials/.github/workflows/plugin-ci.yml` and `plugin-repo-ci.yml` install SDK `10.0.x` and `11.0.x`. Unit tests use `net11.0`. Pack jobs list both `net10` and `net11`, including the Android, iOS, Mac Catalyst, and Windows pairs. `NuvexaDB/.github/workflows/ci.yml` installs `11.0.x` on the native, VS Code, Data Studio, and pack jobs. The pack job also installs `8.0.x` and `9.0.x` because the engine still targets those frameworks. The Visual Studio project targets `net8.0;net11.0` (and `net8.0-windows` on Windows). Its job installs SDK 8, 9, 10, and 11. `pack-vsix.sh` still publishes `-f net8.0-windows`. GitHub Actions was run after the push. The failures and fixes are in the next section.

## Documentation

Repository READMEs, AGENTS, and `llms.txt` for the migrated products list the new targets. Versioned release posts under `content/blogs/` stay as the release they describe.

## Version bump

Every packable library moved one patch forward for the .NET 11 targets. Examples: shared libraries `0.1.2`, ApiLens `0.1.1`, MVVMExpress `1.3.1`, UIKit `1.6.1`, NuvexaDB `1.0.8` (engine, bindings, and IDE packages), Nuvyn `1.2.1`, NuvLoc `1.1.3`, MauiDev `1.2.4` (the CLI and `Directory.Build.props` now match). WPF, WinUI, and Avalonia docs now say `net11.0` only. Living pages on the documentation site use the same versions. Product `CHANGELOG.md` files gained a new section. Older changelog sections were left in place.

Living pages on `nuvyntralabs.github.io` now describe the targets above: shared libraries `net8.0` through `net11.0`, ApiLens `net11.0`, MAUI plugins keeping `net10` and adding `net11` with Android API 24 on `net11`, MAUI MVVMExpress on both TFMs, Avalonia and WPF and WinUI on `net11.0`, Uno on `net10` and `net11` plus both desktop TFMs, and UIKit with the split Android floor. A second site commit (`8ba4b21`) filled in current version sentences and a getting-started .NET 11 callout. The docs site was not built in a browser; Node and npm are not on `PATH`.

## After the first push

These are the steps that only showed up once GitHub Actions ran. Do them on the next TFM move before calling the migration done. The checklist in `TFM-MIGRATION-CHECKLIST.md` is the ordered list.

1. Push each product repo, then update the `MauiEssentials` submodule pointer and push the parent. Children go first.
2. Reproduce each unit-test job with `run-plugin-ci.py --frameworks net11.0 --test --no-pack` on a clean copy. That script pins the library to `net11.0` only. Inbox packages then fail restore as `NU1510` even when `dotnet test -f net11.0` on the multi-target project succeeded. NetworkMonitor needed `Microsoft.Extensions.DependencyInjection.Abstractions` conditioned off `net11`. 28 tests passed after that.
3. CommunityToolkitPlus tests call `MauiApp.CreateBuilder()`. The Ubuntu runner cannot host that. The job runs on `macos-latest`. The same script passed 109 tests on this Mac.
4. AppReview: Play Review `2.0.1.x` targets Android 34 and the Android 36 compiler drops it (`CS0234`). `2.0.2.8` matches `net10.0-android` and has no `net11` asset. `AssetTargetFallback` passed locally and failed on the GitHub macOS pack. `net10` references `2.0.2.8` and calls `ReviewManager`. `net11` does not reference the package and `RequestAsync` opens the store listing. Both Android TFMs were rebuilt with `-warnaserror`.
5. Pulse’s CLI test expected the old assembly version (`maui-pulse 1.0.1`). MauiDev’s extension `package.json` was one patch behind `Directory.Build.props`. Both failed CI and were aligned.
6. NuvexaDB’s GitHub Release job is skipped on `main`. Tag `v1.0.8` on the release commit. The first tag run failed a flaky Windows SLO gate. The failed jobs were re-run. The Releases page stays on 1.0.7 until that run is green.
7. Search living docs for the old TFM used as the only current target. The desktop MVVMExpress guide, the MVVMExpress testing summary, and `maui-dev migrate` still say `net10.0` after the rest of the site was updated. Leave historical blogs and old changelog sections unchanged.
