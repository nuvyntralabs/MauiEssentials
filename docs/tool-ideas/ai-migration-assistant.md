# AI Migration Assistant

**Status:** Analysis only. Recommended product bet. Not scheduled.  
**Captured usefulness:** 4 / 5.  
**Strategic fit:** 4.5 / 5.  
**Call:** Product.  
**Home:** `maui-dev migrate` in [MauiDev](https://github.com/nuvyntralabs/MauiDev).  
**Index:** [README.md](README.md).

Assist a Xamarin to .NET MAUI move, and a .NET 8 / .NET 9 MAUI move onto `net10.0`. The assistant writes a plan. It does not rewrite the app.

## 1. The job

A team has a Xamarin.Forms solution, or a MAUI solution still on `net8.0` / `net9.0`, and a date by which it must build on current MAUI. They need three lists:

1. Edits a tool can apply because they are mechanical and reversible.
2. Packages and APIs that have a known successor, where a human still applies the call-site change.
3. Files a tool must leave alone: custom renderers, effects, `DependencyService`, `MessagingCenter`, and handlers whose layout behavior is not a rename.

The captured row says “Xamarin → MAUI / .NET 8 → .NET 10 migration assistance.” Both hops are the same command. They are different rows in the report.

## 2. Who has it, and how often

This is a project, not a morning habit. A team runs it at the start of a migration sprint, again after each mechanical pass, and again in CI so a new `Xamarin.Forms` reference fails the build. Willingness to pay is the highest of the nine ideas because the work is budgeted and time-boxed. A written plan a squad can execute is easier to adopt than a chat transcript.

Four stars is the honest rating on the captured scale. People do not migrate every day. Strategic value for this catalog is the highest of the nine, because the successor packages are already published and `maui-dev migrate` already flags the old project shape.

## 3. What this catalog already does

`maui-dev migrate` (1.2) is a pointer, not a rewriter. From [maudev-next.md](../plans/maudev-next.md):

| Id | What it flags | Fix |
| --- | --- | --- |
| `MD600` | `net8.0-*` / `net9.0-*` MAUI TFMs. Catalog default is `net10.0`. Warn. | None. Print a next step. Do not edit TFMs. |
| `MD601` | `Xamarin.Forms` or `Xamarin.Essentials` PackageReference. | None. |
| `MD602` | `MainActivity` still calling `Forms.Init` / `LoadApplication` (heuristic). | None. |

The 1.1 / 1.2 plan lists “Xamarin.Forms → MAUI rewrite” as out of scope. This analysis does not reopen that decision. A later slice may add a package map and a classified report. It still does not rewrite renderers.

Related commands the report should cite, not duplicate:

- `maui-dev dependencies` for duplicate PackageReferences, Controls drift, Central Package Management clashes, and the CLI referenced as a library (`MD500`–`MD503`).
- `maui-dev doctor` for SDK, workload, and `UseMaui`.
- `maui-dev platform` for TFM versus `Platforms/` folders.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| [.NET Upgrade Assistant](https://learn.microsoft.com/dotnet/core/porting/upgrade-assistant-overview) | Target framework and a subset of API rewrites for .NET and Xamarin.Forms | Custom renderers, effects, third-party plugins, behavioral layout and lifecycle changes |
| Microsoft’s Xamarin-to-MAUI docs | The checklist teams already follow | A project-specific file list |
| `try-convert` | Project-file conversion | Behavior |
| IDE assistants | A prose explanation of a file the developer pasted | An inventory of the solution, stable across runs |

A general model can paraphrase the Microsoft docs. It cannot maintain the successor table for this catalog.

## 5. The gap worth filling

The expensive residue is a map from a PackageReference or a call pattern to a successor, with a confidence and a reason the APIs are not the same.

Candidate successors already in this catalog (the map is not written yet; these are the packages a row would point at, not a claim that the APIs match):

| Old shape the report might see | Candidate successor | Why a human still reads the row |
| --- | --- | --- |
| Location plugin or `Xamarin.Essentials` Geolocation-shaped calls | [Plugin.Maui.GeoLocator](https://www.nuget.org/packages/Plugin.Maui.GeoLocator) | On-demand fix, tracking, and reverse geocoding are a different surface from a single `GetLocationAsync` |
| Geofence plugin | [Plugin.Maui.Geofence](https://www.nuget.org/packages/Plugin.Maui.Geofence) | Android `GeofencingClient`, max 20, persists across process death |
| Hand-rolled `HttpClient` API interfaces | [Plugin.Maui.HttpForge](https://www.nuget.org/packages/Plugin.Maui.HttpForge) | The client is a source-generated interface. Resilience, cache, and pin stay separate packages |
| Biometric prompt plugin | [Plugin.Maui.BiometricPlus](https://www.nuget.org/packages/Plugin.Maui.BiometricPlus) | nuget.org reserved `Plugin.Maui.Biometric`. One-shot prompt, not an app lock |
| Crash SDK (App Center, and similar) | [Plugin.Maui.Diagnostics](https://www.nuget.org/packages/Plugin.Maui.Diagnostics) | `maui-dev telemetry` already warns on App Center (`MD702`) and points at Diagnostics |

`Xamarin.Essentials` itself maps first to the MAUI APIs in `Microsoft.Maui.Devices` and `Microsoft.Maui.ApplicationModel`. A Plugin.Maui package is the successor only when the MAUI API does not cover the call.

## 6. What a sound version does

Input: a solution directory (`--path`, same as every other `maui-dev` command).

Output: the existing `DoctorReport` (human, JSON, SARIF) plus a classification on every finding.

| Class | Meaning | Tool behavior |
| --- | --- | --- |
| `apply` | Mechanical and listed in a future `--fix` allow-list | Diff available only after that allow-list row exists. Today: print the next step |
| `review` | A successor package or API is known, and the call sites differ | Cite the package, the file, and the confidence. Do not edit |
| `rewrite` | Renderer, effect, `DependencyService`, `MessagingCenter`, custom handler | Checklist with file and line. Do not edit |

The report never says the app is migrated. Status words stay `apply`, `review`, and `rewrite`.

A model is optional and late. The first version is a table and a classifier. A later pass may explain one leftover file when a human passes a path. That explanation cites the finding id. It does not edit.

Global options stay `--path`, `--format human|json|sarif`, `--ci`, `--dry-run`, `--warn-as-error`. `--fix` stays empty until a specific edit is added to the allow-list in a plan that supersedes 1.2. Signing files, keystores, and entitlements stay untouched, matching the current MauiDev rule.

## 7. First slice

Extend `maui-dev migrate`. No new repository. No model.

1. Add a checked-in map, for example `MauiDev.Core/Migrate/PackageMap.json`, reviewed like source. Each row: match (package id or namespace), successor package id, doc URL, confidence (`high` / `medium` / `low`), and a one-line API note.
2. New findings inside the existing `MD600`–`MD629` owner range (only `MD600`–`MD602` are used today):
   - `MD610` — PackageReference matches a map row. Severity follows confidence: `high` is info with a next step, `medium` and `low` are warnings.
   - `MD611` — `net8.0` / `net9.0` non-MAUI class library in the same tree as a MAUI app. Warn. Distinct from `MD600`, which is the MAUI TFM.
3. Group the human report into Apply / Review / Rewrite. JSON gains a `class` field. SARIF `ruleId` stays the `MDxxx` id.
4. Tests use fixture projects, the same style as `AnalyzeAndResourceTests`. One fixture with `Xamarin.Forms`, one with `net8.0-android`, one with a mapped package id, one with a custom renderer filename the heuristic recognizes (`*Renderer.cs` plus a `ExportRenderer` attribute). The renderer fixture must produce `rewrite` and an empty diff.
5. `maui-dev dependencies` reads the same map file so the two commands cannot recommend different successors. See [ai-dependency-advisor.md](ai-dependency-advisor.md).

Acceptance: `maui-dev migrate --ci` on a fixture exits `1` when `MD601` or a `low` confidence map row is present, and the JSON contains `class` on every finding. No file under the fixture is modified.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | Namespace and using-directive renames that the map marks `high` and that a text diff can show under `--dry-run` | TFM edits, renderer bodies, XAML |
| 3 | Call-site samples: “this file calls `CrossGeolocator.Current`” with a line number | Applying the sample |
| 4 | Optional explanation of one `--file` the human names, after DataMask, cited to `MDxxx` | A solution-wide rewrite |

Slice 2 is the first time `--fix` could exist, and only for rows named in a new allow-list. Until that plan exists, `--fix` on `migrate` remains a no-op, as in 1.2.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Renderer rewritten badly | A custom renderer becomes a handler that compiles and lays out wrong | Class `rewrite`. No diff |
| False done | The TFM changed, so the report reads as success | Vocabulary is apply / review / rewrite. Exit code stays non-zero while any warning remains under `--ci` |
| API-incompatible map | A Xamarin plugin is pointed at a MAUI package with a different shape | Confidence, API note, and a call-site line. A human applies it |
| Signing edits | The tool touches a keystore or entitlements while retargeting | Same rule as `signing`: never write secrets |
| Map drift | `migrate` and `dependencies` name different successors | One JSON file, two commands |
| Stale map | A package id in the wild is missing | Finding `MD612` (proposed): unrecognized Xamarin.* PackageReference, class `review`, successor empty |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 5 | `maui-dev migrate` exists. The Plugin.Maui catalog is the successor list. |
| Differentiation | 25% | 5 | Upgrade Assistant does not know this catalog, custom renderers, or plugin call sites. |
| Willingness to pay | 20% | 5 | Migrations are budgeted. A plan a team can run in a sprint is the artifact. |
| Trustworthy first version | 20% | 4 | Flagging and mapping are deterministic. The trustworthy scope excludes pretending the UI was ported. |
| How often it happens | 10% | 2 | Project-scoped. The captured four stars correctly sit below the daily tools. |

`0.25×5 + 0.25×5 + 0.20×5 + 0.20×4 + 0.10×2 = 4.5`

## 11. Neighbors

- [Dependency Advisor](ai-dependency-advisor.md) consumes the same map and must not grow a second one.
- [PR Reviewer](ai-pr-reviewer.md) can comment when a diff adds `Xamarin.Forms` or drops a TFM backward. It does not run the migration.
- [API Contract Builder](ai-api-contract-builder.md) is the successor story for HTTP call sites, after the map points at HttpForge.
- [Error Resolver](ai-error-resolver.md) is what a team uses when the migrated app builds and then crashes. It is a different command.

## 12. Out of scope

- A Xamarin.Forms to MAUI source rewriter.
- Editing `TargetFramework`, `SupportedOSPlatformVersion`, or `ApplicationId`.
- Generating handlers from renderers.
- Claiming Microsoft endorsement, or presenting Upgrade Assistant output as this tool’s output.
- A new NuGet package. The command stays `maui-dev migrate`.

## 13. Open questions

1. Which historical Xamarin plugin ids are common enough to deserve a `high` row in the first map? The first slice should start from packages this catalog actually replaces, and leave unknown ids as `MD612`.
2. Should `MD600` stay a warning when the repo’s own libraries multi-target `net8.0`? The utilities plan multi-targets `net8.0`, `net9.0`, and `net10.0` on purpose. The finding should fire on MAUI app TFMs, not on every class library that still lists `net8.0`.
3. Does the human report belong in the terminal only, or also as a Markdown file under a `--report` path? Markdown is useful in a migration PR. It should be generated from the same `DoctorReport`, not hand-written.
