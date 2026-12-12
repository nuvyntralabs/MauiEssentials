# AI Documentation Generator

**Status:** Analysis only. Recommended small feature. Not scheduled.  
**Captured usefulness:** 4 / 5.  
**Strategic fit:** 2.9 / 5.  
**Call:** Feature. The architecture-doc half of the captured row is out of scope. The XML-doc gap list is the feature.  
**Home:** `maui-dev package --validate`, which already checks pack metadata.  
**Index:** [README.md](README.md).

Turn code into a README, API docs, XML comments, and architecture docs. The part worth shipping is a list of public members that have no XML summary. The rest of the row fights tools that already generate a reference from real metadata, or it produces prose that goes stale.

## 1. The job

The captured row names four outputs:

| Output | Worth generating? | Why |
| --- | --- | --- |
| XML summaries on public APIs | Check first. Draft only when a human asks for one member | Missing docs are a fact. Invented docs look finished |
| API reference site | No. DocFX and Swashbuckle already do this from metadata | A second generator drifts from the compiler |
| README | No, as a generated file. Samples that already compile are the README’s code | A generated README repeats the last person who prompted it |
| Architecture docs | No | They describe intent. The model describes a structure it inferred, and the inference is wrong within a week |

This catalog has many packages, each with a README, a sample, and often an `AGENTS.md`. The pain is drift: a public method ships with an empty `<summary>`, or a README sample no longer matches the interface. Filling the summary with a sentence nobody reviews makes the drift look resolved.

## 2. Who has it, and how often

Someone wants a README when a package is first published, and again when the public surface changes. That is not a daily job. Four stars overstates the writing and matches the feeling of guilt about docs. The durable usefulness is a check that runs when the public API changes. That is a linter. Willingness to pay for a README writer is low. Willingness to fail CI on a missing summary is a policy the repo can adopt without a new product.

## 3. What this catalog already does

`maui-dev package --validate` checks pack metadata (and `--pack` runs `dotnet pack` locally and never pushes). The diagnostic range is `MD400`–`MD409`. Version alignment is `MD401` in the 1.0 surface, with `version` using `MD410`–`MD429`.

`maui-dev publish --validate` reuses package validation when the tree looks packable (`MD803`). A doc-gap rule that runs inside `package --validate` shows up there for free.

DocFX is the usual API site for this kind of library. The docs site at `nuvyntralabs.github.io` is hand-authored content plus package pages. This note does not propose replacing that site.

Samples exist per plugin so the README’s code has a project that must build. That is the right guard for sample drift. A documentation generator that emits a new sample next to a sample that already builds creates a second source of truth.

XML doc files (`GenerateDocumentationFile`) are a compiler feature. The gap check should read the compiled XML when it exists, and the source comments when it does not, so a summary that does not make it into the XML still counts.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| DocFX, Sandcastle | A reference site from metadata and XML comments | The discipline of writing the comments |
| Swashbuckle | OpenAPI and a UI from ASP.NET Core endpoints | MAUI library surfaces |
| Visual Studio XML stubs | An empty summary inserted in the editor | A CI failure when the summary stays empty |
| IDE assistants | A drafted paragraph for the member under the cursor | A repo-wide gap list with stable ids |

The stub and the assistant are enough for writing. The missing piece is the list.

## 5. The gap worth filling

Every public API of a packable project has a non-empty `<summary>`, or CI fails.

Public means: `public` or `protected` type, and `public` or `protected` member, excluding property and event accessors, compiler-generated members, and types marked `[Obsolete]` only if the repo’s policy says so. Default: obsolete members still need a summary, because they are still public. A member with `<inheritdoc />` counts as documented.

The summary must mention parameter names that exist. A later, stricter check can fail when `<param name="id">` is missing for a public parameter. Slice 1 is the empty-summary check only. Slice 1 does not parse whether the prose is good.

## 6. What a sound version does

`maui-dev package --validate` gains a doc pass over projects that look packable (the same set `MD803` already cares about).

| Proposed id | Meaning |
| --- | --- |
| `MD404` | Packable project does not set `GenerateDocumentationFile` (warn). Next step: turn it on so the XML ships in the nupkg |
| `MD405` | Public member has no summary and no inheritdoc (warn). File and line of the member. One finding per member, capped in the human report at 50 with a count of the rest in JSON |

`MD404` and `MD405` sit in the package range `MD400`–`MD409`. Confirm they are unused before implementing. If they are taken, use the next free ids in that block and record them in [maudev-next.md](../plans/maudev-next.md)’s map when the work is actually scheduled. This note only proposes them.

`--fix` does not write summaries. An empty summary is worse than a missing one, because the gap check would then pass. There is no allow-list row for “insert a sentence.”

A human who wants a draft asks an editor for one member. That draft is a source diff they review. It is not a mode of this command.

Architecture pages stay hand-written. The plans in `docs/plans/` are the architecture record for this catalog. Generating a parallel `ARCHITECTURE.md` from the csproj graph would describe projects, not decisions.

## 7. First slice

1. Load packable projects the way `package --validate` already does.
2. For each, read public members. Prefer the compiler’s XML documentation file if `dotnet build` has produced it. If the implementation cost of invoking the compiler is too high for slice 1, a syntax walk that finds `public` / `protected` declarations and the doc comment immediately above them is acceptable, with a known hole: comments inherited from an interface are invisible to a syntax walk. Document that hole, and prefer the XML file when `GenerateDocumentationFile` is on.
3. Emit `MD405` for each gap. Emit `MD404` when the property is missing.
4. Tests: a fixture class with one documented method and one undocumented method. The report contains `MD405` for the second only. A method with `<inheritdoc />` produces nothing.
5. Default severity is warn, so existing trees do not go red on the day this ships. `--warn-as-error` and `--ci` already promote warnings. Repos opt in by adding the command to CI with `--ci`.

Acceptance: the fixture test, plus a run on `MauiDev.Core` itself that prints a count. Fixing MauiDev’s own gaps is a separate change, not part of this analysis.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | `<param>` name must match a real parameter (`MD406`) | Generating the param text |
| 3 | README samples: if `docs/` or the README contains a fenced `csharp` block, the sample project must contain the same API names | Rewriting the README |
| 4 | A single-member draft written to stdout, never to the file, when `--member Namespace.Type.Method` is passed | Writing the file |
| 5 | Fail the build for the catalog’s own libraries once their gap count is zero | Failing third-party apps that merely ran `maui-dev` |

Slice 3 is a consistency check, not a generator. Slice 5 is a policy for this hub after the docs exist. It is not the default for every user of the CLI.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Filler summaries | “Gets the user by id.” on every method, and the check goes green | `--fix` does not insert text. A draft is stdout only |
| Invented parameters | The comment documents a parameter the signature dropped | Slice 2 compares names to the signature. Slice 1 does not write comments |
| Architecture fiction | A page describes layers the code does not have | No architecture output |
| Sample drift | The README shows an API the sample no longer builds | Keep samples as projects that compile. Slice 3 only compares names |
| Noise on first run | Thousands of `MD405` on a large app | Cap the human list, put the full set in JSON, severity warn |
| Documenting private helpers | The check nags on internal implementation | Public and protected only |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 4 | Pack validation and the docs site are the right home. A new docs product is unnecessary. |
| Differentiation | 25% | 2 | API reference generation belongs to DocFX and Swashbuckle. |
| Willingness to pay | 20% | 2 | Teams tolerate missing XML docs. They rarely buy a README writer. |
| Trustworthy first version | 20% | 4 | A gap list is a compiler or syntax fact. Writing the sentence stays a review. |
| How often it happens | 10% | 2 | The check is continuous. The writing is rare. Below the captured four stars. |

`0.25×4 + 0.25×2 + 0.20×2 + 0.20×4 + 0.10×2 = 2.9`

Tests tie this score. Docs stays on the sequence because slice 1 is a gap list with no behavior to prove. Tests stay off the sequence because their output can be wrong while still passing.

## 11. Neighbors

- [API Contract Builder](ai-api-contract-builder.md) emits records. Those records start undocumented on purpose, so `MD405` will fire until a human writes the summaries. That is the correct interaction.
- [PR Reviewer](ai-pr-reviewer.md) can post `MD405` for members added in the diff, in a later slice of that note. New public API without a summary is the review that matters. A repo-wide backlog posted on every PR is the noise case.
- [Code Refactorer](ai-code-refactorer.md) and this check interact badly if a rewrite moves members and drops comments. Another reason the refactorer stays deferred.

## 12. Out of scope

- Generating README.md, ARCHITECTURE.md, or the docs site.
- Replacing DocFX or Swashbuckle.
- Inserting XML comments with `--fix`.
- Prose quality scoring (“this summary is too short”) in slice 1.
- Documenting non-public members.

## 13. Open questions

1. Are `MD404` and `MD405` free? The published plan lists the `MD400`–`MD409` block as `package` and names `MD401`. Read `PackageValidator` before adding ids.
2. Should the check skip `GeneratedRegex` and source-generator output under `obj/`? Yes. Limit the walk to files the project compiles from the repo, not generated files.
3. Do interface members and their explicit implementations both need summaries? Yes for the interface. The implementation may `<inheritdoc />`. Slice 1 should treat inheritdoc as documented so teams are not forced to duplicate the interface text.
