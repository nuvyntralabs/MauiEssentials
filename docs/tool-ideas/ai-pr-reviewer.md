# AI PR Reviewer

**Status:** Analysis only. Recommended feature. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 4.1 / 5.  
**Call:** Feature.  
**Home:** The existing `maui-dev` rules, run against a git diff, with comments posted only when a rule matches.  
**Index:** [README.md](README.md).

Read a pull request diff and comment on bugs, architecture, and security — limited to the findings MauiDev can already justify.

## 1. The job

A reviewer opens a MAUI pull request and wants a first pass on the mistakes this catalog already knows how to see:

- An event subscribed with `+=` and never unsubscribed in the file (`MD100`).
- `new HttpClient(` (`MD101`).
- A discarded `Task.Run` or `_ = SomeCall()` (`MD102`).
- `MainThread.BeginInvokeOnMainThread` three or more times in one file (`MD103`).
- `Android.` / `UIKit.` / `Java.Lang.` in shared code without `#if` (`MD105`).
- An Android `[Service]` without a foreground-service declaration (`MD106`).
- Permission and usage-string gaps (`permissions`).
- PackageReference duplicates, Controls drift, Central Package Management clashes, and the CLI referenced as a library (`MD500`–`MD503`).
- A diff that adds `Xamarin.Forms` or a `net8.0` MAUI TFM (`MD600`–`MD602`).

Architecture comments and security comments are in the captured row. They are in scope only when one of these rules produced the comment. A paragraph about “the architecture” with no rule id is out of scope.

## 2. Who has it, and how often

Every pull request. Five stars matches a team that reviews code daily. The market for a general reviewer is crowded, which is why this is a feature of `maui-dev` and not a new product. Teams already pay for a general bot. They mute it when it comments on every diff. A quieter bot that speaks only for `MDxxx` can sit next to that budget.

## 3. What this catalog already does

`AnalyzeEngine` is a regex heuristic over `.cs` files. The 1.1 / 1.2 plan keeps it that way: “Stays heuristic. Not a Roslyn analyzer.” `MauiDev.Analyzers` is explicitly out of scope. This analysis does not propose that package.

The engine already returns `DiagnosticFinding` with id, message, file, line, severity, why, and next step. That is a review comment without a model:

| Id | Message shape | Next step already in the engine |
| --- | --- | --- |
| `MD100` | Event handler may cause object retention | Unsubscribe in `OnDisappearing` / `Dispose`, or use LeakAnalyser |
| `MD101` | HttpClient created in source | Reuse a typed client via `IHttpClientFactory` or HttpForge |
| `MD102` | Fire-and-forget Task | Await, or pass a `CancellationToken` |
| `MD103` | `BeginInvokeOnMainThread` used N times (threshold 3) | Collapse hops, or `IMainThread` from MVVMExpress |
| `MD105` | Platform API without a platform guard | `#if ANDROID` / `#if IOS` or `OperatingSystem.IsAndroid()` |
| `MD106` | `[Service]` without foreground-service declaration | `foregroundServiceType` in the manifest |

`analyze` tells the reader that heuristics false-positive, and points visual-tree leaks at `Plugin.Maui.LeakAnalyser`. A review bot must keep that sentence. LeakAnalyser remains the runtime tool. The bot does not reimplement it.

The VS Code extension already maps `maui-dev` JSON into the Problems panel. A pull-request bot is the same JSON, filtered to files the diff touches, posted to the review.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| Cursor Bugbot, GitHub Copilot code review, CodeRabbit, Greptile, Qodo | General diff review, often with repo memory | MAUI threading, permission manifests, and this catalog’s rule ids |
| SonarQube | A large quality and security catalog | These `MDxxx` heuristics |
| Semgrep, Snyk | Deterministic security and dependency rules | MAUI-specific footguns |
| `maui-dev` locally | The findings, on a developer machine | A comment on the pull request |

Competing with Bugbot on generic nullability is a lost race. Commenting `MD101` on a MAUI diff is a race nobody else is running with this catalog’s wording.

## 5. The gap worth filling

The findings exist in the terminal and in the Problems panel. They do not exist on the pull request, and they are computed for the whole tree. A review wants the subset whose file is in the diff. A finding in an untouched file is a pre-existing issue, and posting it on an unrelated PR is how bots get muted.

Security in the captured row splits in two:

- Secrets in the diff, and dependency advisories: Semgrep or a secret scanner. This catalog does not have one. Do not imitate one with a model.
- MAUI security-adjacent rules this catalog does have: unused or missing permissions, a service without a foreground type, signing checks that never write secrets. Those can be comments.

## 6. What a sound version does

1. On a pull request, check out the merge ref (or diff the two SHAs).
2. Run `maui-dev analyze`, `permissions`, and `dependencies` with `--format sarif` or JSON. Add `migrate` when the diff touches a csproj.
3. Drop findings whose file is not in the diff. For a csproj finding, keep it when that csproj is in the diff.
4. Post one review comment per finding: rule id, message, why, next step. The next step is the string the engine already stores.
5. If a model is added later, it may rewrite the prose under the rule id. It may not add a comment the JSON did not contain.
6. If the filtered set is empty, the bot posts nothing. Silence is the success path.

The bot uses the same exit codes as the CLI when it is a CI check (`0` clean, `1` findings under `--ci` / `--warn-as-error`, `2` usage). Posting comments can be a separate mode so a warning does not fail the build until the team opts in.

`.maui-dev.json` `ignore` continues to suppress check ids and diagnostic ids. The bot honors it. A suppressed `MD101` does not reappear as a model comment.

## 7. First slice

No GitHub App and no model. A documented CI snippet is enough to prove the filter.

1. Add `maui-dev review` (name provisional) or a `--changed-since <git-ref>` flag on the existing commands. Prefer one flag shared by `analyze`, `permissions`, and `dependencies`, so each command stays the owner of its rules. A single `review` verb that shells the three is acceptable if it only concatenates their reports.
2. Implementation of the filter: `git diff --name-only <ref>` against the report’s `File` field. Paths are relative to `--path`, which they already are.
3. Tests: a fixture report with two findings, a fake changed-file list with one of them, output containing only that finding.
4. Document a GitHub Actions step that uploads the SARIF. GitHub’s code-scanning UI then shows the comments without a custom app. That is the first public surface.

Proposed ids, only if the flag needs its own diagnostics: none. Absence of findings is success. A missing `git` binary is a usage error (exit `2`), not a new `MDxxx`.

Acceptance: on a fixture diff that adds `new HttpClient(`, the SARIF contains `MD101` for that file and does not contain an `MD100` planted in an untouched file.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | A GitHub Action in the MauiDev repo that checks out, runs the flag, and uploads SARIF | Inline comments that do not come from SARIF |
| 3 | One optional sentence under the rule id, template-filled from `Why` and `NextStep` | Free-form architecture review |
| 4 | `migrate` findings when a csproj is in the diff | Rewriting the csproj |
| 5 | A note when the diff deletes an unsubscribe and `MD100` appears | Fixing the code |

Slice 3 is the first model-shaped text, and it is a template. A model is justified only if the template reads badly in practice. Default to the template.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Comment noise | “Possible null” on every diff | Comment only when an `MDxxx` matches a changed file |
| False security confidence | The summary says the change looks safe | Security notes require a permission rule, `MD106`, or an external scanner the workflow already runs. The bot does not summarize safety |
| Style fights | The review argues with the repo’s shape | Style stays with the analyzers the repo already enabled. `analyze` is heuristic and says so |
| Whole-repo lecture | A ten-line fix draws findings from old files | Filter to the diff |
| Heuristic false positive posted as fact | `MD102` fires on a `Task.Run` that is stored | Keep the engine’s “heuristics can false-positive” line in the comment footer |
| Secret in the comment body | The diff hunk quoted in the comment contains a key | Quote the finding, not the hunk. Run DataMask if a hunk is ever included |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 4 | `analyze`, `permissions`, and `dependencies` are the rule source. The missing piece is the diff filter and the CI posting. |
| Differentiation | 25% | 4 | General review is crowded. These rule ids are not. |
| Willingness to pay | 20% | 4 | Teams already pay for a review bot. A quieter, specific check can ride the same pull-request budget. |
| Trustworthy first version | 20% | 4 | Rules first. Any later sentence sits under a finding that already exists. |
| How often it happens | 10% | 5 | Every pull request. The captured five stars hold. |

`0.25×4 + 0.25×4 + 0.20×4 + 0.20×4 + 0.10×5 = 4.1`

## 11. Neighbors

- [Code Refactorer](ai-code-refactorer.md) wants to edit what this bot only comments on. The bot ships first. Edits wait for an allow-list.
- [Dependency Advisor](ai-dependency-advisor.md) and [Migration Assistant](ai-migration-assistant.md) own the csproj findings the bot repeats. The bot does not re-diagnose them.
- [Error Resolver](ai-error-resolver.md) explains a stack after the code has shipped. Review is before merge.
- [Documentation Generator](ai-documentation-generator.md) could add a doc-gap finding to the same SARIF later. It is not part of slice 1.

## 12. Out of scope

- A general code-review product.
- `MauiDev.Analyzers` (Roslyn). The existing plan leaves that package unbuilt.
- Secret scanning, CVE databases, or a claim that the pull request is secure.
- Auto-committing fixes from the review.
- Comments on files outside the diff, except a csproj-level finding for a csproj that changed.

## 13. Open questions

1. Is the surface a new verb `review`, or `--changed-since` on three commands? One flag is less to document. One verb is easier to put in a workflow. Decide when the SARIF concatenation is designed. The report schema should stay `DoctorReport`.
2. Should `MD103`’s threshold of three hops apply to the diff or to the whole file? The engine counts the file. Slice 1 keeps that behavior and says so in the comment, because a diff that adds the third call is a fair warning.
3. Does the Action live in `MauiDev` or as a reusable workflow in the MauiEssentials hub? The hub CI is manual dispatch only. The Action belongs in the MauiDev repo.
