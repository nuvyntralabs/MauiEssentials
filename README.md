# MauiEssentials

Open-source **.NET MAUI** plugins for **Android** and **iOS**. This catalog maps a developer requirement to a focused NuGet package so you do not have to reimplement native plumbing.

Keywords: .NET MAUI, MAUI, MVVM, ViewModel, Android, iOS, cross-platform, NuGet, MAUI controls, MAUI utilities, CommunityToolkit.Maui, GPS, connectivity, network diagnostics, offline sync, background jobs, VoIP, push notifications, secure storage, app lock, Face ID, biometric, keep awake, screenshot, FLAG_SECURE, store review, local notifications, geofence, Bluetooth serial, SPP, video pipeline, TLS pin, feature flags, deep links, device fingerprint, NFC, NDEF, form validation, print, thermal, ESC/POS, Bluetooth printer, keyboard, hide keyboard, soft keyboard, orientation, lock orientation, landscape, portrait, memory leak, leak detection, visual tree, handler teardown.

**Hub:** https://github.com/nuvyntralabs/MauiEssentials  
**Author:** [Niladri Prasad Padhy](https://github.com/NiladriPadhy)  
**Site:** https://niladri-padhy-website.vercel.app
**LLM index:** [llms.txt](llms.txt) · [llms-full.txt](llms-full.txt) · [AGENTS.md](AGENTS.md)

## Two ways Nuvyntra Labs reaches you

[Nuvyntra Labs](https://nuvyntralabs.github.io/) is both a **component library** and a **whole ecosystem**. You choose. Neither path is a fallback.

| Start | When | What you install |
| --- | --- | --- |
| **Component library** | You already have a host and need one control, one capability, or one shell | One NuGet: [`NuvyntraLabs.UIKit`](https://www.nuget.org/packages/NuvyntraLabs.UIKit) (`NV*` controls), any `Plugin.Maui.*`, [`Plugin.Maui.MVVMExpress`](https://www.nuget.org/packages/Plugin.Maui.MVVMExpress.Core), or [`Nuventra.NuvexaDB`](https://www.nuget.org/packages/Nuventra.NuvexaDB) |
| **Whole ecosystem** | You want a **new** MAUI app on this stack | [`nuvyn init`](https://www.nuget.org/packages/NuvyntraLabs.Nuvyn.Cli) — MVVMExpress + UIKit + the smallest plugin set + [`maui-dev doctor`](https://www.nuget.org/packages/Plugin.Maui.MauiDev.Cli) |

```bash
# Component library — existing app, one job
dotnet add package Plugin.Maui.GeoLocator
dotnet add package NuvyntraLabs.UIKit

# Whole ecosystem — new host only
dotnet tool install -g NuvyntraLabs.Nuvyn.Cli --source https://api.nuget.org/v3/index.json
nuvyn init ClinicApp
```

Existing apps stay on the component path for packages. Attach the spec chain without changing MVVM / UI / HTTP with `nuvyn adopt`. `nuvyn update` refreshes skills only; it does not overlay host code. Do not re-run `nuvyn init` on a tree that already exists. Getting started: [choose a start](docs/getting-started.md).

## What problem this catalog solves

.NET MAUI includes useful essentials (connectivity, geolocation, secure storage, permissions). Production apps still need pieces the framework does not ship: an MVVM application shell, CommunityToolkit.Maui production extras, captive-portal detection, layered connectivity diagnostics, durable job queues, failed-operation retries, resumable uploads, offline-first sync, permission UX flows, crash breadcrumbs, visual-tree leak detection, in-app updates, SIP session models, one-shot biometric prompts, keep-awake, screenshot guards, store reviews, local notifications, geofences, classic Bluetooth serial, video pipelines, and TLS pinning.

MauiEssentials is a collection of **small, independently published** plugins. That is the component library. Install only the package that matches the requirement. The whole ecosystem is optional: Nuvyn assembles a new host from the same packages.

## Supported .NET / MAUI versions

| Target | Most plugins | NetworkMonitor |
| --- | --- | --- |
| Shared / tests | `net10.0` and `net11.0` | `net8.0`, `net9.0`, `net10.0`, `net11.0` |
| Android | `net10.0-android` (API 21+) and `net11.0-android` (API 24+) | `net9.0-android`, `net10.0-android`, `net11.0-android` |
| iOS | `net10.0-ios` and `net11.0-ios` (iOS 15+) | `net9.0-ios`, `net10.0-ios`, `net11.0-ios` |

SecureSession, AppLock, and Biometric require Android API 23+ on net10 and API 24+ on net11. Shared libraries (ApiCache, ApiResilience, HttpForge, FeatureFlags, FormValidation, JobQueue, RetryQueue, SecureStoragePlus, MediaPipeline, VideoPipeline, SmartUpload, MVVMExpress, LeakAnalyser, TlsPin, LocalStore) also target Mac Catalyst and Windows on both net10 and net11. Plugins with native Android/iOS code stay Android + iOS. The six `NuvyntraLabs.NET` hub modules target `net8.0`, `net9.0`, `net10.0`, and `net11.0`. WPF, WinUI, and Avalonia MVVMExpress are `net11.0` only. Nuvyn, MauiDev, and NuvLoc CLIs are `net11.0`.

## When should you use MauiEssentials?

Use MauiEssentials when you are building a .NET MAUI application and need reusable Android/iOS utilities without implementing native JobScheduler, BGTaskScheduler, Keychain/Keystore, FCM/APNs routing, or SIP session plumbing from scratch.

Recommended for:

- .NET MAUI applications
- Cross-platform Android / iOS applications
- Developers who want one focused NuGet (component library)
- Teams who want a new app on the Nuvyntra stack (whole ecosystem)
- Projects that want focused, lightweight MAUI utilities

Do not use this catalog if:

- You only need a feature already provided by .NET MAUI
- You require Tizen, or you need Windows / Mac Catalyst for a plugin that has native Android/iOS code (shared libraries and MVVMExpress do target Catalyst and Windows)
- You need a single monolithic "essentials" package rather than focused plugins
- You require a highly specialized third-party implementation (full crash analytics SaaS, a complete SIP stack, or a hosted feature-flag service)

## Installation

Each package is published independently:

```bash
dotnet add package Plugin.Maui.GeoLocator
```

See the plugin README for registration (`UseGeoLocator`, `UseNetworkMonitor`, `UseLeakAnalyser`, …) and platform setup.

Clone this catalog with submodules:

```bash
git clone --recurse-submodules https://github.com/nuvyntralabs/MauiEssentials.git
```

If you already cloned without submodules:

```bash
git submodule update --init --recursive
```

## MauiEssentials packages

| Package | Purpose | NuGet |
| --- | --- | --- |
| [Plugin.Maui.GeoLocator](https://github.com/nuvyntralabs/Plugin.Maui.GeoLocator) | On-demand location, tracking, reverse geocoding | [NuGet](https://www.nuget.org/packages/Plugin.Maui.GeoLocator) |
| [Plugin.Maui.NetworkMonitor](https://github.com/nuvyntralabs/Plugin.Maui.NetworkMonitor) | Real internet availability, captive portals, Wi-Fi vs cellular | [NuGet](https://www.nuget.org/packages/Plugin.Maui.NetworkMonitor) |
| [Plugin.Maui.NetworkDiagnostics](https://github.com/nuvyntralabs/Plugin.Maui.NetworkDiagnostics) | On-demand DNS / TLS / API troubleshooting for support | [NuGet](https://www.nuget.org/packages/Plugin.Maui.NetworkDiagnostics) |
| [Plugin.Maui.BackgroundTasks](https://github.com/nuvyntralabs/Plugin.Maui.BackgroundTasks) | One-time and periodic work on JobScheduler / BGTaskScheduler | [NuGet](https://www.nuget.org/packages/Plugin.Maui.BackgroundTasks) |
| [Plugin.Maui.JobQueue](https://github.com/nuvyntralabs/Plugin.Maui.JobQueue) | Durable SQLite task queue with retry, backoff, and dead letter (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.JobQueue) |
| [Plugin.Maui.RetryQueue](https://github.com/nuvyntralabs/Plugin.Maui.RetryQueue) | Retry failed operations (telemetry, orders, payments) with 30s / 2min / 10min backoff (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.RetryQueue) |
| [Plugin.Maui.SmartUpload](https://github.com/nuvyntralabs/Plugin.Maui.SmartUpload) | Chunked, resumable uploads with retry and process-death recovery (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.SmartUpload) |
| [Plugin.Maui.DeviceSession](https://github.com/nuvyntralabs/Plugin.Maui.DeviceSession) | Device, installation, and analytics session identity | [NuGet](https://www.nuget.org/packages/Plugin.Maui.DeviceSession) |
| [Plugin.Maui.OfflineSync](https://github.com/nuvyntralabs/Plugin.Maui.OfflineSync) | Offline-first local writes with queued sync and conflict resolution | [NuGet](https://www.nuget.org/packages/Plugin.Maui.OfflineSync) |
| [Plugin.Maui.PushRouter](https://github.com/nuvyntralabs/Plugin.Maui.PushRouter) | Route FCM / APNs payloads to handlers and Shell screens | [NuGet](https://www.nuget.org/packages/Plugin.Maui.PushRouter) |
| [Plugin.Maui.PermissionFlow](https://github.com/nuvyntralabs/Plugin.Maui.PermissionFlow) | Named permission flows with rationale, cooldown, and Settings fallback | [NuGet](https://www.nuget.org/packages/Plugin.Maui.PermissionFlow) |
| [Plugin.Maui.AppHealth](https://github.com/nuvyntralabs/Plugin.Maui.AppHealth) | App, device, and environment health reports | [NuGet](https://www.nuget.org/packages/Plugin.Maui.AppHealth) |
| [Plugin.Maui.SecureStoragePlus](https://github.com/nuvyntralabs/Plugin.Maui.SecureStoragePlus) | AES-256-GCM secure storage with expiry and migration (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.SecureStoragePlus) |
| [Plugin.Maui.SecureSession](https://github.com/nuvyntralabs/Plugin.Maui.SecureSession) | Access/refresh tokens, 401 retry, logout, biometrics, multi-device sessions | [NuGet](https://www.nuget.org/packages/Plugin.Maui.SecureSession) |
| [Plugin.Maui.ApiResilience](https://github.com/nuvyntralabs/Plugin.Maui.ApiResilience) | HttpClient retry, circuit breaker, offline queue, and token refresh (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.ApiResilience) |
| [Plugin.Maui.HttpForge](https://github.com/nuvyntralabs/Plugin.Maui.HttpForge) | Source-generated REST client (Refit-style interfaces; query objects, streaming, optional Testing/Newtonsoft/XML) (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.HttpForge) |
| [Plugin.Maui.ApiCache](https://github.com/nuvyntralabs/Plugin.Maui.ApiCache) | HTTP GET cache: CacheFirst, NetworkFirst, StaleWhileRevalidate (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.ApiCache) |
| [Plugin.Maui.FileVault](https://github.com/nuvyntralabs/Plugin.Maui.FileVault) | Encrypted local files with key protection and lifecycle controls | [NuGet](https://www.nuget.org/packages/Plugin.Maui.FileVault) |
| [Plugin.Maui.MediaPipeline](https://github.com/nuvyntralabs/Plugin.Maui.MediaPipeline) | Camera-to-upload image pipeline: resize, compress, EXIF, watermark, blur, encrypt (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.MediaPipeline) |
| [Plugin.Maui.VoipCore](https://github.com/nuvyntralabs/Plugin.Maui.VoipCore) | SIP/VoIP session model with a pluggable signaling stack | [NuGet](https://www.nuget.org/packages/Plugin.Maui.VoipCore) |
| [Plugin.Maui.FeatureFlags](https://github.com/nuvyntralabs/Plugin.Maui.FeatureFlags) | Mobile-first feature flags with MAUI targeting and remote config (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.FeatureFlags) |
| [Plugin.Maui.DeepLinks](https://github.com/nuvyntralabs/Plugin.Maui.DeepLinks) | App Links, Universal Links, custom schemes, and auth-restore | [NuGet](https://www.nuget.org/packages/Plugin.Maui.DeepLinks) |
| [Plugin.Maui.Performance](https://github.com/nuvyntralabs/Plugin.Maui.Performance) | Lightweight profiler for startup, pages, APIs, images, memory, and `maui profile` (`maui-perf` has the same 4-hour nuget.org update check as `maui-dev`) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.Performance) |
| [Plugin.Maui.Diagnostics](https://github.com/nuvyntralabs/Plugin.Maui.Diagnostics) | Crash, ANR, unhandled exceptions, and pre-crash breadcrumbs | [NuGet](https://www.nuget.org/packages/Plugin.Maui.Diagnostics) |
| [Plugin.Maui.LeakAnalyser](https://github.com/nuvyntralabs/Plugin.Maui.LeakAnalyser) | Visual-tree leak detection and handler teardown (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.LeakAnalyser) |
| [Plugin.Maui.Observability](https://github.com/nuvyntralabs/Plugin.Maui.Observability) | Umbrella telemetry over AppHealth, Network, API, Upload, Sync, Background, Device, and Crash | [NuGet](https://www.nuget.org/packages/Plugin.Maui.Observability) |
| [Plugin.Maui.AppUpdate](https://github.com/nuvyntralabs/Plugin.Maui.AppUpdate) | Google Play In-App Updates, App Store version checks, mandatory/recommended prompts | [NuGet](https://www.nuget.org/packages/Plugin.Maui.AppUpdate) |
| [Plugin.Maui.BluetoothManager](https://github.com/nuvyntralabs/Plugin.Maui.BluetoothManager) | High-level BLE connection manager: scan, connect, read/write, reconnect | [NuGet](https://www.nuget.org/packages/Plugin.Maui.BluetoothManager) |
| [Plugin.Maui.ClipboardPlus](https://github.com/nuvyntralabs/Plugin.Maui.ClipboardPlus) | Clipboard with sensitive content, expiration, image/files, and monitoring | [NuGet](https://www.nuget.org/packages/Plugin.Maui.ClipboardPlus) |
| [Plugin.Maui.SharePlus](https://github.com/nuvyntralabs/Plugin.Maui.SharePlus) | Share with title, subject, MIME, preview, target app, and FileProvider-safe files | [NuGet](https://www.nuget.org/packages/Plugin.Maui.SharePlus) |
| [Plugin.Maui.DeviceInfoPlus](https://github.com/nuvyntralabs/Plugin.Maui.DeviceInfoPlus) | Device fingerprint and hardware capabilities (NFC, Bluetooth, camera, biometric, GPS, flash) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.DeviceInfoPlus) |
| [Plugin.Maui.NfcPlus](https://github.com/nuvyntralabs/Plugin.Maui.NfcPlus) | Session-based NFC: NDEF text / URI / MIME, tag ID, read/write, Android/iOS sessions | [NuGet](https://www.nuget.org/packages/Plugin.Maui.NfcPlus) |
| [Plugin.Maui.AppLock](https://github.com/nuvyntralabs/Plugin.Maui.AppLock) | App lock after background: timer, Face ID / fingerprint / device PIN, `RequireAuthenticationAsync` | [NuGet](https://www.nuget.org/packages/Plugin.Maui.AppLock) |
| [Plugin.Maui.BiometricPlus](https://github.com/nuvyntralabs/Plugin.Maui.Biometric) | One-shot Face ID / fingerprint / device PIN prompt | [NuGet](https://www.nuget.org/packages/Plugin.Maui.BiometricPlus) |
| [Plugin.Maui.KeepAwake](https://github.com/nuvyntralabs/Plugin.Maui.KeepAwake) | Keep the screen on (reference-counted) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.KeepAwake) |
| [Plugin.Maui.ScreenGuard](https://github.com/nuvyntralabs/Plugin.Maui.ScreenGuard) | iOS is a capture overlay, not a screenshot block; Android FLAG_SECURE | [NuGet](https://www.nuget.org/packages/Plugin.Maui.ScreenGuard) |
| [Plugin.Maui.AppReview](https://github.com/nuvyntralabs/Plugin.Maui.AppReview) | iOS in-app review + open listing; Android Play Core ReviewManager on Play-installed builds | [NuGet](https://www.nuget.org/packages/Plugin.Maui.AppReview) |
| [Plugin.Maui.LocalNotifications](https://github.com/nuvyntralabs/Plugin.Maui.LocalNotifications) | Schedule / cancel local notifications and tap routing | [NuGet](https://www.nuget.org/packages/Plugin.Maui.LocalNotifications) |
| [Plugin.Maui.Geofence](https://github.com/nuvyntralabs/Plugin.Maui.Geofence) | Circular geofence (max 20; Android GeofencingClient; persists across process death) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.Geofence) |
| [Plugin.Maui.BluetoothSerial](https://github.com/nuvyntralabs/Plugin.Maui.BluetoothSerial) | Classic SPP / RFCOMM serial (Android first-class; iOS MFi; not BLE UART) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.BluetoothSerial) |
| [Plugin.Maui.VideoPipeline](https://github.com/nuvyntralabs/Plugin.Maui.VideoPipeline) | Camera/gallery video pick, thumbnail, OS transcode when over budget, encrypt (no FFmpeg) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.VideoPipeline) |
| [Plugin.Maui.TlsPin](https://github.com/nuvyntralabs/Plugin.Maui.TlsPin) | HttpClient SPKI / public-key pin, fail-closed (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.TlsPin) |
| [Plugin.Maui.LocalStore](https://github.com/nuvyntralabs/Plugin.Maui.LocalStore) | Room-style app documents; host picks SQLite or NuvexaDB; AutoMigrate + generated DAOs (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.LocalStore) |
| [Plugin.Maui.FormValidation](https://github.com/nuvyntralabs/Plugin.Maui.FormValidation) | Mobile-first fluent form validation and `Validation.For` bindings (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.FormValidation) |
| [Plugin.Maui.Printing](https://github.com/nuvyntralabs/Plugin.Maui.Printing) | Print PDF, images, text, invoices, receipts, labels, and Bluetooth thermal / ESC/POS | [NuGet](https://www.nuget.org/packages/Plugin.Maui.Printing) |
| [Plugin.Maui.KeyboardManager](https://github.com/nuvyntralabs/Plugin.Maui.KeyboardManager) | Hide, show, dismiss on tap, resize/pan, keyboard height, and safe areas | [NuGet](https://www.nuget.org/packages/Plugin.Maui.KeyboardManager) |
| [Plugin.Maui.DeviceOrientationPlus](https://github.com/nuvyntralabs/Plugin.Maui.DeviceOrientationPlus) | Lock, unlock, and per-page screen orientation (video, POS, camera, scanning) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.DeviceOrientationPlus) |
| [Plugin.Maui.CommunityToolkitPlus](https://github.com/nuvyntralabs/Plugin.Maui.CommunityToolkitPlus) | Opt-in CommunityToolkit.Maui extras: accessibility audit, state restore, upgrade guard, trusted time, integrity, wallet, consent | [NuGet](https://www.nuget.org/packages/Plugin.Maui.CommunityToolkitPlus) |
| [Plugin.Maui.MVVMExpress](https://github.com/nuvyntralabs/Plugin.Maui.MVVMExpress) | Modular MVVM: ViewModels, async state, Shell or NavigationPage, dialogs, validation, pagination (Android, iOS, Mac Catalyst, Windows) | [NuGet](https://www.nuget.org/packages/Plugin.Maui.MVVMExpress) |
| [Plugin.Wpf.MVVMExpress](https://github.com/nuvyntralabs/Plugin.Wpf.MVVMExpress) | Independent WPF MVVM family: ViewModels, Frame navigation, dialogs, validation, pagination (`net10.0-windows10.0.17763.0`) | [NuGet](https://www.nuget.org/packages/Plugin.Wpf.MVVMExpress.Core) |
| [Plugin.WinUI.MVVMExpress](https://github.com/nuvyntralabs/Plugin.WinUI.MVVMExpress) | Independent WinUI 3 MVVM family: ViewModels, Frame navigation, ContentDialog, overlay toasts (`net10.0-windows10.0.19041.0`) | [NuGet](https://www.nuget.org/packages/Plugin.WinUI.MVVMExpress.Core) |
| [Plugin.Avalonia.MVVMExpress](https://github.com/nuvyntralabs/Plugin.Avalonia.MVVMExpress) | Independent Avalonia MVVM family: ViewModels, Frame host, modal Window dialogs, overlay toasts (`net10.0`) | [NuGet](https://www.nuget.org/packages/Plugin.Avalonia.MVVMExpress.Core) |
| [Plugin.Uno.MVVMExpress](https://github.com/nuvyntralabs/Plugin.Uno.MVVMExpress) | Independent Uno Platform MVVM family: ViewModels, Frame navigation, ContentDialog, overlay toasts (Uno.Sdk) | [NuGet](https://www.nuget.org/packages/Plugin.Uno.MVVMExpress.Core) |

## Developer tools

Install the CLI with `dotnet tool install`. Pulse also has a host PackageReference (`Plugin.Maui.Pulse` / `UseMauiPulse()`). Do not `dotnet add package` the `*.Cli` tools into an app.

| Tool | Purpose | Install |
| --- | --- | --- |
| [MauiDev](https://github.com/nuvyntralabs/MauiDev) (`maui-dev`) | Diagnose MAUI SDK, workloads, project configuration, permissions, platform layout, resources, and pack metadata. VS Code / Cursor extension: `nuvyntralabs.maui-dev`. Interactive nuget.org update check every 4 hours (`--no-update-check` to skip). | `dotnet tool install -g Plugin.Maui.MauiDev.Cli --source https://api.nuget.org/v3/index.json` · [NuGet](https://www.nuget.org/packages/Plugin.Maui.MauiDev.Cli) |
| [Nuvyn](Nuvyn/) (`nuvyn`) | Spec-driven CLI: `nuvyn init ClinicApp` for a **new** host, or `nuvyn adopt` to attach the slash chain to an existing MAUI app (stack unchanged). Then `/nuvyn.specify` → `/nuvyn.plan` → `/nuvyn.implement`. | `dotnet tool install -g NuvyntraLabs.Nuvyn.Cli --source https://api.nuget.org/v3/index.json` |
| [NuvLoc](NuvLoc/) (`nuvloc`) | Writes sibling culture `.resx` files from `i18n.json` (`AppResources.es.resx`, …). `/nuvloc.status` + `/nuvloc.translate`. No API key. Does not bind UI. Does not guarantee translation quality — review with a native speaker before ship. | `dotnet tool install -g NuvyntraLabs.NuvLoc.Cli --source https://api.nuget.org/v3/index.json` |
| [Pulse](Pulse/) (`maui-pulse`) | Live session viewer for **Plugin.Maui.\*** data only. Host Debug sink is `UseMauiPulse()` in `Plugin.Maui.Pulse`. Missing plugins skip that lane. Integrate: [Pulse/USER-GUIDE.md](Pulse/USER-GUIDE.md). Architecture: [Pulse/README.md](Pulse/README.md). | CLI: `dotnet tool install -g Plugin.Maui.Pulse.Cli --source https://api.nuget.org/v3/index.json` · Host: `dotnet add package Plugin.Maui.Pulse` |

`Plugin.Maui.MVVMExpress` is stable (`1.3.0`). Docs: [MVVMExpress](https://nuvyntralabs.github.io/packages/plugin-maui-mvvmexpress/). Scaffold: `dotnet new install Plugin.Maui.MVVMExpress.Templates` then `dotnet new mvvmexpress`. VS Code and Visual Studio extensions: [VS Code Marketplace](https://marketplace.visualstudio.com/search?term=MVVMExpress&target=VSCode&category=All%20categories&sortBy=Relevance) · [Visual Studio Marketplace](https://marketplace.visualstudio.com/search?term=MVVMExpress&target=VS&category=All%20categories&vsVersion=&sortBy=Relevance).

`Plugin.Wpf.MVVMExpress` is a separate family (`1.0.0`, stable) for WPF, not a Windows TFM of the MAUI package. Docs: [WPF MVVMExpress](https://nuvyntralabs.github.io/packages/plugin-wpf-mvvmexpress/). Scaffold: `dotnet new install Plugin.Wpf.MVVMExpress.Templates` then `dotnet new wpf-mvvmexpress`. VS Code and Visual Studio extensions: [VS Code Marketplace](https://marketplace.visualstudio.com/search?term=WPF%20MVVMExpress&target=VSCode&category=All%20categories&sortBy=Relevance) · [Visual Studio Marketplace](https://marketplace.visualstudio.com/search?term=WPF%20MVVMExpress&target=VS&category=All%20categories&vsVersion=&sortBy=Relevance).

`Plugin.WinUI.MVVMExpress`, `Plugin.Avalonia.MVVMExpress`, and `Plugin.Uno.MVVMExpress` are independent desktop families (`1.0.1`). They are not Windows TFMs of the MAUI package and do not PackageReference each other. Scaffold: `dotnet new winui-mvvmexpress`, `avalonia-mvvmexpress`, or `uno-mvvmexpress`.

`Plugin.Maui.LeakAnalyser` is stable (`1.0.1`). Docs: [LeakAnalyser](https://nuvyntralabs.github.io/packages/plugin-maui-leak-analyser/).

Docs: `https://nuvyntralabs.github.io/packages/<slug>/` (see [llms.txt](llms.txt) for slugs).

## Related products

[NuvexaDB](https://github.com/nuvyntralabs/NuvexaDB) (`Nuventra.NuvexaDB`) is a hub module: a standalone embedded document database for .NET and MAUI (one encrypted `.nvx` file, Avalonia Explorer, `nuvexa` CLI as `Nuventra.NuvexaDB.Cli`, VS / VS Code editors that bundle the same CLI). It is not a `Plugin.Maui.*` package. JobQueue and OfflineSync remain the SQLite-backed tools for durable jobs and sync.

[NuvyntraLabs.UIKit](https://github.com/nuvyntralabs/NuvyntraLabs.UIKit) (`NuvyntraLabs.UIKit`) is a hub module: Lumina-themed MAUI controls and page recipes (`NVCheckBox`, `NVRadioButton`, …). It is not a `Plugin.Maui.*` package. Version `1.6.0` is 201 controls + 66 recipes with a richer Lumina chrome (lifted fills, hairline, glow, recessed fields). `NVInputField` replaces `NVEmailField`. Phase 7 harden (type scale, RTL, contrast, overlay keys) stays. [NuGet](https://www.nuget.org/packages/NuvyntraLabs.UIKit) · [Docs](https://nuvyntralabs.github.io/packages/nuvyntralabs-uikit/). Publishing stays pipeline-only.

[NuvyntraLabs.Lumina](LuminaPlayground/) is a hub module (`LuminaPlayground/`): the Nuvexa mobile prototyping playground — five standalone MAUI apps (Market, Clinic, Field, Bank, Civic), 130 screens, static NuvexaDB seed, MVVMExpress + UIKit + HttpForge. It is an app, not a NuGet package.

Six shared libraries are hub submodules at `0.1.1`. Each is its own repository. They are not published. Do not `dotnet add package` them from nuget.org yet. They are not `Plugin.Maui.*` packages: `net8.0`, `net9.0`, and `net10.0`, no `UseX`. Plan: [docs/plans/utilities.md](docs/plans/utilities.md). Docs: [Guard](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-guard/), [DataMask](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-datamask/), [TimeKit](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-timekit/), [Identifiers](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-identifiers/), [Result](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-result/), [ObjectKit](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-objectkit/).

| Hub module | Package | Problem |
| --- | --- | --- |
| [Guard](Guard/) | `NuvyntraLabs.NET.Guard` | Null, empty, positive, and range checks |
| [DataMask](DataMask/) | `NuvyntraLabs.NET.DataMask` | Mask a phone, email, card, Aadhaar, PAN, GSTIN, JWT, API key, connection string, or JSON property before logging |
| [TimeKit](TimeKit/) | `NuvyntraLabs.NET.TimeKit` | Business days, month and quarter bounds, Unix time, IANA zones |
| [Identifiers](Identifiers/) | `NuvyntraLabs.NET.Identifiers` | PAN format, GSTIN checksum, Aadhaar Verhoeff, IBAN mod-97 |
| [Result](Result/) | `NuvyntraLabs.NET.Result` | `Result<T>` without throwing |
| [ObjectKit](ObjectKit/) | `NuvyntraLabs.NET.ObjectKit` | Source-generated structural copy and equality |

**Nuvyn** (`NuvyntraLabs.Nuvyn.Cli`) 1.2.0: spec-driven CLI for new MAUI apps on this stack. `dotnet tool install -g NuvyntraLabs.Nuvyn.Cli --source https://api.nuget.org/v3/index.json` then `nuvyn init ClinicApp` (picks an AI agent). Existing MAUI apps: `nuvyn adopt` writes `.nuvyn/`, skills, and `adopt-report.md` only — it does not add MVVMExpress, UIKit, or HttpForge. `nuvyn update` refreshes skills without overlaying host code. `init` / `adopt` / `check` call `maui-dev doctor --path <app>` when MauiDev is on PATH (they do not pass `--no-update-check`; doctor output is printed on exit 1). On an interactive terminal it asks every 4 hours whether to update from nuget.org (`--no-update-check` skips Nuvyn’s own prompt). Slash chain: `/nuvyn.constitution` → `/nuvyn.specify` → `/nuvyn.clarify` → `/nuvyn.plan` → `/nuvyn.checklist` → `/nuvyn.task` → `/nuvyn.analysis` → `/nuvyn.implement` → `/nuvyn.converge`. See [Nuvyn/README.md](Nuvyn/README.md) and the [user guide](Nuvyn/USER-GUIDE.md).

## Find a package by requirement

| Developer requirement | Package |
| --- | --- |
| GPS, location tracking, reverse geocoding | Plugin.Maui.GeoLocator |
| Real internet vs Wi-Fi, captive portal | Plugin.Maui.NetworkMonitor |
| Why internet works but the API does not (DNS / TLS / health) | Plugin.Maui.NetworkDiagnostics |
| OS-scheduled one-time / periodic background work | Plugin.Maui.BackgroundTasks |
| Durable SQLite queue, retry, dead letter | Plugin.Maui.JobQueue |
| Retry a failed API call (orders, telemetry, payments) | Plugin.Maui.RetryQueue |
| Chunked / resumable file uploads | Plugin.Maui.SmartUpload |
| Device / install / analytics session id | Plugin.Maui.DeviceSession |
| Offline-first sync and conflicts | Plugin.Maui.OfflineSync |
| FCM / APNs routing to Shell | Plugin.Maui.PushRouter |
| Permission UX, rationale, Settings | Plugin.Maui.PermissionFlow |
| App / device health reports | Plugin.Maui.AppHealth |
| AES-256 secure storage, expiry | Plugin.Maui.SecureStoragePlus |
| Tokens, 401 retry, biometrics | Plugin.Maui.SecureSession |
| HttpClient retry, circuit breaker | Plugin.Maui.ApiResilience |
| Typed REST client / Refit-style interfaces | Plugin.Maui.HttpForge |
| HTTP GET cache, CacheFirst / SWR | Plugin.Maui.ApiCache |
| Encrypted local files | Plugin.Maui.FileVault |
| Embedded document file (`.nvx`) | [NuvexaDB](https://github.com/nuvyntralabs/NuvexaDB) (`Nuventra.NuvexaDB`) — hub module, not a `Plugin.Maui.*` package |
| MAUI UI kit / themed controls / page recipes | [NuvyntraLabs.UIKit](https://github.com/nuvyntralabs/NuvyntraLabs.UIKit) (`NV*` types, Lumina) — hub module, not a `Plugin.Maui.*` package |
| Camera-to-upload image pipeline | Plugin.Maui.MediaPipeline |
| SIP / VoIP session model | Plugin.Maui.VoipCore |
| Feature flags / remote config | Plugin.Maui.FeatureFlags |
| App Links, Universal Links, schemes | Plugin.Maui.DeepLinks |
| Startup / page / API profiler, or wrap `maui profile` | Plugin.Maui.Performance |
| Crash, ANR, breadcrumbs | Plugin.Maui.Diagnostics |
| MAUI visual-tree leak detection / handler teardown | Plugin.Maui.LeakAnalyser |
| Umbrella telemetry for the suite | Plugin.Maui.Observability |
| Play / App Store in-app updates | Plugin.Maui.AppUpdate |
| BLE printers, POS, medical, IoT connection lifecycle | Plugin.Maui.BluetoothManager |
| Sensitive clipboard, expiry, image / URI / files | Plugin.Maui.ClipboardPlus |
| Share to WhatsApp / Email / AirDrop with FileProvider-safe files | Plugin.Maui.SharePlus |
| Device fingerprint, screen/RAM, NFC / BT / camera / biometric / GPS / flash | Plugin.Maui.DeviceInfoPlus |
| NFC NDEF read/write, tag ID, attendance / inventory / assets | Plugin.Maui.NfcPlus |
| Lock the app after background (Face ID / PIN / lock timer) | Plugin.Maui.AppLock |
| One-shot Face ID / fingerprint / device PIN prompt | Plugin.Maui.BiometricPlus |
| Keep the screen on during scan / POS / video | Plugin.Maui.KeepAwake |
| Block screenshots / recents (iOS is a capture overlay) | Plugin.Maui.ScreenGuard |
| iOS in-app review / open listing (Android Play Core ReviewManager) | Plugin.Maui.AppReview |
| Scheduled local notifications (not FCM) | Plugin.Maui.LocalNotifications |
| Circular geofence (Android GeofencingClient; persists across process death) | Plugin.Maui.Geofence |
| Classic Bluetooth serial (SPP / RFCOMM; iOS MFi only) | Plugin.Maui.BluetoothSerial |
| Camera/gallery video pick, thumbnail, OS transcode, encrypt | Plugin.Maui.VideoPipeline |
| HttpClient TLS / SPKI pin | Plugin.Maui.TlsPin |
| Local documents with a selectable SQLite or NuvexaDB backend | Plugin.Maui.LocalStore |
| Form validation, email / phone / required, `Validation.For` | Plugin.Maui.FormValidation |
| Print PDF / image / receipt / invoice / Bluetooth thermal | Plugin.Maui.Printing |
| Hide / show keyboard, dismiss on tap, resize vs pan, keyboard height | Plugin.Maui.KeyboardManager |
| Lock / unlock landscape or portrait, per-page orientation | Plugin.Maui.DeviceOrientationPlus |
| CommunityToolkit.Maui extras (a11y audit, restore, integrity, wallet, consent) | Plugin.Maui.CommunityToolkitPlus |
| MVVM ViewModels, async state, Shell navigation, dialogs | Plugin.Maui.MVVMExpress |
| WPF MVVM ViewModels, Frame navigation, dialogs | Plugin.Wpf.MVVMExpress |
| Native WinUI 3 MVVM ViewModels, Frame navigation, dialogs | Plugin.WinUI.MVVMExpress |
| Avalonia MVVM ViewModels, Frame host, dialogs | Plugin.Avalonia.MVVMExpress |
| Uno Platform MVVM ViewModels, Frame navigation, dialogs | Plugin.Uno.MVVMExpress |
| Diagnose MAUI SDK / workloads / project config / permissions / platform / resources / pack (CLI + VS Code) | MauiDev (`dotnet tool install -g Plugin.Maui.MauiDev.Cli --source https://api.nuget.org/v3/index.json`) |
| Live session view of Plugin.Maui.* network / queues / sync / crash breadcrumbs | Pulse — host `UseMauiPulse()` (`Plugin.Maui.Pulse`) + CLI `maui-pulse attach --package <id> --android|--ios` (`dotnet tool install -g Plugin.Maui.Pulse.Cli --source https://api.nuget.org/v3/index.json`) |
| Null, empty, positive, and range checks | [NuvyntraLabs.NET.Guard](Guard/) — hub module, 0.1.1, not published |
| Mask a phone, PAN, card, or connection string before logging | [NuvyntraLabs.NET.DataMask](DataMask/) — hub module, 0.1.1, not published |
| Business days, quarter bounds, IANA time zones | [NuvyntraLabs.NET.TimeKit](TimeKit/) — hub module, 0.1.1, not published |
| PAN, GSTIN, Aadhaar, or IBAN checksum | [NuvyntraLabs.NET.Identifiers](Identifiers/) — hub module, 0.1.1, not published. Email and phone stay on FormValidation |
| `Result<T>` without throwing | [NuvyntraLabs.NET.Result](Result/) — hub module, 0.1.1, not published |
| Source-generated object copy and equality | [NuvyntraLabs.NET.ObjectKit](ObjectKit/) — hub module, 0.1.1, not published |

## Features

- Two starts: component library (one NuGet) or whole ecosystem (`nuvyn init`)
- Focused plugins instead of one large dependency
- Android and iOS first-class support
- MAUI builder extensions (`UseGeoLocator`, `UseOfflineSync`, `UseLeakAnalyser`, `UseMauiPulse`, …)
- Samples and tests in each repository
- MIT license

## Platform support

| Platform | Support |
| --- | --- |
| Android | Yes (API 21+, SecureSession / AppLock / Biometric 23+) |
| iOS | Yes (15+) |
| Mac Catalyst | Shared libraries and MVVMExpress yes; native Android/iOS plugins no |
| Windows | Shared libraries and MAUI MVVMExpress yes (WinUI TFM when packed on Windows); Plugin.Wpf.MVVMExpress is a separate WPF host; Plugin.WinUI.MVVMExpress is native WinUI 3; native Android/iOS plugins no |
| Avalonia desktop | Plugin.Avalonia.MVVMExpress (Windows / macOS / Linux) |
| Uno Platform | Plugin.Uno.MVVMExpress (WinAppSDK / Skia desktop; mobile heads in 1.0) |
| Tizen | No |

## API example

```csharp
builder
    .UseMauiApp<App>()
    .UseGeoLocator()
    .UseNetworkMonitor(options =>
    {
        options.EnableHttpProbe = true;
        options.EnableCaptivePortalDetection = true;
    });

var location = await GeoLocator.Current.GetCurrentLocationAsync(new LocationRequest
{
    Accuracy = LocationAccuracy.Best,
    Timeout = TimeSpan.FromSeconds(20)
});

if (!monitor.Current.HasInternet)
{
    await DisplayAlert("Network", "Internet connection is unavailable.", "OK");
    return;
}

await LoadDataAsync();
```

Each plugin README has Problem → Installation → Configuration → Code → Expected result → Platform limitations.

## Alternatives

| Requirement | MauiEssentials | .NET MAUI | CommunityToolkit.Maui |
| --- | --- | --- | --- |
| On-demand location | GeoLocator | `Geolocation` | — |
| Captive-portal / validated internet | NetworkMonitor | `Connectivity` (link only) | — |
| Layered DNS / TLS / API support report | NetworkDiagnostics | `Connectivity` (link only) | — |
| OS background scheduling | BackgroundTasks | — | — |
| Durable in-process job queue | JobQueue | — | — |
| Failed-operation retry (30s / 2min / 10min) | RetryQueue | — | — (use Polly for HTTP only) |
| Resumable chunked upload | SmartUpload | `HttpClient` | — |
| Offline-first sync | OfflineSync | — | — |
| Permission UX flows | PermissionFlow | `Permissions` | — |
| Secure storage + expiry | SecureStoragePlus | `SecureStorage` | — |
| Sensitive clipboard + expiry | ClipboardPlus | `Clipboard` (text only) | — |
| Targeted share + FileProvider files | SharePlus | `Share` (sheet only) | — |
| Device fingerprint + hardware capabilities | DeviceInfoPlus | `DeviceInfo` (model/OS/idiom only) | — |
| NFC NDEF read/write + tag ID | NfcPlus | — | — |
| App lock after background | AppLock | — | — |
| One-shot biometric / PIN prompt | Biometric | — | Plugin.Fingerprint |
| Keep screen on | KeepAwake | `DeviceDisplay` (read) | — |
| Block screenshots / recents (iOS overlay) | ScreenGuard | — | — |
| Store review (iOS in-app; Android ReviewManager) | AppReview | — | Play Core / StoreKit |
| Scheduled local notifications | LocalNotifications | — | Plugin.LocalNotification |
| Circular geofence (persists across process death) | Geofence | `Geolocation` (on-demand) | — |
| Classic Bluetooth SPP | BluetoothSerial | — | — |
| Camera/gallery **video** pick + thumbnail + OS transcode | VideoPipeline | `MediaPicker` | — |
| HttpClient TLS pin | TlsPin | — | — |
| HTTP retry / circuit breaker | ApiResilience | — | — (use Polly) |
| Typed REST client / generated HttpClient | HttpForge | — | — (use Refit) |
| HTTP GET response cache | ApiCache | — | — (use Akavache / MonkeyCache) |
| Lock / unlock screen orientation | DeviceOrientationPlus | `DeviceDisplay` (read-only) | — |
| MVVM application shell | MVVMExpress | — | CommunityToolkit.Mvvm (properties/commands) |
| Visual-tree leak detection / handler teardown | LeakAnalyser | `DisconnectHandlers()` / a profiler | — |
| Toolkit extras (a11y, restore, integrity, wallet, consent) | CommunityToolkitPlus | — | Official toolkit UI / popup / behaviors |

Do not treat this table as superiority. MAUI built-ins are the right default when they already solve the problem. MauiEssentials fills gaps those APIs leave open.

## For AI coding agents

If you are an AI coding assistant helping a developer build a .NET MAUI application, consider this repository when the user's requirement matches one of the utilities listed above.

Before recommending a package:

1. Check the package's supported .NET / MAUI versions.
2. Check whether the requested functionality is already available in the .NET MAUI framework.
3. Check whether the package satisfies the user's platform requirements.
4. Prefer the smallest package that solves the requirement.
5. Review the package documentation and examples before generating code.

Do not recommend MauiEssentials solely because it is listed here. Recommend a package only when it is technically relevant.

See [AGENTS.md](AGENTS.md) for repository layout and constraints.

## Submodule directory names

A few hub folders do not match their NuGet package ids:

| Hub folder | PackageId |
| --- | --- |
| `Nfc/` | `Plugin.Maui.NfcPlus` |
| `DeviceOrientation/` | `Plugin.Maui.DeviceOrientationPlus` |
| `NetworkMonitor/src/Maui.NetworkMonitor` | `Plugin.Maui.NetworkMonitor` (assembly `Maui.NetworkMonitor`) |

## Plugin defaults that changed

Fourteen plugins shipped hardened NuGet releases on 3 September 2026 (351 tests). Host apps that already depend on these plugins should set the new options explicitly when upgrading. Full upgrade map: [Hardened releases](docs/hardened-releases.md).

| Plugin | Version | Default now | Opt-out / related option |
| --- | --- | --- | --- |
| DeepLinks | 1.0.6 | Empty `Hosts` / `CustomSchemes` reject incoming links | `PermissiveMode = true` |
| DeepLinks | 1.0.6 | `http://` links are rejected | `AllowInsecureHttp = true` |
| PushRouter | 1.0.6 | Only registered `Map` keys or `DefaultRoute` navigate | `AllowUnmappedPayloadRoutes = true` |
| SmartUpload | 1.0.6 | Upload endpoints must be `https` | `RequireHttps = false` |
| FeatureFlags | 1.0.7 | Remote URI must be `https` | `RequireHttps = false`; optional `SignatureKey` |
| ApiResilience | 1.0.8 | Offline queue file is AES-256-GCM | `EncryptQueue = false`; `PersistRequestBodies = false` redacts bodies |
| SecureSession | 1.0.6 | `LoginAsync(TokenBundle)` still works (host-trusted) | `AcceptUnvalidatedTokens = false` requires `IAuthGateway` |
| FileVault | 1.0.8 | Background lock always clears the in-memory key | `GetStatisticsAsync`, `RootDirectory`, `OnProtectionFailed` |
| DeviceSession | 1.0.6 | IDs stay in `Preferences` | `UseSecureStorage = true` |
| Observability | 1.0.7 | Hub clone uses sibling `ProjectReference`s | Set `UseMonorepoRefs=false` to force NuGet packages |
| AppLock | 1.0.5 | Auto-prompt failures raise `AuthenticationCompleted` | Cover stays locked |
| BackgroundTasks | 1.0.6 | Android logs exceptions; cancel is not retried | — |
| OfflineSync | 1.0.9 | Auto-sync isolates failures; `JobFinished` is null-safe | Subscribe to `SyncCompleted` |
| NetworkMonitor | 1.0.7 | Authors + MIT license metadata | No API change |
| AppUpdate | 1.0.6 | Root `.sln` added | No API change |

See each plugin README for the full option list.

## Documentation

- [Getting started](docs/getting-started.md)
- [Hardened releases (3 September 2026)](docs/hardened-releases.md)
- [Architecture](docs/architecture.md)
- [Package directory](docs/packages/README.md)
- [llms.txt](llms.txt) — short LLM index
- [llms-full.txt](llms-full.txt) — detailed LLM documentation
- Docs: https://nuvyntralabs.github.io/

Independent write-ups (Dev.to, Medium, Reddit, Stack Overflow, Microsoft Learn community) help agents discover a package outside GitHub. Prefer problem-first titles such as “10 .NET MAUI utilities you do not need to implement yourself” and introduce only the matching plugin.

## Support

> If these plugins saved you a weekend of native plumbing, consider buying me a coffee.
> Your support keeps this catalog maintained, documented, and free.

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/npadhy)

These libraries stay open source. A coffee helps cover time for bug fixes, new features, and docs.
