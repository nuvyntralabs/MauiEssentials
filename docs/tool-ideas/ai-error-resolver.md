# AI Error Resolver

**Status:** Analysis only. Recommended feature. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 3.7 / 5.  
**Call:** Feature.  
**Home:** A future `maui-dev explain` that maps a stack trace onto the project, with `Plugin.Maui.Diagnostics` as the source of device crashes.  
**Index:** [README.md](README.md).

Paste an exception or a log excerpt. Return the cause, the fix, and a code change — after the frames that exist in this repo have been found, and after text that looks like a secret has been removed.

## 1. The job

A developer has a stack trace and an open solution. They want:

1. The exception type, the message, and the inner exceptions, separated.
2. Each frame resolved to a file and a line in this solution, or marked as a package frame.
3. The method text around a resolved frame.
4. One hypothesis that cites those frames.
5. At most one suggested edit, which is not applied unless they ask.

The captured row bundles “root cause + fix + code changes” into one gesture. The trustworthy order is the list above. The edit is last, and it is optional.

## 2. Who has it, and how often

This is the most frequent job in the set. A debugging session produces several traces. Five stars is the right frequency rating. It is a weak product rating. Cursor, Copilot, Claude, Visual Studio’s exception helper, and JetBrains AI already sit in the paste box inside the editor the developer has open. A second chat window does not become a habit.

Willingness to pay for a standalone resolver is low because the IDE subscription covers the generic managed exception. The residue worth building is the trace those tools still mishandle in this catalog’s world:

- `Android.Runtime.JavaProxyThrowable` and other Java/Kotlin exceptions bridged into C#.
- `Foundation.NSException` and Objective-C selectors.
- Handler and mapper failures.
- XAML binding failures, which often log and do not throw.
- `MainThread` violations.
- A single `HttpRequestException` versus socket exhaustion from `new HttpClient(` (`MD101` already flags the second pattern in source).

## 3. What this catalog already does

| Piece | Role in this job |
| --- | --- |
| `Plugin.Maui.Diagnostics` | Crash, ANR, unhandled exception, and pre-crash breadcrumbs on device. This is the capture side. `explain` does not replace it |
| `maui-dev analyze` | Heuristics for the bug classes above when they are visible in source (`MD100`–`MD103`, `MD105`, `MD106`). It does not read a stack trace |
| `maui-dev telemetry` | Tells you whether a crash SDK is referenced (`MD700`–`MD702`). It does not explain a crash |
| `Plugin.Maui.LeakAnalyser` | Visual-tree leaks and handler teardown. The next step on `MD100` already points here |
| DataMask | Masks phone, email, card, Aadhaar, PAN, GSTIN, JWT, API key, and connection string before text leaves the machine |

`AnalyzeEngine` finds a line by string search. An explain command can reuse “file + line + why + next step” as the `DiagnosticFinding` shape so the report contract stays `DoctorReport`. The engine itself stays a heuristic. Reading a stack is a new code path, not a change to `MD100`–`MD106`.

The 1.1 / 1.2 plan leaves `MauiDev.Analyzers` (Roslyn) out of scope. Slice 1 of explain does not need Roslyn. It needs PDB-free text matching: a frame’s type and method name searched in the solution’s `.cs` files. Roslyn would make “go to definition” accurate later. It is not the first slice.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| Cursor, Copilot, Claude, JetBrains AI | Paste-and-explain inside the editor | A stable, cited map of frames onto this solution, repeatable in CI |
| Visual Studio exception helper | Local break-state explanation for managed exceptions | A trace pasted from a device log, with Java frames |
| Sentry Autofix, Raygun, Azure Monitor | Hosted grouping and a suggested patch | Teams that will not upload the crash |
| Ben.Demystifier | Cleaner .NET stack traces | A suggested fix |

The IDE tools win the interactive case. `maui-dev explain` wins when the input is a file checked into a bug report, the output must be JSON, and package frames must be labeled unknown instead of rewritten.

## 5. The gap worth filling

Resolve frames locally. Stop when the frame is not in this repo. Suggest an edit only for a resolved frame, and only as a diff the human applies.

Binding failures are the MAUI-specific extension: log lines that contain `Binding:` or `Java.Lang.RuntimeException` plus a XAML path. Those lines have no managed frame. The command should still extract the binding path and search `*.xaml` for it. That search is a string match, which is enough to cite a file.

## 6. What a sound version does

Input: `--path` to the project, and `--trace file.txt`. Optional `--diagnostics breadcrumbs.json` if Diagnostics later exports one. No clipboard watcher. The user passes a file.

Steps:

1. Mask the file with DataMask. Until DataMask is published, store only frame tokens (type, method, file, line) and drop message strings that fail a denylist (see open questions). The report uses the masked text.
2. Parse the managed stack (`at Namespace.Type.Method(`) and a Java stack (`at com.` / `at android.`) into frames. Keep inner exceptions as a chain.
3. For each managed frame, search the solution for the method. Outcomes:
   - **resolved** — one `.cs` file, one line. Cite it.
   - **ambiguous** — several files. List them. Do not pick.
   - **package** — no file. Say the source is not in the repo. Do not invent a fix inside `Microsoft.Maui.*` or a NuGet package.
4. If a Diagnostics breadcrumb export was passed, attach the last N breadcrumbs before the crash timestamp. N starts at 10.
5. Hypothesis: a short text that may only name frames that are resolved or package. Ambiguous frames are listed, not explained away.
6. Suggested edit: zero or one unified diff, touching only a resolved file, not written to disk unless `--fix` is passed. `--fix` for this command is not on the 1.2 allow-list. Until a later plan adds it, the diff is printed and nothing is written. `--dry-run` is the default.

The command does not run the app and does not run tests in slice 1. A later slice may run `dotnet test` when the user passes `--test`. A green test is not proof the crash is gone. The output says that.

XAML binding search is step 3b, only when the trace or log contains a binding failure line.

## 7. First slice

Parser plus file search. No model. No `--fix`.

1. `maui-dev explain --trace <file>`.
2. Proposed ids in a new range, `MD920`–`MD939`, past the benchmark block `MD900`–`MD919`:
   - `MD920` — trace parsed, at least one frame resolved (info).
   - `MD921` — no frame resolved (warn). Next step: the trace may be stripped, or `--path` may be the wrong project.
   - `MD922` — frame is ambiguous (warn). The message lists the files.
3. Tests: a fixture `.cs` with a method `OnLoginClicked`, and a trace file whose top frame is `MyApp.Pages.LoginPage.OnLoginClicked`. The report’s file field is the fixture, and the line is the method. A second fixture frame `Android.Runtime.JNIEnv.CallVoidMethod` produces a package outcome and no diff.
4. A third fixture: the message contains `Password=secret`. The JSON report does not contain `secret`.

Acceptance: those three fixtures. The command makes no network call. `--fix` is rejected with a usage error until an allow-list row exists (exit `2`), so a script cannot apply a patch by accident.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | XAML binding-path search | Editing XAML |
| 3 | A hypothesis sentence that is a template over the resolved frames (“top resolved frame is `LoginPage.OnLoginClicked`”) | A sentence that names a frame the parser did not emit |
| 4 | Optional model sentence, after DataMask, still required to quote a resolved file and line | Package-frame edits |
| 5 | `--test` to run a user-supplied `dotnet test` filter after they apply a diff themselves | The tool applying the diff |
| 6 | `--fix` for one allow-listed edit shape, if one ever proves safe | Multi-file rewrites |

Slice 4 is the first time this matches the captured phrase “root cause.” Slices 1–3 are the part that makes the phrase safe.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Wrong patch that compiles | The edit builds and the bug remains | Slice 1 prints no patch. Later slices print a diff and do not apply it |
| Symptom patch | A new `catch` swallows the exception | The cited frame is the throw site or the top resolved user frame, and the comment says which |
| Package frame | The model invents a fix inside code the repo does not own | Outcome `package` ends the suggestion |
| Ambiguous method | The wrong `OnAppearing` is cited | Outcome `ambiguous` lists files and skips the hypothesis |
| Customer data in the prompt | The pasted log includes a token or an email | DataMask, or drop the message text |
| Stripped release stack | Every frame is `0x00` with no method | `MD921`. Do not guess |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 4 | Diagnostics holds the crash. `analyze` knows the footguns. There is no explain command. |
| Differentiation | 25% | 4 | Generic paste-and-chat is crowded. Interop stacks, package-frame refusal, and XAML binding search are still weak in general tools. |
| Willingness to pay | 20% | 3 | Teams pay for the IDE assistant. A separate resolver is adopted when it closes device traces the IDE mangles. |
| Trustworthy first version | 20% | 3 | Frame mapping is deterministic. The suggested edit stays untrusted and unapplied. |
| How often it happens | 10% | 5 | Several traces in a working day. The star rating matches cadence. |

`0.25×4 + 0.25×4 + 0.20×3 + 0.20×3 + 0.10×5 = 3.7`

## 11. Neighbors

- [Log Analyzer](ai-log-analyzer.md) groups many exceptions in a file. Explain takes one trace. A log cluster’s exemplar can be handed to explain later. Do not merge the commands.
- [PR Reviewer](ai-pr-reviewer.md) comments on source patterns before merge. Explain runs after a crash.
- [Code Refactorer](ai-code-refactorer.md) wants broad edits. Explain, if it ever edits, is one frame and one diff.
- [Test Generator](ai-test-generator.md) might someday turn a resolved frame into a regression test. That waits on the mutation gate in that note.

## 12. Out of scope

- A chat UI, a tray app, or a clipboard monitor.
- Replacing Diagnostics, LeakAnalyser, AppHealth, or Sentry.
- Decompiling NuGet packages to invent a fix.
- Applying patches in slice 1.
- Running on a device or launching an emulator.
- Wiring into `nuvyn init` or `nuvyn adopt`.

## 13. Open questions

1. How are release builds symbolicated when the frame has no file name? Slice 1 requires a method name. A trace with only offsets is `MD921`. A later slice could read a symbol package the user passes with `--symbols`. Do not download one.
2. Should Java frames be matched to `Platforms/Android/**/*.cs` by class name when the C# type is a binding? Only when the binding source is in the repo. Generated binding code in `obj/` is ignored.
3. Is `MD92x` the right range? Benchmark owns `MD900`–`MD919`. `MD920`+ is free in the current plan. Confirm nothing else has claimed it before implementing.
