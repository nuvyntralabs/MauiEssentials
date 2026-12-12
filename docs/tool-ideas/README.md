# Tool idea analyses

**Status:** Analysis only. Nothing here is scheduled, and nothing here reopens [MauiDev 1.1 / 1.2](../plans/maudev-next.md).  
**Captured:** 3 October 2026, from a nine-row table of tool ideas and a daily-usefulness star rating.  
**Written:** 4 October 2026.  
**Catalog:** [MauiEssentials](https://github.com/nuvyntralabs/MauiEssentials).  
**Author:** Niladri Prasad Padhy.

These notes answer one question: which of the nine ideas this catalog should build, and where the work would live. The star column is the captured rating of how often a developer feels the pain. The score is a separate judgment of fit for this lab.

## Score

Each input is 1–5.

`score = 0.25 × Nuvyntra fit + 0.25 × differentiation + 0.20 × willingness to pay + 0.20 × trustworthy first version + 0.10 × how often the job actually occurs`

The weights favor a small catalog that already ships `maui-dev`, HttpForge, Diagnostics, and DataMask. They are a poor model of a general AI-editor company. Tests and Docs tie at 2.9. Docs stays on the sequence because the first slice is a gap list. Tests stays off it until a mutation gate exists.

| Idea | Stars | Score | Call | Home | Analysis |
| --- | --- | --- | --- | --- | --- |
| AI Migration Assistant | 4 | 4.5 | Product | `maui-dev migrate` | [ai-migration-assistant.md](ai-migration-assistant.md) |
| AI API Contract Builder | 5 | 4.2 | Feature | HttpForge importer | [ai-api-contract-builder.md](ai-api-contract-builder.md) |
| AI PR Reviewer | 5 | 4.1 | Feature | `maui-dev` rules on a diff | [ai-pr-reviewer.md](ai-pr-reviewer.md) |
| AI Log Analyzer | 5 | 3.9 | Feature | ApiLens + Diagnostics, behind DataMask | [ai-log-analyzer.md](ai-log-analyzer.md) |
| AI Error Resolver | 5 | 3.7 | Feature | `maui-dev explain` | [ai-error-resolver.md](ai-error-resolver.md) |
| AI Dependency Advisor | 4 | 3.5 | Feature | `maui-dev dependencies` | [ai-dependency-advisor.md](ai-dependency-advisor.md) |
| AI Documentation Generator | 4 | 2.9 | Feature | `maui-dev package --validate` | [ai-documentation-generator.md](ai-documentation-generator.md) |
| AI Test Generator | 5 | 2.9 | Defer | Unscheduled | [ai-test-generator.md](ai-test-generator.md) |
| AI Code Refactorer | 5 | 2.3 | Defer | Unscheduled | [ai-code-refactorer.md](ai-code-refactorer.md) |

**Product** means a public surface worth extending. **Feature** means the job belongs on a command or package that already exists. **Defer** means the output is untrustworthy until something can prove behavior.

## Sequence

The first three steps need no model. One package map feeds migrate and dependencies. One report contract (`DoctorReport`, human / JSON / SARIF) feeds review comments. DataMask runs before any model sees a log, a stack, or a diff.

| Order | Job | Ship as | Model |
| --- | --- | --- | --- |
| 1 | Migration inventory and package map | `maui-dev migrate` | None |
| 2 | Asset-file conflicts, plus the same map beside Xamarin packages | `maui-dev dependencies` | None |
| 3 | Pull-request comments from existing rules | `analyze`, `permissions`, `dependencies` on the diff | A sentence under a rule id, later |
| 4 | JSON samples to an HttpForge interface | HttpForge importer | Infer types only. Emit stays deterministic |
| 5 | Stack frame mapped to source | `maui-dev explain` | After the frame resolves, and after DataMask |
| 6 | Local log clusters with cited lines | ApiLens (server) and Diagnostics (device) | After DataMask. Cite a line or a span |
| 7 | Public members missing XML docs | `maui-dev package --validate` | None |
| Later | Class-to-tests, SOLID rewrites | Unscheduled | Only after a mutation or behavior gate |

## Shared machinery

| Capability | Ideas | Already in the lab |
| --- | --- | --- |
| Package map and assets graph | Migration, Dependency Advisor | `maui-dev migrate` (`MD600`–`MD602`), `maui-dev dependencies` (`MD500`–`MD503`) |
| Rule findings on a diff | PR Reviewer, Code Refactorer | `AnalyzeEngine`: `MD100`–`MD103`, `MD105`, `MD106` |
| Contract emit | API Contract Builder | `Plugin.Maui.HttpForge` generates the client from a C# interface |
| Crash and request evidence | Error Resolver, Log Analyzer | `Plugin.Maui.Diagnostics`; ApiLens in NETEssentials |
| Redaction before a model call | Error Resolver, Log Analyzer, PR Reviewer | `NuvyntraLabs.NET.DataMask` (hub submodule, 0.1.1, not published) |

## What these notes refuse

- Nine new repositories, nine chat windows, or a new NuGet id per row.
- A model call on the path that already has a deterministic check.
- Reopening the [1.1 / 1.2 out-of-scope list](../plans/maudev-next.md): no Xamarin.Forms rewriter, no `MauiDev.Analyzers` Roslyn package, no CLI telemetry, no `dotnet nuget push` from a laptop.
- Treating the star column as a build order.

`nuvyn` keeps shelling `maui-dev doctor`. None of these commands are wired into `nuvyn init` or `nuvyn adopt`.
