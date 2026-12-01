import { readFileSync, writeFileSync } from "node:fs";
const SK = "~/.claude/skills/anunciante-supremo";
for (const l of readFileSync(SK + "/.env", "utf8").split(/\r?\n/)) { const m = l.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, ""); }
const A = await import("file:///" + SK + "/scripts/lib/apimart.mjs");
const BN = " Black and white stippling illustration, pointillism engraving made of thousands of tiny white dots on a pure black background, high contrast, mystical and spiritual, subtle film grain, vertical composition with empty space in the middle third, no text, no letters, no logos.";
const SEPIA = " Stippling illustration, pointillism engraving made of thousands of tiny dark dots on warm cream paper, sepia tones, high contrast, mystical, vertical composition, no text, no letters, no logos.";
const imgs = {
  "a-mente": "Side profile of a human head made of dots, rays of light emanating from the forehead into the darkness, a small galaxy inside the mind." + BN,
  "b-manos-orbe": "Two open hands cupping a radiant orb of white light, sparks and light rays bursting outward." + BN,
  "c-piramides-sol": "The three pyramids of Giza in rolling sand dunes under a huge stippled sun disc in the sky, minimal and monumental." + SEPIA,
  "d-templo": "A long ancient Egyptian temple corridor with giant carved columns, a bright light at the far end, a tiny human silhouette walking toward it." + BN,
  "e-iniciacion": "A hooded monk sitting in meditation with hands in prayer, a black eclipse with a thin halo above the head, a small glowing white orb at the bottom." + BN,
  "f-ascenso": "A human silhouette floating upward with one arm reaching toward an explosion of white light from above, surrounded by clouds of dots." + BN,
  "g-conciencia": "A meditating person seen from the front with a glowing third eye on the forehead, concentric rings of light expanding around the head." + BN,
  "h-piramides-noche": "The great pyramid of Giza at night under a dense field of stars, a thin vertical beam of light rising from its apex." + BN,
};
const reg = [];
await Promise.all(Object.entries(imgs).map(async ([k, p]) => {
  try { const r = await A.generarImagen({ prompt: p, size: "1024x1536" });
    writeFileSync(k + ".png", Buffer.from(await (await fetch(r.url)).arrayBuffer())); reg.push({ k, cost: r.cost }); console.log("ok", k, r.cost);
  } catch (e) { console.log("FALLO", k, e.message.slice(0, 200)); }
}));
writeFileSync("costos.json", JSON.stringify(reg));
