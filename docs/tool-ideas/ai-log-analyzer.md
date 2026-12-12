# AI Log Analyzer

**Status:** Analysis only. Recommended feature. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 3.9 / 5.  
**Call:** Feature.  
**Home:** A local clusterer in front of ApiLens (server) and `Plugin.Maui.Diagnostics` (device). `NuvyntraLabs.NET.DataMask` runs before any model sees text.  
**Index:** [README.md](README.md).

Read a large application log and return errors, repeated patterns, and a probable cause that cites the line it came from.

## 1. The job

Someone has a file, or a buffer, that is too long to read. They want:

- The distinct failures, with a count, instead of four thousand copies of one exception.
- A few exemplar lines for each pattern.
- A probable cause that points at one of those lines, or at a request span when one exists.
- A clear statement when the tool cannot know whether the pattern is new.

The captured row says “Large application logs → errors, patterns, probable causes.” The first two are a clustering problem. The third is a sentence. The sentence is the part that has to be tied to evidence, and the part that must not see raw secrets.

## 2. Who has it, and how often

On-call engineers hit this daily. Library authors hit it rarely. Five stars matches an operator’s week and overstates this catalog’s own day, which is packages and MAUI tooling. The audience that feels the pain already has Datadog, Seq, Splunk, or Application Insights if they run a server. The slice this catalog can offer them is a local pass over a file they are allowed to keep on disk, plus the in-process explanation ApiLens already aims at.

Willingness to pay for a second log product is low. Willingness to use a command that runs next to ApiLens or Diagnostics is the adopt path.

## 3. What this catalog already does

Three different tools already sit next to this job. None of them is a log chatbot.

| Tool | What it sees | What it does not see |
| --- | --- | --- |
| [ApiLens](https://github.com/nuvyntralabs/NuvyntraLabs.NET.ApiLens) (NETEssentials) | Why one ASP.NET Core request was slow or failed. Development dashboard at `/_apilens` | A multi-gigabyte log file from a phone |
| [Plugin.Maui.Diagnostics](https://www.nuget.org/packages/Plugin.Maui.Diagnostics) | Crash, ANR, unhandled exceptions, pre-crash breadcrumbs | A server log warehouse |
| [Plugin.Maui.AppHealth](https://www.nuget.org/packages/Plugin.Maui.AppHealth) | App, device, and environment health reports | Exception clustering |
| `maui-dev telemetry` | Whether the app references App Center, Crashlytics, Sentry, Application Insights, Diagnostics, or Observability (`MD700`–`MD702`) | The contents of those SDKs’ logs |
| [DataMask](https://nuvyntralabs.github.io/packages/nuvyntralabs-net-datamask/) | Phone, email, card, Aadhaar, PAN, GSTIN, JWT, API key, connection string, and named JSON properties. Hub submodule at 0.1.1. Not published | A general log pipeline. Plugins do not reference it. The host calls it |

`Plugin.Maui.Observability` is the umbrella export path for a set of runtime plugins. It is not a log analyzer. `Plugin.Maui.Pulse` shows an allow-listed live session. It is not a file clusterer.

DataMask’s contract matters here: unrecognized input is masked entirely, and the methods do not throw. A log line that does not match a known shape becomes a fully masked line rather than a leaked line. That is the right failure direction for a file that may contain PAN, Aadhaar, or a connection string.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| Datadog, Splunk, Elastic, New Relic | Retention, baselines, and a hosted assistant over the same store | A file that must not be uploaded |
| Sentry, Azure Monitor | Grouped errors with release and user context | In-process “why this request” without their SDK |
| [Seq](https://datalust.co/seq) | Structured log search that .NET teams already run locally | A one-shot cluster of a file a tester emailed |
| ApiLens | One ASP.NET Core request, from diagnostics the process recorded | The email attachment of a raw log |

A paste box cannot answer “is this new?” because it does not have last week. Saying so is part of the output.

## 5. The gap worth filling

Cluster one file on disk. Cite lines. Attach an ApiLens capture when a request id in the file matches a capture the user already has locally. Mask before any optional explanation.

The probable-cause sentence is allowed only as a label on a cluster the tool computed. If the sentence cannot point at a line number or a span id, it is omitted.

## 6. What a sound version does

Input: a path to a text or Serilog JSON file, and an optional path to an ApiLens export. No network.

Pipeline:

1. Read the file as text. Do not shell it to a model.
2. Run DataMask over each line (or over known JSON properties when the line is JSON). Keep a masked copy. Keep the original only in memory for line numbers, and do not write the original into the report.
3. Group lines that share an exception type and a message template. A template replaces numbers, GUIDs, and quoted strings with placeholders so “timeout after 5001 ms” and “timeout after 4998 ms” count as one pattern.
4. Emit, per group: count, exception type, template, first line number, and up to three exemplar line numbers.
5. If an ApiLens export contains a request id that also appears in a group, attach that span id and the ApiLens slow-or-failed reason.
6. Sort groups by count, descending. Cap the human report at the top 20. JSON includes the rest.
7. The report says, in a fixed sentence, that this command cannot tell whether a pattern is new.

Exit codes follow `maui-dev` if the command lives there (`0` empty or only info, `1` when the caller passed `--warn-as-error` and any group exists, `2` usage). A log full of errors is not automatically a failed command. The file was read successfully. Prefer exit `0` unless the user asked to fail on any error group. Document that choice so CI does not go red because production logs contain errors.

Where the command lives:

- Device logs and Diagnostics breadcrumbs: a future `maui-dev logs` is a reasonable home, because MauiDev already shells sibling tools and already scans for crash SDKs. It must not upload, matching “the CLI collects nothing.”
- ASP.NET Core request logs: the home is ApiLens, in NETEssentials, next to the dashboard. MauiEssentials should not grow a server log product inside a MAUI CLI if the input is an ApiLens capture.

Slice 1 can be one command that detects which input it was given (plain file versus ApiLens export) and refuses to pretend a MAUI crash log is an ASP.NET trace.

## 7. First slice

No model. No upload. No new runtime plugin.

1. A library function, testable without MAUI, that implements steps 3–4 on a string. DataMask is called by the host before that function if the host has the package. The function itself does not PackageReference DataMask, matching the utilities rule that plugins and tools do not take a sibling dependency unless the host opts in. If the command is a `maui-dev` verb, the CLI may reference DataMask the way a host does, because the CLI is the host. That reference is a product decision for the MauiDev repo, not a Plugin.Maui package reference.
2. Fixture: 100 lines, 90 of them the same `HttpRequestException` with different timings, 10 of them a `NullReferenceException`. The report has two groups, counts 90 and 10, and three exemplar line numbers on the larger group.
3. Fixture: a line containing a connection-string-shaped password. The report’s exemplar text does not contain the password. If DataMask is not wired yet, the exemplar is replaced with the line number only. Line numbers are the fallback that cannot leak.
4. Human output and JSON. SARIF is a poor fit for a log cluster (there is no source rule). Skip SARIF for this command.

Acceptance: both fixtures pass, the process makes no socket connection (test can run with a denied network if the suite has that hook; otherwise a code review check that the command has no `HttpClient`), and the fixed “cannot know what is new” sentence is present.

## 8. Later slices

| Slice | Adds | Still refuses |
| --- | --- | --- |
| 2 | Match a request id to a local ApiLens export and print the span id | Uploading either file |
| 3 | Diagnostics breadcrumb file (if Diagnostics grows an export) joined by timestamp window | Reading breadcrumbs out of a running app from this command |
| 4 | A one-sentence cause per group, required to include a line number, after DataMask | A cause with no citation |
| 5 | A baseline file from a previous run, so “new” means “absent from that file” | Claiming novelty without the baseline argument |

Slice 5 is the first time the tool may say a pattern is new, and only relative to the file the user passed as `--baseline`.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Confident story, thin evidence | A paragraph names a cause and cites nothing | Every cause includes a line number or a span id, or it is omitted |
| Secrets in the prompt | Logs hold PAN, Aadhaar, JWTs, and connection strings | DataMask first. If masking is unavailable, exemplars are line numbers only |
| False novelty | A pattern looks urgent because the file has no history | The fixed sentence. “New” only with `--baseline` |
| Duplicate of the APM | The feature asks teams to paste what Datadog already indexed | The input is a local path. There is no “connect your Datadog account” mode |
| Template explosion | Every line is its own group because a GUID was left in the message | Placeholder rules for numbers, GUIDs, and quoted strings, with a test |
| Multi-line stack split | One exception becomes fifty groups | Join lines that are stack frames (leading `at `) to the previous exception line before grouping |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 5 | ApiLens owns request failure. DataMask owns redaction. Diagnostics owns the device crash. |
| Differentiation | 25% | 4 | A hosted log assistant is a crowded market. A cited local cluster is not. |
| Willingness to pay | 20% | 3 | Operators pay their APM. They will run a local clusterer. They rarely buy a second log product. |
| Trustworthy first version | 20% | 3 | Clustering and citation are deterministic. The probable-cause sentence is the fragile part and stays behind a later slice. |
| How often it happens | 10% | 4 | High for on-call, lower for this catalog’s library work. |

`0.25×5 + 0.25×4 + 0.20×3 + 0.20×3 + 0.10×4 = 3.85`, reported as 3.9.

## 11. Neighbors

- [Error Resolver](ai-error-resolver.md) starts from one stack, not from a file of many. They share DataMask and frame-shaped text. The log command groups. The explain command maps one trace to source.
- [PR Reviewer](ai-pr-reviewer.md) does not read production logs.
- [Documentation Generator](ai-documentation-generator.md) is unrelated. Do not generate a “log architecture” page from a sample file.

## 12. Out of scope

- A log warehouse, retention policy, or baseline service.
- Replacing Datadog, Seq, Splunk, Elastic, Sentry, or Azure Monitor.
- `maui-dev telemetry` growing into a collector. That command scans package references. It collects nothing.
- Sending breadcrumbs off the device. Diagnostics stays the crash product.
- A Plugin.Maui package that uploads logs. Hosts that want export already have Observability.

## 13. Open questions

1. Is the first command `maui-dev logs` or an ApiLens CLI in NETEssentials? If the fixture that matters first is a MAUI `adb logcat` capture, MauiDev is the home. If it is an ASP.NET request export, ApiLens is the home. The clustering function can be shared only if a third package is justified. Prefer copying a small function over a new shared package until both hosts exist.
2. Which Serilog JSON fields are the message template versus the rendered message? Slice 1 should prefer `@mt` / `@x` when present, and fall back to the rendered line.
3. DataMask is not published. Shipping `maui-dev logs` with a PackageReference to an unpublished package blocks the command. Until DataMask publishes, exemplars stay line-number-only. That is the slice 1 fallback, and it is acceptable.
