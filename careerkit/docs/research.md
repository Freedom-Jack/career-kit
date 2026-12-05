# Research and design decisions

On December 4, 2026, we compared tools for maintaining sourced career data in Git, retaining a one-page PDF, and serving the existing website.

| Option | Fit for this repository |
| --- | --- |
| JSON Resume | Open schema for experience, projects, skills, and credentials. Suitable for interchange. Pagination depends on the renderer. The public reference listed 1.11.0 during the review. [Schema](https://jsonresume.org/schema) |
| RenderCV | YAML, JSON Schema, Typst themes, and an agent skill. Migrating would require revalidating page count, fonts, and links. [Documentation](https://docs.rendercv.com/) · [Reviewed release v2.8](https://github.com/rendercv/rendercv/releases/tag/v2.8) |
| Reactive Resume | A self-hostable visual editor with JSON import and export and browser-based PDF rendering. It introduces a separate place to edit and synchronize records. [Documentation](https://docs.rxresu.me/) · [Reviewed release v6.1.2](https://github.com/reactive-resume/reactive-resume/releases/tag/v6.1.2) |
| YAMLResume | Git-friendly YAML with a schema, CLI, and LaTeX or Typst rendering. This repository would still need its LinkedIn comparison and website adapters. [Documentation](https://yamlresume.dev/docs) · [Reviewed release v0.20.0](https://github.com/yamlresume/yamlresume/releases/tag/v0.20.0) |

The implementation retains pdfLaTeX, uses jsonschema and pypdf for validation, and exports JSON Resume for interchange. It stores sources, conflicts, permissions, and selection rules in its own model. With dependencies installed, the outputs can build offline. Local AI review is optional. [Architecture](architecture.md)

## Compatibility decisions

- The portable export validates against the vendored JSON Resume v1.2.1 Draft 7 schema. Its SHA-256 is `8911e912ee487954b10cb59da39265c7e62ef7cba5973706d125448adc853969`. Recheck both export contracts when upgrading. [Vendored schema](../schemas/upstream/jsonresume-v1.2.1.json) · [MIT license](../schemas/upstream/LICENSE-jsonresume.md) · [Pinned upstream version](https://github.com/jsonresume/resume-schema/tree/v1.2.1)
- The site uses its own strict Zod contract for `content/resume.json`. Education needs a degree, certificates need dates, and each role needs a highlight. This is why the site and portable JSON exports are separate. The website supplied the data contract and layout reference. [Site schema](https://github.com/Freedom-Jack/my-website/blob/7448aaa0f5b12ba035212145e792e12377b7241f/src/features/resume/schema.ts)
- LinkedIn input comes from the owner's account export or pasted content. The first import used the owner's About and Experience. Parsing, comparison, and draft generation run locally. [LinkedIn export instructions](https://www.linkedin.com/help/linkedin/answer/a1339364/downloading-your-account-data)

## Review criteria

- Architect emphasizes hands-on architecture, evaluation, and production deployment. Engineering Leadership emphasizes cross-functional decisions, customer needs, and business outcomes. Refer to job requirements for emphasis and use career records as evidence. [Anthropic Applied AI Engineer](https://job-boards.greenhouse.io/anthropic/jobs/5057647008) · [Decagon Engineering Manager, Agent Product](https://jobs.ashbyhq.com/decagon/2f64e63b-e825-4fdc-89be-978ae22e4ad4)
- The build checks PDF extraction and reading order. A model can suggest edits for the owner to consider. First-round interviews from comparable applications provide feedback on outcomes. [Greenhouse parsing guidance](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse) · [Verification](verification.md)
