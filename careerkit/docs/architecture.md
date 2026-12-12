# Career repository architecture

Career Kit maintains Qijin Xu’s résumé. It records his contributions to projects and their documented outcomes. Project previews belong in each project’s repository. The website is responsible for selecting and refreshing them.

`career.json` stores public career facts, sources, approved wording, and publication permissions. Résumés, LinkedIn, and the website select their own content. Changing a fact updates the outputs that use it on the next build. [Career data](../../career.json) · [Data schema](../schemas/career.schema.json)

```mermaid
flowchart LR
  I["Local originals and import snapshots"] -->|Owner verifies and approves| K["career.json"]
  K --> P["Filter by source, status, and channel"]
  P --> S["Résumé selection and wording"]
  S --> T["Four local PDFs"]
  T --> F["Page count, reading order, and links"]
  S --> A["Changes to approved public copy"]
  A --> R["Optional AI review"]
  R -->|Owner accepts wording| K
  P --> L["LinkedIn draft for manual use"]
  P --> W["Website JSON and portable JSON Resume"]
```

| Layer | Responsibility |
| --- | --- |
| Original records | `private/` keeps originals, import snapshots, conflicts, and detailed historical records on the owner's machine. |
| Career facts | Each claim in `career.json` uses a stable ID and references a role and source. An output can use a record when its source is public, its status is `documented`, and its channel is allowed. |
| Selection and wording | `allowlist` sets channel permissions. `wording` and `profileWording` store approved copy. `careerkit/views/profiles.json` controls selection, display headings, and section order. |
| Rendering and delivery | The regular PDF goes in the root. `manual/` holds uploads and review notes. `build/` holds website data, machine reports, and the review cache. |

## Data and privacy

- `sources` records origin, scope, and version. Each record points to a `source` and can use `locator` to identify the relevant passage. Metrics have a display value and an evidence kind of `reported`, `target`, or `estimate`. Placeholders reuse the same value across outputs.
- `roles` preserves employers, titles, and dates. Claims belong to roles, and awards point to claims. Hiding a role also hides its claims and awards. The generator adds approved award recognition to the summary. Certificate issue dates may be omitted when unknown.
- Keep Git history limited to public material. The channel allowlist governs which public records appear in each output. Keep client details, raw exports, and unconfirmed facts under `private/`. Imports preserve conflicting accounts for the owner to verify. [Imported sources](migration.md#imported-sources)

## Content selection

Experience runs in reverse chronological order by role start date. When a job description is supplied, the selector ranks claims within each role by the number of matching topics, then by the profile's topic matches and priorities. Authored order breaks ties. Matching recognizes common acronyms and full terms, including RAG and retrieval-augmented generation. One-page profiles limit claims per role. A full build includes all claims approved for that view. [Profile configuration](../views/profiles.json)

Claims start with `statement`. Channel overrides use `wording.resume`, `wording.linkedin`, or `wording.website`. A résumé profile can override résumé wording through `profileWording.<profile>`. The regular and static PDFs share `general`. Architect emphasizes implementation and production validation. Engineering Leadership emphasizes decisions, cross-functional delivery, and outcomes. Profile headings describe the target direction, while experience entries retain actual job titles.

## ATS checks and AI review

pypdf checks page count, extractable text, and links. It verifies the name, email, job titles, dates, and section order. The static edition requires zero embedded links. On overflow, the build reports the edition, the number of extracted lines on later pages, and the longest selected bullet as a place to start shortening. Individual hiring systems apply their own parsing and matching rules. [Greenhouse résumé parsing guidance](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse)

Review prepares `build/ats/request.json` from approved résumé data. It includes changed public entries or a candidate for shortening. The regular and static editions share wording and review. A locally configured model can review all affected editions in one request. GitHub Actions runs the deterministic checks.

Responses must conform to the schema and match the current `requestId`. Validation checks metric placeholders, target and estimate qualifiers, and detectable factual changes. The report includes the original wording, suggestion, reason, and source. The owner decides what to save in `career.json`. Identical inputs reuse cached results. Failed responses remain eligible for retry. [Review workflow](migration.md#resume-review) · [Response schema](../schemas/review-response.schema.json)

## Build and website integration

The build uses the existing pdfLaTeX template and stages outputs before replacing the last successful delivery. The PDF compilation date comes from `asOf`. Byte-for-byte reproduction across machines requires matching TeX, font, and package versions. [Research](research.md) · [Verification](verification.md)

The website JSON follows the site's strict Zod schema. Other consumers can use the portable output, which is validated against a pinned JSON Resume schema. The portable output retains certificates without issue dates. The local `websiteGaps` report records the certificates omitted from the website feed. [Website data](migration.md#website-data)

GitHub verifies source changes. Manual publication from `main` updates the regular PDF and website JSON on `resume-pdf`. The owner uses the LinkedIn drafts and targeted PDFs manually. The same approved data can support future bios, interview preparation, or promotion materials. [Publishing](migration.md#publishing-on-github)
