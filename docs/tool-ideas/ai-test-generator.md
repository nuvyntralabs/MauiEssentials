# AI Test Generator

**Status:** Analysis only. Deferred. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 2.9 / 5.  
**Call:** Defer, until a generated file can be rejected when a seeded bug still passes.  
**Home:** Unscheduled. If it is ever built, the first target is a pure function or a viewmodel in an existing Nuvyntra test project, using xUnit, which is what this catalog’s test projects already use.  
**Index:** [README.md](README.md).

Given a C# class, emit unit tests and integration tests. The captured job is real. The usual output locks in the current implementation, including its bugs. This note describes the gate that would make the job worth doing, and why the gate is the product.

## 1. The job

A developer points at a class and wants tests that:

- Call the public surface.
- Fail when the behavior is wrong.
- Run in CI without a device.
- Name a behavior, so the next edit can tell what broke.

They also often want tests for private helpers, page code-behind, and “integration” that means a phone. Those three requests are how the suite becomes a liability. Coverage goes up. A one-line mutation of the production code still passes, because the assertions describe the code as it is today.

## 2. Who has it, and how often

Writing tests is frequent, so five stars feels right at the moment of generation. Net usefulness is lower. Every generated file needs a human to decide whether it tests behavior or the current source. The time saved at generation is paid back at the next refactor, when the tests fight an honest change.

Diffblue spent years on mutation-style generation for Java and did not become a default daily tool. Copilot, Cursor, and JetBrains AI already draft the weak version inside the editor, at no extra product cost. A new generator has to beat that draft on honesty, not on speed of emitting a file.

Willingness to pay exists where a team is graded on coverage. It disappears when the tests fail for the wrong reason. Score this as medium pay, and low trust, until the gate below has been run on this catalog’s own code.

## 3. What this catalog already does

MauiEssentials test projects are xUnit projects next to the library (`tests/` per plugin, `MauiDev.Core.Tests` for the CLI). They are written by hand. Nothing in the catalog emits them.

Relevant neighbors, none of which are a test writer:

| Piece | Relationship |
| --- | --- |
| `maui-dev analyze` | Finds patterns worth a regression (`MD101` HttpClient, `MD102` fire-and-forget). It does not generate a test |
| HttpForge contract fixture | Deserializes captured JSON. That is a contract test, specified in [ai-api-contract-builder.md](ai-api-contract-builder.md). It is not a behavior test of a class |
| `Plugin.Maui.LeakAnalyser` | Detects visual-tree leaks at runtime. A generated UI test is not a substitute |
| MVVMExpress | Viewmodels depend on `INavigator`, `IDialogs`, `IMainThread`. A testable viewmodel is one that takes those interfaces. A generator that new’s a page is untestable in CI |

[Stryker.NET](https://stryker-mutator.io/docs/stryker-net/introduction/) is the mutation runner a gate would shell. It is not a Nuvyntra package. Shipping a private mutator is out of scope.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| Copilot, Cursor, JetBrains AI | An in-editor draft of an xUnit file | A reason to discard the file |
| Qodo | Test generation and review as a product | Proof on this catalog’s viewmodels |
| Stryker.NET | The mutation score that would make a file honest | The tests themselves |
| Diffblue Cover | The cautionary case: mutation-style generation, mostly Java | A .NET MAUI default |

The editor draft is the incumbent for “class → tests.” This catalog should not ship a second draft.

## 5. The gap worth filling

A file is kept only when a seeded bug fails at least one new test.

That is the whole product. Generation without the gate is the incumbent. The gate without a generator is a manual practice (write a test, comment out a condition, confirm red, restore). Both halves have to exist before this row moves from Defer to Feature.

What the tests are allowed to call:

- Public methods and public constructors.
- Interfaces the production type already takes in its constructor (`INavigator`, `IMainThread`, an `HttpClient` or HttpForge interface).

What they are not allowed to call:

- Private or internal members, including via `InternalsVisibleTo` added for the generator.
- `Page`, handlers, XAML, or anything that needs an emulator.
- `DateTime.Now` without an injected clock. TimeKit is the business-day library. A generator should not invent a clock abstraction the type does not have.

Integration, in this note, means `WebApplicationFactory` for an ASP.NET type, or a viewmodel constructed with fakes. It does not mean a device run. MAUI UI tests stay hand-written.

## 6. What a sound version does

Input: a project path, a type name, and the test project that already references it.

Steps:

1. Refuse if the type is a `Page`, a handler, or has no public constructor the tool can call with interfaces and primitives. Print the reason. Exit `2` is wrong (that is usage). Exit `0` with a skip result matches MauiDev’s “pass/skip” exit. Prefer a skip, so CI that points at a page does not go red.
2. Generate xUnit tests that call public methods. Names state a behavior (`GetUser_when_id_is_unknown_returns_null`), not `TestMethod1`.
3. Run them. If they fail, discard the file and report the compiler or assertion error. A red generated suite is not delivered.
4. Seed one mutant. The cheapest seed, before Stryker is wired, is a single hand-authored change: flip a comparison or force an early return, in a copy of the source used only for the test run, restored afterward. The copy lives in a temp directory. The repo is not edited.
5. Run the new tests against the mutant. If they still pass, delete the generated file and report “mutant survived.” If they fail, keep the file and report which test killed the mutant.
6. The report lists the public members that were not exercised. Silence about a member is how coverage theater starts.

No model is required for the gate. A model may draft the assertions in step 2. The gate is what decides. If the model is skipped and the tool cannot draft a meaningful assertion, the result is a skip, not a file full of `Assert.NotNull(result)`.

`Assert.NotNull` on a value the method always returns, and snapshots of an entire object graph, are rejected even if a mutant dies, when the only assertion in the file is `NotNull` or a full-object snapshot. Those kill mutants by accident and break on formatting. This rule can be a lint over the generated file: at least one assertion must mention an input the test set (a specific id, an empty string, a cancelled token).

## 7. First slice

Not a product slice. A spike on one type this catalog owns, checked in as a document of the result, not as a generator.

1. Pick one pure function (Guard, DataMask, or TimeKit are candidates because they have no MAUI dependency) or one viewmodel whose constructor takes interfaces.
2. Generate tests by hand or with an editor, following section 6.
3. Apply one mutant by hand. Record whether a new test failed.
4. If the mutant survives, stop. The idea stays deferred. Write the outcome in the spike notes.
5. If the mutant dies, repeat on a second type, including one MAUI viewmodel. Two successes is the evidence that would reopen this note. One success on a pure function is not.

There is no CLI in the first slice. A command that emits tests before the spike has succeeded is the thing this note defers.

Acceptance of the spike: a short record of the type, the mutant, and pass or survive. No new NuGet. No change to `maui-dev`.

## 8. Later slices

Only if the spike kills mutants on two types.

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | Stryker.NET on the generated file, threshold “at least one mutant killed per public method under test” | A file that misses the threshold |
| 3 | A `dotnet` tool that runs steps 1–6 for one `--type` | Pages, handlers, private members |
| 4 | Viewmodels with fake `INavigator` / `IMainThread` | Constructing a `Page` |
| 5 | A regression test drafted from a resolved stack frame (see [ai-error-resolver.md](ai-error-resolver.md)) | Claiming the crash is fixed because the test is green |

Slice 5 depends on the explain command existing and on the same gate. A test that only asserts “no exception” on the happy path does not count as killing a mutant.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Change-detector tests | Assertions mirror today’s branches, so a fix breaks the test | Mutant must die, or the file is deleted |
| Private surface | Tests call helpers that should be free to change | Public members only. No new `InternalsVisibleTo` |
| Device fiction | A generated MAUI UI test cannot run in CI | Skip pages and handlers |
| Green and empty | Tests pass because they assert nothing | Require an assertion tied to an input the test set. Reject a file whose only assertion is `NotNull` or a full snapshot |
| Mutant that does not compile | The seed is nonsense, so the run proves nothing | The mutant must compile and differ from the original. If it does not compile, pick another seed, do not keep the tests |
| Committed temp mutant | The flipped comparison lands in git | Mutate a temp copy. The repo’s production file is read-only |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 3 | The packages have xUnit projects, so a file has a place to land. Nothing in the lab writes tests today. |
| Differentiation | 25% | 3 | A viewmodel generator with a mutation gate would stand apart. The class-to-tests pitch would not. |
| Willingness to pay | 20% | 3 | Teams pay for coverage pressure. They stop when the tests fight the next edit. |
| Trustworthy first version | 20% | 2 | The gate is the product, and it is unproven on this code. |
| How often it happens | 10% | 4 | Generation is frequent. Trust is why the verdict is still defer. |

`0.25×3 + 0.25×3 + 0.20×3 + 0.20×2 + 0.10×4 = 2.9`

Same score as the documentation gap list. The gap list ships first because it cannot lock in a bug. This one can.

## 11. Neighbors

- [Code Refactorer](ai-code-refactorer.md) needs tests as a behavior lock, and also wants to generate the edits those tests would fight. Both stay deferred. Building the refactorer first, with no tests, is the worse order.
- [API Contract Builder](ai-api-contract-builder.md) fixtures are captured bytes. They are allowed to ship because the expected JSON is an input, not a guess about behavior.
- [Error Resolver](ai-error-resolver.md) cites a frame. Turning that frame into a test is slice 5, after explain and after this gate.
- [PR Reviewer](ai-pr-reviewer.md) should not comment “add tests” as a generic nag. If a generator ever exists, the reviewer still does not run it.

## 12. Out of scope

- A coverage badge as a success metric.
- Tests of private methods.
- UI tests, screenshot tests, and emulator runs.
- Replacing xUnit, NUnit, or MSTest projects the host already has. If the spike happens, it targets xUnit because that is what these repos use. It does not convert a repo.
- A Stryker clone.
- Checking the generator into `maui-dev` before the spike kills a mutant twice.

## 13. Open questions

1. Which type is the spike? DataMask is a good candidate: pure, no MAUI, and a wrong mask is visible. Guard is a good second candidate. A viewmodel should be third, not first, because constructor fakes hide a weak assertion.
2. Who restores the mutant if the process is killed? Temp directory only. Never edit the working tree. If the implementation is ever tempted to patch and revert, that is a bug in the spike.
3. Does “one mutant killed” allow a test that fails for an unrelated reason (compile error in the test, timeout)? No. The test must fail an assertion, and the same test must pass on the unmutated code.
