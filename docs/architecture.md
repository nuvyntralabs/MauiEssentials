# Architecture

MauiEssentials is a **catalog**, not a monorepo product. Each plugin is an independent git repository, NuGet package, and submodule. Most plugins target .NET MAUI. `Plugin.Wpf.MVVMExpress`, `Plugin.WinUI.MVVMExpress`, `Plugin.Avalonia.MVVMExpress`, and `Plugin.Uno.MVVMExpress` are separate desktop families in the same catalog — they are not Windows TFMs of `Plugin.Maui.MVVMExpress` and do not PackageReference each other.

Nuvyntra Labs presents two faces from this catalog. The **component library** is one plugin or UIKit in any host. The **whole ecosystem** is `nuvyn init` assembling a new host from the same packages. An existing MAUI app can attach the slash chain with `nuvyn adopt` without changing MVVM / UI / HTTP. Nuvyn does not replace the catalog. Neither path is a fallback.

```
Component library                      Whole ecosystem
Developer requirement                  New MAUI host
        ↓                                      ↓
README / llms.txt map                  nuvyn init
        ↓                                      ↓
One plugin (or UIKit)                  MVVMExpress + UIKit
        ↓                              + smallest Plugin.Maui.*
src / samples / tests / README
llms.txt / AGENTS.md
```

`MauiDev/` is a developer tool (`Plugin.Maui.MauiDev.Cli` / `maui-dev`), not a runtime plugin. nuget.org reserved the ID `MauiDev.Cli`. `Pulse/` is a developer tool: `Plugin.Maui.Pulse.Cli` (`maui-pulse`) plus the host Debug sink `Plugin.Maui.Pulse` (`UseMauiPulse()`). It is a live session viewer for allow-listed `Plugin.Maui.*` data only — it does not replace those plugins. `Nuvyn/` is a developer tool (`NuvyntraLabs.Nuvyn.Cli` / `nuvyn`): spec-driven init of a **new** MAUI host, or `nuvyn adopt` to attach the slash chain to an existing app (stack unchanged). It is not a runtime plugin. `NuvLoc/` is a developer tool (`NuvyntraLabs.NuvLoc.Cli` / `nuvloc`): it writes sibling culture `.resx` files from `i18n.json` via `/nuvloc.status` and `/nuvloc.translate`. It does not bind UI and does not take an API key. `maui-dev`, `maui-pulse`, `nuvyn`, `nuvloc`, and `maui-perf` share a 4-hour nuget.org self-update prompt and the cache file `~/.nuvyntra/cli-updates.json`; they do not phone home. Nuvyn shells `maui-dev doctor --path <app>` and does not forward `--no-update-check` (MauiDev 1.2.1 rejects it). `Biometric/` ships `Plugin.Maui.BiometricPlus` because nuget.org reserved `Plugin.Maui.Biometric`. `NuvexaDB/` is a related-product hub module (`Nuventra.NuvexaDB` engine + `Nuventra.NuvexaDB.Cli` / `nuvexa`) — an embedded `.nvx` document database, not a `Plugin.Maui.*` package. The CLI is a PackAsTool and is also bundled in the VS Code and Visual Studio VSIX. `UIKit/` is a related-product hub module (`NuvyntraLabs.UIKit`) — Lumina MAUI controls and page recipes, not a `Plugin.Maui.*` package. `LuminaPlayground/` is a related-product hub module (`NuvyntraLabs.Lumina`) — the Nuvexa mobile prototyping playground (five standalone MAUI apps), not a NuGet. JobQueue and OfflineSync remain the SQLite tools for durable jobs and sync.

## Design rules

1. **One problem per package.** Descriptions name the problem (captive portal, durable queue, resumable upload), not “part of MauiEssentials”.
2. **Android and iOS first.** Shared `net10.0` and `net11.0` exist so tests and class libraries can reference the API. Native calls typically throw `FeatureNotSupported` on those TFMs. Android is API 21+ on net10 and API 24+ on net11.
3. **MAUI builder registration.** Plugins expose `UseX(...)` and a `Current` / `Default` accessor.
4. **Compose, do not replace the OS.** BackgroundTasks wraps JobScheduler / BGTaskScheduler. JobQueue is an in-process SQLite worker. RetryQueue retries failed named operations. PushRouter does not register FCM tokens. VoipCore does not ship PJSIP.
5. **Prefer the framework when it is enough.** `Connectivity`, `Geolocation`, `SecureStorage`, and `Permissions` remain the default if they already solve the request.

## How plugins relate

| Need | Start with | Often compose with |
| --- | --- | --- |
| Location | GeoLocator | PermissionFlow |
| Connectivity | NetworkMonitor | AppHealth, OfflineSync, ApiResilience, ApiCache |
| Production connectivity troubleshooting | NetworkDiagnostics | NetworkMonitor (watch vs diagnose) |
| Typed REST client | HttpForge | ApiResilience, ApiCache, SecureSession, SmartUpload ([integration](https://github.com/nuvyntralabs/Plugin.Maui.HttpForge/blob/main/Docs/integration.md)) |
| HTTP GET cache | ApiCache | ApiResilience, NetworkMonitor, OfflineSync, HttpForge |
| Uploads | SmartUpload | MediaPipeline, FileVault, JobQueue, HttpForge (JSON around the file) |
| Background work | BackgroundTasks | JobQueue |
| Durable jobs | JobQueue | BackgroundTasks, SmartUpload |
| Failed API / telemetry / payment retries | RetryQueue | JobQueue, ApiResilience, BackgroundTasks |
| Offline data | OfflineSync | NetworkMonitor, BackgroundTasks |
| Auth tokens | SecureSession | SecureStoragePlus, ApiResilience, HttpForge |
| Encrypted files | FileVault | MediaPipeline, SecureStoragePlus |
| Embedded document file (`.nvx`) | NuvexaDB (`Nuventra.NuvexaDB`) | FileVault (opaque files), JobQueue / OfflineSync (SQLite jobs and sync) |
| App documents (SQLite or `.nvx`) | LocalStore | NuvexaDB (direct), OfflineSync, JobQueue |
| Push taps | PushRouter | DeepLinks |
| Telemetry suite | Observability | AppHealth, Diagnostics, NetworkMonitor |
| Live Plugin.Maui.* session view | Pulse (`UseMauiPulse()` + `maui-pulse attach`) | NetworkMonitor, JobQueue, OfflineSync, Diagnostics, … (allow-list only) |
| Sibling culture `.resx` from `i18n.json` | NuvLoc (`nuvloc` + `/nuvloc.translate`) | Host UI binding (XAML / code — not NuvLoc) |
| Visual-tree leak detection | LeakAnalyser | Diagnostics (optional breadcrumbs), Performance (timings) |
| BLE peripherals | BluetoothManager | PermissionFlow |
| Clipboard | ClipboardPlus | — |
| Device fingerprint / capabilities | DeviceInfoPlus | FeatureFlags, Diagnostics |
| NFC NDEF read/write | NfcPlus | DeviceInfoPlus (`HasNfc`) |
| App lock after background | AppLock | SecureSession (tokens), DeviceInfoPlus (`HasBiometric`), Biometric (one-shot prompt) |
| One-shot biometric / PIN | Biometric | AppLock (workflow), DeviceInfoPlus (`HasBiometric`) |
| Keep screen on | KeepAwake | — |
| iOS capture overlay / Android FLAG_SECURE | ScreenGuard | AppLock (cover after background) |
| Store review (iOS in-app; Android ReviewManager) | AppReview | AppUpdate (binary update) |
| Scheduled local notifications | LocalNotifications | PushRouter (remote FCM / APNs routing) |
| Circular geofence (Android GeofencingClient; persists across process death) | Geofence | GeoLocator (on-demand GPS) |
| Classic Bluetooth SPP (iOS MFi only) | BluetoothSerial | BluetoothManager (BLE GATT), Printing (ESC/POS documents) |
| Camera/gallery video pick + thumbnail + OS transcode | VideoPipeline | MediaPipeline (images), FileVault, SmartUpload |
| HttpClient TLS / SPKI pin | TlsPin | ApiResilience (retry), HttpForge (typed clients) |
| Form validation / `Validation.For` | FormValidation | — |
| Soft keyboard hide / show / dismiss / avoidance | KeyboardManager | FormValidation |
| Screen orientation lock / per-page landscape | DeviceOrientationPlus | — |
| Themed MAUI controls / page recipes | UIKit (`NuvyntraLabs.UIKit`) | FormValidation, KeyboardManager, MVVMExpress (host, not PackageReference) |
| Null, empty, positive, and range checks | Guard (`NuvyntraLabs.NET.Guard`, hub module, 0.1.1) | Host only. Plugins do not reference it |
| Mask a phone, PAN, card, or connection string | DataMask (`NuvyntraLabs.NET.DataMask`, hub module, 0.1.1) | Diagnostics breadcrumbs stay on the host |
| Business days and IANA zones | TimeKit (`NuvyntraLabs.NET.TimeKit`, hub module, 0.1.1) | — |
| PAN, GSTIN, Aadhaar, IBAN checksum | Identifiers (`NuvyntraLabs.NET.Identifiers`, hub module, 0.1.1) | FormValidation (email, phone, required) |
| `Result<T>` without throwing | Result (`NuvyntraLabs.NET.Result`, hub module, 0.1.1) | — |
| Source-generated object copy and equality | ObjectKit (`NuvyntraLabs.NET.ObjectKit`, hub module, 0.1.1) | — |

## Observability

`Plugin.Maui.Observability` is the only umbrella package. It depends on AppHealth, NetworkMonitor, ApiResilience, BackgroundTasks, OfflineSync, SmartUpload, and DeviceSession. Recommend it only when the user wants a unified export path.

## Repository inspection order for agents

1. Hub [README.md](../README.md) or [llms.txt](../llms.txt)
2. [Hardened releases](hardened-releases.md) when upgrading DeepLinks, PushRouter, SmartUpload, FeatureFlags, or the other September 2026 1.x ships
3. Matching plugin README
4. Plugin `llms.txt` / `AGENTS.md`
5. `src/` public types
6. `samples/` registration and platform files
7. `tests/` for expected error behavior
