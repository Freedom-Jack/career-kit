// Use the existing website's installed packages and read its actual data consumer.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { resolve } from "node:path";

const [siteDirectory, jsonFile] = process.argv.slice(2);
if (!siteDirectory || !jsonFile) {
  throw new Error("Pass the existing site checkout and the generated website/content/resume.json");
}
const site = resolve(siteDirectory);
const generated = resolve(jsonFile);
const { build } = createRequire(resolve(site, "package.json"))("esbuild");
const result = await build({
  absWorkingDir: site,
  entryPoints: ["src/features/resume/resume.ts"],
  tsconfig: "tsconfig.json",
  bundle: true,
  format: "esm",
  platform: "node",
  write: false,
  plugins: [{
    name: "review-generated-resume",
    setup(builder) {
      builder.onResolve({ filter: /(?:^|\/)resume\.json$/ }, (args) => {
        if (args.path === "@content/resume.json" ||
            resolve(args.resolveDir, args.path) === resolve(site, "content/resume.json")) {
          return { path: generated };
        }
      });
    },
  }],
});
const moduleUrl = "data:text/javascript;base64," + Buffer.from(result.outputFiles[0].contents).toString("base64");
const { resume, publicResume } = await import(moduleUrl).catch((failure) => {
  // A stack trace from a data URL would print the entire bundled website and profile.
  throw new Error("Website could not consume the career feed: " + failure.message);
});
const input = JSON.parse(await readFile(generated, "utf8"));
assert.deepEqual(resume, input);
const output = publicResume([]);
assert.equal(output.basics.name, input.basics.name);
assert.deepEqual(output.work.map((w) => w.position), input.work.map((w) => w.position));
assert.ok(output.work.every((w) => w.highlights.length));
console.log("Existing website schema and publicResume() accepted %d roles, %d education entries and %d skill groups.",
  output.work.length, output.education.length, output.skills.length);
