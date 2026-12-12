# .NET 11 migration status

Pause and resume from this file. The .NET 11 commits are on `main` for every product repo and for `nuvyntralabs.github.io`. The previous uncommitted retarget was discarded and the work below was redone from `net10.0`.

SDK used for verification: `11.0.100` with the MAUI workload `11.0.0`. .NET 8.0.428 and 9.0.321 are installed under `~/.dotnet` so multi-targeted libraries can still be built. The system install at `/usr/local/share/dotnet` does not include the .NET 8 or 9 targeting packs, and `/usr/local/share/dotnet` is not writable without admin.

## Decisions

- Multi-targeted projects keep `net10.0` and add `net11.0` (and the same for each platform TFM). `net8.0` and `net9.0` stay where they already existed.
- A project with a single `TargetFramework` moves from `net10.0` to `net11.0`.
- `CHANGELOG.md` history is left unchanged. Current README, AGENTS, and CI text is updated.
- Documentation moves with the phase that is actually migrating. When a phase starts, update that phase’s repository docs (README, AGENTS, `llms.txt`) and the matching living pages on `nuvyntralabs.github.io` in the same phase. Do not rewrite docs for a product whose phase has not started. Versioned release posts stay as the history of the version that shipped. `CHANGELOG.md` history is not rewritten.
- Android check, when a phase reaches samples: build, install, launch, fail if logcat shows a startup crash, uninstall. Device: moto g32 `ZD222DQMQ3`. `adb` is `~/Library/Android/sdk/platform-tools/adb` (not on `PATH`).
- Commits and pushes happen only when you ask. The .NET 11 work is now on `main`.

## Phases

| Phase | Scope | Status |
| --- | --- | --- |
| 1 | Guard, Result, TimeKit, DataMask, Identifiers, ObjectKit, ApiLens, NuvexaMQ | Complete. Builds and tests passed. |
| 2 | MAUI plugin libraries: retarget, fix package breaks, `dotnet test -f net11.0` | Complete, except two LocalStore Firebird tests that need a local Firebird 5 install. |
| 3 | Build each MAUI library and sample for `net11.0-android` | Complete. 47 libraries passed. 46 samples passed. AppReview combined restore is fixed (Play Review 2.0.1.11 on net10, 2.0.2.8 on net11). MVVMExpress sample still needs the Mono macOS pack listed under Pending. |
| 4 | Device smoke for every MAUI Android sample, then uninstall | Complete. 47 samples installed, launched, and uninstalled on moto g32. None crashed at startup. |
| 5 | MVVMExpress, Avalonia, Uno, WinUI, WPF, UIKit, Pulse, LuminaPlayground, CommunityToolkitPlus | Complete in the tree. WinUI and WPF Windows targets are still pending a Windows build. |
| 6 | NuvexaDB, Nuvyn, MauiDev, NuvLoc | Complete in the tree. The Nuvyn payload host builds in-repo through `Exists()` project references. `nuvyn init` still writes published NuGet versions. |
| 7 | Parent catalog workflows, templates already covered inside repos, migration report finalized | Workflows and the report are edited. GitHub Actions has not been run. |

## Pending

These are still open. The code, living docs, and website source in the working tree are otherwise done. The reusable change list is `TFM-MIGRATION-CHECKLIST.md`.

- GitHub Actions has not been confirmed green. The commits are on `main`, so the workflows can run from GitHub.
- WinUI and WPF Windows targets were not built or tested on this Mac (`NETSDK1100`). They need a Windows machine.
- The docs site was not built or opened in a browser. Node and npm are not on `PATH`.
- Two LocalStore tests still need Firebird 5. `isql` is not installed. The other LocalStore tests passed.
- The MVVMExpress sample Android build still fails restore. The project also lists Mac Catalyst, so restore asks for `Microsoft.NETCore.App.Runtime.Mono.osx-arm64` 10.0.15. That pack is not installed under `/usr/local/share/dotnet/packs` and is not on nuget.org. Do not drop Mac Catalyst to hide it.
- `nuvyn init` still writes the published NuGet versions. A generated app outside this repo will not compile for .NET 11 until those packages are published. The in-repo host builds through the guarded project references. `HostProof` still expects a copied template to have no Nuvyntra `PackageReference`.

## Resume

1. Read this file, `REPORT.md`, and the Pending list above. Do not reset repositories that this migration already changed. The retarget phases are finished in the working tree. What remains is the Pending list.
2. Retarget a repo that is still only on `net10.0` with `python3 net11-migration/retarget.py <repo>`. Multi-target lists keep `net10.0` and gain `net11.0`. A single `TargetFramework` moves to `net11.0`. It skips `CHANGELOG.md`.
3. Build MAUI projects with `/usr/local/share/dotnet/dotnet` (MAUI workload). Build multi-targeted non-MAUI libraries with `~/.dotnet/dotnet` so net8 and net9 packs are available.
4. Set `NUGET_HTTP_CACHE_PATH` to a writable directory. `~/.local/share/NuGet` is owned by root and makes NuGet audit fail.
5. Record results in `REPORT.md` and update the table above.
6. In the same phase, update that product’s repository docs and the matching living pages on `nuvyntralabs.github.io`. Leave versioned release posts unchanged. Do not edit docs for a later phase.
