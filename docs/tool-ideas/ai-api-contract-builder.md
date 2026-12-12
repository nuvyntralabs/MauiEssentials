# AI API Contract Builder

**Status:** Analysis only. Recommended feature. Not scheduled.  
**Captured usefulness:** 5 / 5.  
**Strategic fit:** 4.2 / 5.  
**Call:** Feature.  
**Home:** An importer that emits a [Plugin.Maui.HttpForge](https://www.nuget.org/packages/Plugin.Maui.HttpForge) interface. HttpForge itself stays the contract layer.  
**Index:** [README.md](README.md).

Turn a messy description of an HTTP API into C# models, a client, and a fixture that checks the models against the samples they came from.

## 1. The job

A developer has one or more of:

- A valid OpenAPI document.
- An OpenAPI document that disagrees with production.
- A Postman or Bruno collection.
- A handful of JSON responses and requests, sometimes with a prose note about auth.

They want a typed client in a MAUI app: records for bodies, an interface for operations, and a test that fails when the records invent a field.

The captured row says “OpenAPI/JSON → C# models, clients, validation.” The OpenAPI half is largely solved. The JSON-and-prose half is the job worth doing.

## 2. Who has it, and how often

The pain spikes while a team is integrating a partner API. It is quiet on a product that has one internal API and a maintained spec. Five stars fits an integration-heavy week and overstates a normal week. Willingness to pay is still high, because a wrong partner contract costs days, and the day it arrives is when a sample payload shows up without a spec.

## 3. What this catalog already does

HttpForge is the emit target. The developer declares a C# interface. The source generator writes the `HttpClient` implementation at compile time. There is no runtime reflection request builder, and a reflection fallback is not planned.

```csharp
public interface IUserApi
{
    [Get("/users/{id}")]
    Task<User> GetUser(int id, CancellationToken cancellationToken = default);

    [Post("/users")]
    Task<User> CreateUser([Body] CreateUserRequest request);
}
```

HttpForge does not replace ApiResilience, ApiCache, SecureSession, or SmartUpload. Those stay separate `IHttpClientBuilder` registrations. An importer that emits retry policy, cache keys, or certificate pins has crossed into those packages.

HttpForge also does not read OpenAPI today. The interface is the contract. That split is the reason an importer can exist without changing the generator: the importer writes the interface and the records; the generator the catalog already ships writes the client.

## 4. What the rest of the market already does

| Product | What it already covers | What it leaves |
| --- | --- | --- |
| [NSwag](https://github.com/RicoSuter/NSwag), [Kiota](https://learn.microsoft.com/openapi/kiota/), OpenAPI Generator | Deterministic clients and models from a real OpenAPI document | Specs that lie, and inputs that are not OpenAPI |
| [Refit](https://github.com/reactiveui/refit) | Hand-written interface, generated client. Closest cousin of HttpForge | Authoring the interface from samples |
| Swashbuckle | OpenAPI produced from ASP.NET Core. The opposite direction | Client code |
| Postman, Bruno | Collections and example bodies. This is the messy input | A compiling MAUI client |

If the input is valid OpenAPI, the sound recommendation is Kiota or NSwag, or a hand-written HttpForge interface. This catalog should not ship a second OpenAPI code generator.

## 5. The gap worth filling

Infer a candidate contract from observed JSON, then prove it.

Observed means the property appeared in a sample. Inferred means a model guessed it from a name or from prose. Inferred properties are excluded from the fixture and marked in the generated file. A reviewer can see the difference in the diff.

Auth, pagination, and error bodies are sections of the output even when the answer is “unknown.” A client that compiles and then fails on page two or on a 401 is the usual miss.

## 6. What a sound version does

Two stages. Only the first may call a model. The second is deterministic and is the only stage that writes C#.

**Stage A — contract draft.** Input is a folder of samples:

```text
samples/
  get-user-42.response.json
  create-user.request.json
  create-user.response.json
  notes.md          # optional, human, not required
```

A sidecar `operations.json` names the method, verb, and path template for each file. When the sidecar is missing, Stage A may propose one. The proposal is data, not C#.

**Stage B — emit.** A generator, with no model on the path, writes:

- `User.cs` and `CreateUserRequest.cs` as records. Nullability follows presence across samples: a property missing from any sample of that operation is nullable. The file header comments the counts (`present in 4 of 5 samples`).
- `IPartnerApi.cs` as an HttpForge interface using the existing attributes (`Get`, `Post`, `Body`, and the cancellation token parameter HttpForge already expects).
- `PartnerApiContractTests.cs` that deserializes every sample and fails if a non-inferred property is absent, or if the deserializer throws.

Stage B refuses to emit a property that is not in a sample and not in an explicit inferred list. The inferred list is a JSON file the human can delete.

Validation in the captured row means this fixture, plus the nullable annotations. It does not mean a new validation framework. Form validation of UI fields stays `Plugin.Maui.FormValidation`.

## 7. First slice

No model. Samples plus a handwritten `operations.json` are enough to prove emit.

1. A small tool, `httpforge-import`, living with HttpForge (CLI or a `dotnet` tool in that repo), not in MauiDev. MauiDev diagnoses projects. HttpForge owns the contract.
2. Input: the sample folder and `operations.json` only.
3. Output: interface, records, and the deserializer test, under a directory the user passes. `--dry-run` prints the file list.
4. Types are JSON-shaped: objects become records, arrays become `IReadOnlyList<T>`, numbers become `long` when every sample is integral and `double` otherwise, `true` / `false` become `bool`. No enum inference in slice 1 (a string that happens to repeat is still a string).
5. Tests in the HttpForge repo: a fixture folder in, a known interface out, the generated test passing against those fixtures.

Acceptance: given three checked-in samples, the command’s output compiles against `Plugin.Maui.HttpForge` and the contract test passes. Deleting a required property from a sample fails the test. Adding a property in the C# that is not in the sample fails a second test that the importer’s own suite runs (the generator is not allowed to invent).

OpenAPI import is not in slice 1. Document the recommendation: use Kiota or NSwag, then wrap the calls in HttpForge only if the app wants the HttpForge attribute style. Do not chain two generators.

## 8. Later slices

| Slice | Adds | Model |
| --- | --- | --- |
| 2 | Postman collection v2.1 export as a source of samples and paths | None, if the collection contains example bodies |
| 3 | A draft `operations.json` when the folder is only response files and prose | Yes, and the draft is reviewed before Stage B |
| 4 | Error-body samples mapped to a dedicated record, still not thrown as a new exception type unless HttpForge already surfaces non-success | None |
| 5 | A note in the migration package map when a Xamarin REST client package is the thing being replaced | None. See [ai-migration-assistant.md](ai-migration-assistant.md) |

Prose and PDF stay behind slice 3. A PDF that “defines” an API is how invented fields enter.

## 9. Failure modes

| Failure | What it looks like | Guard |
| --- | --- | --- |
| Invented fields | A property appears because similar APIs have it | Every property is observed or listed as inferred. Inferred properties are excluded from the fixture |
| Required guessed wrong | A sometimes-absent field is non-nullable and crashes | Presence counts set nullability and are printed in the header |
| Auth and paging skipped | The client compiles and fails on the second page or a 401 | Those sections exist even when the value is `unknown` |
| Spec drift | Yesterday’s samples still pass and today’s API changed | The fixture is part of the app’s CI. New samples are a PR |
| Second generator | OpenAPI in, HttpForge out, via an intermediate the team does not own | Slice 1 does not read OpenAPI. Recommend Kiota or NSwag for that input |
| Policy smuggled in | The importer emits retry counts or pins | Those belong to ApiResilience and TlsPin. The importer emits the interface only |

## 10. Score

| Input | Weight | Score | Basis |
| --- | --- | --- | --- |
| Nuvyntra fit | 25% | 5 | HttpForge is the emit target. The missing piece is an importer. |
| Differentiation | 25% | 4 | Clean OpenAPI belongs to NSwag and Kiota. Sample-to-contract with a fixture gate is still open. |
| Willingness to pay | 20% | 4 | A bad partner spec burns days. A CLI that turns samples into a compiling client is the adopt path. |
| Trustworthy first version | 20% | 4 | Generation is deterministic. A model, if used later, only proposes types the fixture can reject. |
| How often it happens | 10% | 3 | Common in integration work, quiet otherwise. Below the captured five stars. |

`0.25×5 + 0.25×4 + 0.20×4 + 0.20×4 + 0.10×3 = 4.15`, reported as 4.2.

## 11. Neighbors

- [Migration Assistant](ai-migration-assistant.md) may point a Xamarin HTTP stack at HttpForge. The importer is how the new interface gets written after that pointer.
- [Documentation Generator](ai-documentation-generator.md) might want XML docs on the generated records. Generate them from the sample counts, or leave the summaries empty and let the doc-gap check fail until a human writes them. Empty is more honest.
- [Test Generator](ai-test-generator.md) is a different kind of test. The contract fixture deserializes captured bytes. It does not invent behaviors.

## 12. Out of scope

- Replacing NSwag, Kiota, Refit, or Swashbuckle.
- A reflection-based HttpForge fallback.
- Emitting ApiResilience, ApiCache, SecureSession, SmartUpload, or TlsPin configuration.
- Server-side controllers from a spec.
- Runtime schema validation inside the MAUI app. The check is a unit test.

## 13. Open questions

1. Should `httpforge-import` be a `dotnet` tool in the HttpForge repo, or a one-shot source generator that reads additional files? A tool is easier to review because the C# is a diff. A generator hides the contract in build output. Prefer the tool.
2. How should conflicting types be reported when `id` is a number in one sample and a string in another? Slice 1 should fail the command with the two file names, not pick one.
3. Does the catalog want a Refit emit target as well? HttpForge is the MAUI client this catalog ships. A second emit target doubles the fixture matrix. Ship HttpForge only unless a concrete host asks.
