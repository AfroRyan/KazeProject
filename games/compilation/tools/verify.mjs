#!/usr/bin/env node
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const repo = join(root, "../..");

const required = [
  "index.html",
  "js/lg-physics.js",
  "js/lg-physics-harness.js",
  "js/victors-play.js",
  "css/shell.css",
  "assets/dmd/ultimate-victors-dog-dmd.png",
  "assets/credits/ultimate-victors-dog-credits-crop.png",
  "assets/physics/victor_FLIP_pivots.json",
  "data/lg-physics-notes.json",
  "assets/audio/btm_table_jj.ogg",
  "assets/audio/btm_table_bb.ogg",
  "assets/audio/btm_table_wz.ogg",
  "assets/audio/sp2_table_ss.ogg",
  "assets/audio/sp2_table_se.ogg",
  "assets/audio/sp2_table_st.ogg",
  "assets/audio/lg_table_glad.ogg",
  "assets/audio/lg_table_rose.ogg",
  "assets/audio/lg_table_drago.ogg",
  "assets/audio/lg_table_war.ogg",
  "assets/audio/credits_lg.ogg",
  "assets/audio/necro_arkham.ogg",
  "assets/audio/necro_bloody.ogg",
  "assets/audio/necro_dreamlands.ogg",
  "assets/audio/credits_necro.ogg",
  "assets/fmv/lg_opening.webm",
  "assets/fmv/necro_realms_1.webm",
  "assets/fmv/necro_realms_2.webm",
  "assets/fmv/necro_outro.webm",
  "assets/audio/playlist_rip_catalog.json",
  "assets/audio/credits_btm.ogg",
  "assets/audio/credits_sp2.ogg",
  "assets/audio/necro_clip_dark_knowledge.ogg",
  "assets/fmv/btm_ending.webm",
  "assets/fmv/sp2_ending.webm"
];

let fails = 0;
for (const r of required) {
  if (!existsSync(join(root, r))) {
    console.error("missing", r);
    fails++;
  }
}

const harness = spawnSync("make", ["-C", join(repo, "games/last-gladiators/harness"), "run"], {
  encoding: "utf8"
});
if (harness.status !== 0) {
  console.error(harness.stdout, harness.stderr);
  fails++;
} else {
  console.log(harness.stdout.trim());
}

const smoke = spawnSync("node", [join(root, "tools/smoke-lg-harness.mjs")], { encoding: "utf8" });
process.stdout.write(smoke.stdout);
process.stderr.write(smoke.stderr || "");
if (smoke.status !== 0) fails++;

const playSrc = await import("node:fs").then((fs) =>
  fs.readFileSync(join(root, "js/victors-play.js"), "utf8")
);
if (!playSrc.includes("Viber Coder: Ryan Fisher")) {
  console.error("credits caption drifted");
  fails++;
}
if (!playSrc.includes("assets/audio/necro_clip_dark_knowledge.ogg")) {
  console.error("dark knowledge slot unwired");
  fails++;
}

if (fails) {
  console.log("VERIFY FAIL");
  process.exit(1);
}
console.log("VERIFY OK");
