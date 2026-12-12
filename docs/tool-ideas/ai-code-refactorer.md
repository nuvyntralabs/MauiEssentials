# AI Code Refactorer

**Status:** Analysis only. Deferred. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 2.3 / 5. The lowest of the nine.  
**Call:** Defer. The daily habit worth having is the allow-listed fix on an existing heuristic, not a SOLID rewrite.  
**Home:** Unscheduled as a product. The only related work that is in scope for a future MauiDev change is `--fix` on a specific `analyze` id, and only after that edit is named in an allow-list the way `doctor` and `permissions` already are.  
**Index:** [README.md](README.md).

Detect SOLID violations and code smells, then propose a refactor. The smell list is largely owned by Roslyn analyzers and ReSharper. The model’s addition is a rewrite the compiler cannot prove. That rewrite is the part this catalog should not ship until something can show the behavior survived.

## 1. The job

The captured row is “Detects SOLID/code smells and proposes refactoring.” In practice that request arrives as one of these:

- “This file is too long. Split it.”
- “This type knows too much. Extract an interface.”
- “Make this SOLID.”
- “Clean up the page so it is testable.”

The first can be a mechanical move of a type to a new file, which an IDE already does. The second is harmful when the interface has one implementation and no test double. The third has no acceptance test. The fourth is a redesign of a `Page`, which is the same class of risk as rewriting a custom renderer: it compiles, and the bindings or the handler registrations are wrong.

A sound tool picks one named refactor, on one type, and stops when the repo has no tests that cover that type. This note’s verdict is that even that tool waits. The [test generator](ai-test-generator.md) gate does not exist, and the existing plan forbids a Roslyn analyzer package.

## 2. Who has it, and how often

Refactors happen in bursts: before a feature, or after a review that rejected a file. They are not a daily pass. Five stars describes a wish. A tool that proposes rewrites every day trains the team to ignore it, which is the same failure mode as a noisy pull-request bot.

The useful daily habit is already shaped in `maui-dev analyze`: a small set of findings with a next step. Turning one of those findings into a diff is a fix allow-list. It is not an AI refactorer. This note keeps that distinction so a later `--fix` for `MD101` is not justified by the SOLID pitch.

Willingness to pay is low. Teams that want structural edits already pay for Rider or ReSharper, or they use the IDE’s built-in refactorings. A smell bot is hard to price, and a wrong rewrite is expensive to review.

## 3. What this catalog already does

`AnalyzeEngine` is regex, not a compiler. The plan says it stays heuristic. `MauiDev.Analyzers` is out of scope for 1.1 / 1.2. Findings today:

| Id | Smell | Why a `--fix` is not obviously safe |
| --- | --- | --- |
| `MD100` | `+=` without `-=` in the same file | The unsubscribe may live in another file, or the event may be a static that outlives the page on purpose. A fix that inserts `-=` in `OnDisappearing` can remove a handler the page still needs |
| `MD101` | `new HttpClient(` | Replacing it with `IHttpClientFactory` changes ownership and disposal. HttpForge is the right suggestion when the call is an API client, and it is a redesign, not a substitution |
| `MD102` | Discarded `Task.Run` or `_ =` | Awaiting changes timing and exception flow. That is a behavior change |
| `MD103` | Three or more `BeginInvokeOnMainThread` | Collapsing hops can move work off the UI thread or onto it. Layout bugs follow |
| `MD105` | `Android.` / `UIKit.` / `Java.Lang.` without `#if` | Inserting `#if` can hide a compile error on one TFM and break the shared build. The next step (wrap the call) is human work |
| `MD106` | `[Service]` without a foreground type | Editing the manifest’s `foregroundServiceType` is a Play policy choice, not a mechanical fix |

`MD104` is reserved for IDisposable / handler disconnect and is unused. Reserving it is not permission to build a refactorer.

The `--fix` allow-list that does exist is small and non-behavioral: duplicate MAUI resource items, insert `<UseMaui>true</UseMaui>` when the project already looks like MAUI, deduplicate identical Android permissions, and align or bump `Version`. The plan still forbids bumping min SDK, removing permissions, writing signing files, rewriting TFMs, and generating icons. A SOLID edit is in that same family of “do not do this quietly.”

LeakAnalyser, not a refactorer, is the next step the `MD100` message already prints for visual-tree leaks.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| ReSharper, Rider | Inspections and structural refactorings that are designed to preserve behavior | This catalog’s MAUI-specific heuristics |
| Roslynator, SonarAnalyzer, Meziantou.Analyzer | Smell detection with compiler-backed code fixes | A prose essay about SOLID |
| NDepend | Dependency and complexity structure for large .NET codebases | A patch |
| Cursor and Copilot | A free-form edit of the file the developer has open | A reviewable guarantee. That is the same gap a new tool would have |

If the edit cannot be expressed as a Roslyn code fix with a known equivalence, the IDE assistant is already the place it happens, under a human’s eye, one file at a time. Duplicating that in `maui-dev` adds a second diff with less compiler knowledge, because `analyze` does not use Roslyn.

## 5. The gap worth filling

There is no SOLID gap this catalog should fill.

The gap that looks similar, and is smaller, is: for one heuristic, a diff that a human applies, when the edit has been proven boring. Candidates, in the order they might someday be boring enough:

1. None today. Section 3 is the reason each current id is a behavior change or a false-positive risk.
2. If a future heuristic is truly textual and duplicate-shaped (the way identical `UsesPermission` nodes are), it belongs on the `--fix` allow-list as a MauiDev plan change, with a fixture that shows the file before and after. It should not be branded as an AI refactorer, and it should not wait for a model.

A model choosing “which SOLID principle applies” is the part with the least value. The principles do not name a diff.

## 6. What a sound version would do, if the deferral were lifted

The bar, recorded so a later plan can be rejected against it:

1. One refactor from a named list: move type to file, extract method, introduce a seam. The list is closed. “Make it SOLID” is not on it.
2. One type per run.
3. The repo already has a test that calls that type. If it does not, the tool prints the smell and writes nothing. It does not call the test generator. The generator is itself deferred, and chaining two deferred tools is how an unreviewed rewrite lands.
4. Roslyn applies the edit, or the tool does not apply it. A model does not print a rewritten file. The existing plan would have to change before Roslyn is allowed into MauiDev. Until that change, this bar is unmet, which is another way of saying the idea stays deferred.
5. XAML, handler registration, `InitializeComponent`, and `DependencyService` are untouched.
6. `--dry-run` prints the diff. `--fix` writes it only after the allow-list names that refactor. Default is dry-run.
7. The model may write the commit message. It may not write the code.

Introduce-a-seam is allowed only when two callers exist or a test double is already in the test project. A new interface with one implementation is a failed run, not a successful extract.

## 7. First slice

No slice. Do not add `maui-dev refactor`.

The work that is allowed to proceed without this idea is the pull-request comment path in [ai-pr-reviewer.md](ai-pr-reviewer.md): the same findings, posted on a diff, with no edit. Comments teach the team which smells are real before any tool is allowed to change them.

If a maintainer still wants a `--fix` experiment, the only acceptable experiment is a design note that picks one id from section 3, shows ten real diffs from this hub, and counts how many are behavior-preserving. That note is not an implementation. Ten safe diffs would be the evidence to reopen the question for that id alone.

## 8. Later slices

Not sequenced. Recorded so they are not implied by the captured five stars.

| Slice | Would add | Would still refuse |
| --- | --- | --- |
| Evidence note | Ten real diffs for one id | Any write to the tree |
| Allow-list row | One `--fix` whose before/after fixture is in `MauiDev.Core.Tests` | A second id in the same change |
| Extract method | Roslyn extract, one type, tests already present | Model-authored method bodies |
| Introduce seam | Only with two callers or an existing test double | Interfaces with one implementation |

Each row requires the plan’s out-of-scope line on `MauiDev.Analyzers` to be explicitly revised if Roslyn is required. A regex `--fix` that inserts text near `new HttpClient(` does not meet the bar in section 6.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Shotgun rewrite | Dozens of files change and the diff cannot be reviewed | One type per run, if a run is ever allowed. Today: no run |
| Interface for everything | New abstractions with a single implementation | Two callers or an existing test double, or the run fails |
| Silent behavior change | A rename misses a XAML binding or a handler | XAML and handlers are excluded |
| No behavior lock | The project has no tests, so any rewrite is a guess | Print the smell from `analyze`. Write nothing |
| False positive made permanent | `MD100` inserts `-=` and drops a handler that lived in a base class | No `--fix` for `MD100` until the evidence note says otherwise |
| SOLID essay in the PR | The bot explains the Single Responsibility Principle under a ten-line change | The reviewer posts rule ids only. See the PR reviewer note |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 3 | `analyze` already flags a handful of concrete MAUI smells. A general SOLID engine is a different product, and the Roslyn package was declined for 1.1 / 1.2. |
| Differentiation | 25% | 2 | Structural refactoring belongs to Roslyn and ReSharper. An LLM rewrite is the part reviewers distrust. |
| Willingness to pay | 20% | 2 | Rider or an IDE assistant already covers the gesture. |
| Trustworthy first version | 20% | 2 | Behavior preservation is the product, and this lab does not have a proof for it. The test gate is also deferred. |
| How often it happens | 10% | 2 | Real cadence is episodic. The captured five stars overstate daily use. |

`0.25×3 + 0.25×2 + 0.20×2 + 0.20×2 + 0.10×2 = 2.25`, reported as 2.3.

## 11. Neighbors

- [PR Reviewer](ai-pr-reviewer.md) is the version of this idea that should ship: the same ids, no edit.
- [Test Generator](ai-test-generator.md) is the behavior lock this idea would need, and it is deferred for its own reasons. Do not build them together to unblock each other.
- [Error Resolver](ai-error-resolver.md) may someday print one diff for one resolved frame. That diff is not a refactor, and its `--fix` is also withheld.
- [Migration Assistant](ai-migration-assistant.md) has an explicit `rewrite` class that means “do not edit.” A refactorer that edits those files would undo that guard.
- [Documentation Generator](ai-documentation-generator.md) loses summaries when members move. Another cost of a broad rewrite.

## 12. Out of scope

- `maui-dev refactor`.
- `MauiDev.Analyzers`, unless a future plan revises [maudev-next.md](../plans/maudev-next.md) on purpose.
- Solution-wide SOLID rewrites, file splits of a `Page`, and interface extraction as a default.
- Using a model as the editor.
- Treating `analyze --fix` as approved by this document. It is not on the allow-list.

## 13. Open questions

1. Is there any current `MDxxx` whose fix is as boring as deduplicating an identical `UsesPermission`? The working answer is no. The evidence note in section 7 is how that answer gets overturned for a single id.
2. Should the reserved `MD104` (handler disconnect) be implemented as a better `MD100` before anyone discusses fixes? A more accurate finding reduces the temptation to auto-edit the noisy one. That is an `analyze` improvement, and it belongs in a MauiDev plan, not in a refactorer.
3. If Rider already extracts methods, what would a Nuvyntra command do that the IDE does not? The only honest answer is “apply a MAUI-specific edit the IDE does not know.” None of the current heuristics are safe enough to be that edit. Until one is, the command should not exist.
