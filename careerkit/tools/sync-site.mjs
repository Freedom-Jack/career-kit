// Website prebuild, run from the root of the existing Next.js project using Node 24.
import { randomUUID } from "node:crypto";
import { readFile, rename, rm, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const feed = process.env.CAREER_RESUME_URL ??
  "https://raw.githubusercontent.com/Freedom-Jack/career-kit/resume-pdf/website/resume.json";
const { resumeSchema } = await import(pathToFileURL(resolve("src/features/resume/schema.ts")).href);
const response = await fetch(feed, { signal: AbortSignal.timeout(20000) });
if (!response.ok) throw new Error("Career feed returned HTTP " + response.status);
const resume = resumeSchema.parse(await response.json());
const target = resolve("content/resume.json");
const json = JSON.stringify(resume, null, 2) + "\n";
const existing = await readFile(target, "utf8").catch((error) => {
  if (error.code !== "ENOENT") throw error;
  return null;
});
if (json !== existing) {
  const temporary = target + "." + randomUUID() + ".tmp";
  try {
    await writeFile(temporary, json, { encoding: "utf8", flag: "wx" });
    await rename(temporary, target);
  } finally {
    await rm(temporary, { force: true });
  }
}
console.log("Validated the career feed for the website.");
