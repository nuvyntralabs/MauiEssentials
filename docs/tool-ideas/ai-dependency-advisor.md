# AI Dependency Advisor

**Status:** Analysis only. Recommended feature. Not scheduled.  
**Captured usefulness:** 4 / 5.  
**Strategic fit:** 3.5 / 5.  
**Call:** Feature.  
**Home:** `maui-dev dependencies`, sharing the package map defined for [migrate](ai-migration-assistant.md).  
**Index:** [README.md](README.md).

Read a project file, find outdated or conflicting packages, and suggest a migration. The graph is deterministic. A model, if it appears at all, only summarizes release notes next to a call site the graph already found.

## 1. The job

A MAUI solution has many `PackageReference` items, sometimes a `Directory.Packages.props`, and a restore graph the developer does not want to read by hand. They want:

- Two projects pinning different versions of the same package.
- `Microsoft.Maui.Controls` drifting across projects.
- A package version set both centrally and on the item.
- The MauiDev CLI referenced as a library.
- A Xamarin-era package that has a successor in this catalog.
- A major-version bump that removes an API the solution still calls.

The captured row is “`.csproj` → outdated/conflicting packages + migration suggestions.” Outdated and conflicting are different jobs. Conflicting is already partly shipped. Outdated needs a network call the current command deliberately does not make. Migration suggestions are the package map, not a second product.

## 2. Who has it, and how often

CI can run the check on every pull request. A person acts on upgrade day, or when restore fails. Four stars matches that rhythm: more than a once-a-year migration, less than a daily editor feature. Willingness to pay for a standalone advisor is low. Dependabot and Renovate already open the update pull request for free. The value is the explanation attached to a bump, especially when the package is a Xamarin plugin with a MAUI successor.

## 3. What this catalog already does

`maui-dev dependencies` (1.1) is PackageReference hygiene. It does not call nuget.org. The plan says a later “outdated” mode can be a flag if tests can fake the feed. `--fix` is none: do not rewrite versions.

| Id | Check |
| --- | --- |
| `MD500` | Duplicate PackageReference ids with different versions in one project |
| `MD501` | `Microsoft.Maui.Controls` / `Microsoft.Maui.Controls.Build.Tasks` version drift across projects |
| `MD502` | Central package management versus a project-local `Version` attribute (warn) |
| `MD503` | `Plugin.Maui.MauiDev.Cli` referenced as a library PackageReference (fail). It is a tool |

`maui-dev version` aligns or bumps the repo’s own `Version` / `PackageVersion`. It is not a dependency updater. `maui-dev migrate` flags `Xamarin.Forms` and `Xamarin.Essentials` (`MD601`) and does not edit them.

Restore already writes `project.assets.json`. That file is the conflict graph. The command does not read it today.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| Dependabot, Renovate | Update pull requests on a schedule | A MAUI-specific successor for a Xamarin plugin |
| `dotnet list package --outdated` | The built-in outdated report, online | Offline fixtures, and the `MD500`–`MD503` hygiene rules |
| NuGet and Central Package Management | Version alignment restore already enforces | A readable report in the same SARIF as the rest of MauiDev |
| `maui-dev dependencies` | Duplicates, Controls drift, CPM clashes, tool-as-library | The assets file, outdated, and the successor map |

An essay about a version number on nuget.org will not outrun Dependabot. A row that says “this PackageReference is `Plugin.Geolocator`-shaped, the candidate successor is `Plugin.Maui.GeoLocator`, confidence medium, API note attached” is the row Dependabot does not have. The actual package ids in that sentence belong in the map file, not hardcoded in this note, until someone verifies them. See the migration analysis for how a row is structured.

## 5. The gap worth filling

1. Read `project.assets.json` for a direct versus transitive label, and for a conflict NuGet already computed.
2. Print the shared migrate map beside any PackageReference the map matches.
3. For a major bump the user asks about (`--from` / `--to`, or a diff of a csproj), list call sites only when both contracts are known locally. Otherwise print the version change and stop.

Do not auto-apply a major bump. The 1.1 rule stands: `--fix` does not rewrite `PackageReference` versions.

## 6. What a sound version does

Same `DoctorReport` as the other commands. New findings stay inside `MD500`–`MD529`.

| Proposed id | Meaning | Network |
| --- | --- | --- |
| `MD510` | `project.assets.json` missing. Next step: `dotnet restore`. Warn | No |
| `MD511` | Package is transitive and also has a direct PackageReference at a different version. Warn | No |
| `MD512` | Package id matches the migrate map. Same payload as migrate `MD610`, so the two commands share wording | No |
| `MD513` | `--outdated` found a higher version on the configured feed. Info unless `--warn-as-error` | Yes, and only when the flag is set |

`--outdated` is off by default, matching the current “do not call nuget.org” rule. Tests fake the feed by pointing `--source` at a local folder, which the plan already requires before this mode exists.

Direct versus transitive comes from the assets file’s `project` versus `dependencies` targets. The report labels each. A transitive pin described as a direct choice is the bug this finding exists to prevent.

The migrate map file is the one introduced in [ai-migration-assistant.md](ai-migration-assistant.md). `dependencies` does not ship a private copy. If the map file is absent, `MD512` is skipped and the command behaves as it does today.

A model summary of release notes is a later flag, `--explain <package>`, and it runs only after `MD512` or a user-supplied version pair exists. The prompt contains the package id, the two versions, and the call-site file list. It does not contain the assets file (that file can contain package hashes and source URLs, and sometimes private feed URLs). DataMask still runs on the call-site snippets.

## 7. First slice

Assets file plus the shared map. No `--outdated`. No model.

1. When `project.assets.json` exists under `obj/`, parse it. When it does not, emit `MD510` and continue with the csproj checks that already exist.
2. Emit `MD511` for a direct/transitive version split.
3. If the map file is present, emit `MD512` for each match. The map loader is the migrate loader.
4. Tests: a fixture assets file with Newtonsoft.Json direct `13.0.1` and transitive `12.0.3` (any package id is fine; use a public id in the fixture). A fixture PackageReference listed in a temp map file. Assert `MD511` and `MD512`. Assert no `HttpClient` is constructed when `--outdated` is absent.
5. `--fix` remains unsupported.

Acceptance: existing `MD500`–`MD503` tests still pass. The new fixtures pass offline.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | `--outdated` against a source the test can fake | A default network call |
| 3 | On a csproj diff, name the version change (`13.0.1` → `14.0.0`) without fetching release notes | Applying the bump |
| 4 | Call-site list for an API removed between two package versions the user extracted locally | Guessing removed APIs from a model |
| 5 | `--explain` release-note summary beside that call-site list | Sending `project.assets.json` to a model |

Slice 4 needs a real source for “API removed.” Acceptable sources: a public API diff the user passes in, or an assembly diff of two restored packages already on disk. A model’s memory of a changelog is not an acceptable source.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Major bump that does not compile | The suggestion jumps a major and leaves broken call sites | Show the version pair and the call sites. Leave the bump unapplied |
| Transitive confusion | A pinned transitive package is described as a direct choice | Label both from the assets file (`MD511`) |
| Map drift | `dependencies` and `migrate` recommend different successors | One map file |
| Auto-edit of versions | A quiet rewrite of `Directory.Packages.props` | No `--fix` for versions |
| Private feed leak | The assets file’s source URL is sent to a model | `--explain` receives package id, versions, and call sites only |
| Online by default | CI starts failing when nuget.org is unreachable | `--outdated` is opt-in |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 5 | `dependencies` exists. The gap is the assets graph and the shared map. |
| Differentiation | 25% | 3 | Outdated is owned by Dependabot and `dotnet list package`. The open slice is the successor map and the direct/transitive label. |
| Willingness to pay | 20% | 2 | The update bot is already free. |
| Trustworthy first version | 20% | 4 | The assets file and the map are deterministic. |
| How often it happens | 10% | 3 | CI can run daily. Humans act on upgrade day. The captured four stars are fair. |

`0.25×5 + 0.25×3 + 0.20×2 + 0.20×4 + 0.10×3 = 3.5`

## 11. Neighbors

- [Migration Assistant](ai-migration-assistant.md) owns the map’s schema and the Xamarin rewrite boundary. This command only prints the map.
- [PR Reviewer](ai-pr-reviewer.md) posts `MD500`–`MD503` and `MD512` when the csproj is in the diff.
- [API Contract Builder](ai-api-contract-builder.md) is the follow-up when a map row’s successor is HttpForge. This command does not emit interfaces.

## 12. Out of scope

- Replacing Dependabot, Renovate, or `dotnet list package --outdated`.
- Rewriting `PackageReference` versions or `Directory.Packages.props`.
- Calling nuget.org unless `--outdated` is set.
- A vulnerability database. Snyk and `dotnet list package --vulnerable` own that. A later flag can shell the dotnet command. It should not reimplement the CVE feed.
- Bumping the repo’s own package version. That remains `maui-dev version`.

## 13. Open questions

1. Is `project.assets.json` stable enough to parse, or should the command run `dotnet restore --verbosity quiet` and then use the NuGet API? Parsing the file avoids a second restore and works offline. The schema moves. Pin the parser to the fields `libraries`, `projectFileDependencyGroups`, and `targets`, and emit `MD510` with a “schema unrecognized” detail when they are absent.
2. Should `MD512` and migrate’s `MD610` be the same id? Two ids that share a message are easier to silence separately. One id is easier to document. Prefer two ids with one shared formatter, so `.maui-dev.json` can ignore `dependencies` without ignoring `migrate`.
3. Multi-targeting: an assets file exists per TFM under `obj`. The command should pass if any TFM’s file parses, and warn per TFM that has a split, so a `net10.0-android` conflict is not hidden by a clean `net10.0-ios` graph.
