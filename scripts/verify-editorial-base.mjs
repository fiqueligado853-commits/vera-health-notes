import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const protectedFiles = [
  "astro.config.mjs",
  ".github/workflows/verify.yml",
  "scripts/editorial-production-gate.mjs",
  "scripts/editorial-production-gate.test.mjs",
  "scripts/editorial-gate-integration.mjs",
  "scripts/editorial-preflight.mjs",
  "scripts/verify-editorial-base.mjs",
];

const normalize = value => value.replaceAll("\r\n", "\n");

export function verifyEditorialBase(root, reference) {
  const git = (...args) => execFileSync("git", args, { cwd: root, encoding: "utf8",
    stdio: ["ignore", "pipe", "pipe"] });
  let commit;
  try {
    commit = git("rev-parse", "--verify", "--end-of-options", reference + "^{commit}").trim();
  } catch {
    throw new Error("Cannot resolve the trusted editorial baseline " + reference);
  }
  for (const path of protectedFiles) {
    let expected;
    let actual;
    try {
      expected = git("show", commit + ":" + path);
      actual = readFileSync(resolve(root, path), "utf8");
    } catch {
      throw new Error("Editorial controls missing in the checkout or trusted baseline: " + path);
    }
    if (normalize(expected) !== normalize(actual)) {
      throw new Error("Editorial controls differ from trusted baseline " + commit + ": " + path);
    }
  }
  return commit;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const commit = verifyEditorialBase(process.cwd(), process.argv[2] ?? "origin/main");
  console.log("Editorial controls match trusted baseline " + commit);
}
