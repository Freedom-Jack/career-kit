# Career Toolkit

> Career materials, as code.

A version-controlled home for my professional materials and the workflows that keep them up to date. What started as an automated résumé build can grow into a toolkit for creating, maintaining, and publishing career content.

## How it works

Edit `resume_ats.tex` on `main`. GitHub Actions generates both PDFs from that source and publishes them on `resume-pdf`, so builds leave `main` alone.

- [Regular résumé PDF](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume.pdf) with clickable links.
- [Static résumé PDF](https://github.com/Freedom-Jack/career-kit/blob/resume-pdf/QijinXu_Resume_Static.pdf) with contact details as plain text and no embedded links.

To build both locally, run `latexmk -pdf resume_ats.tex resume_ats_static.tex`. The static `.tex` file selects the link-free mode and reads the regular source. Git ignores both generated PDFs and their auxiliary files on `main`.

## Where it could go

- **Tailored applications** — Role-specific résumés and reusable cover-letter templates.
- **Structured career data** — A shared source for résumés, bios, and portfolio content.
- **Publishing tools** — More document formats, versioned releases, and automated checks.
- **Career resources** — Selected interview-preparation materials and project highlights.

---

*Write once. Reuse everywhere. Automate the repetitive parts.*
