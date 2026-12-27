import { readFileSync, writeFileSync } from "node:fs";
const SK = "~/.claude/skills/anunciante-supremo";
for (const l of readFileSync(SK + "/.env", "utf8").split(/\r?\n/)) { const m = l.match(/^\s*([A-Z_]+)\s*=\s*(.*)\s*$/); if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, ""); }
const A = await import("file:///" + SK + "/scripts/lib/apimart.mjs");
const EST = " Cinematic vertical photograph, mystical and elegant, deep shadows, warm gold and deep violet palette, volumetric light, subtle film grain, ultra detailed, no text, no letters, no logos, no watermark.";
const imgs = {
  "01-ia-cosmos": "A giant luminous eye formed by thousands of golden neural light threads floating in deep space, nebula behind, sense of an intelligence watching and creating images.",
  "02-egipto": "The pyramids of Giza at golden sunrise seen from the desert, soft mist, a lone traveler in light linen clothes walking toward them, epic scale.",
  "03-recorrido": "Inside the Karnak temple in Egypt, giant carved columns, beams of golden sunlight cutting through dust, a small human figure walking between the columns.",
  "04-iniciacion": "Inside a dark ancient stone chamber within a pyramid, a single vertical beam of golden light falls from above onto a person in white robes sitting in meditation, faint sacred geometry glowing in the air.",
  "05-ya-esta-hecho": "Two open hands raised toward the sky receiving a stream of golden light particles, dark background, feeling of manifestation and gratitude.",
  "06-conciencia": "Silhouette of a person meditating in lotus position, a glowing third eye and a soft violet aura expanding into a cosmos full of stars, spiritual awakening and consciousness.",
  "07-piramides-noche": "The pyramids of Giza at night under a dense Milky Way, a thin beam of white light rising from the apex of the great pyramid into the stars.",
};
const reg = [];
await Promise.all(Object.entries(imgs).map(async ([k, p]) => {
  const t = Date.now();
  try {
    const r = await A.generarImagen({ prompt: p + EST, size: "1024x1536" });
    const b = Buffer.from(await (await fetch(r.url)).arrayBuffer()); writeFileSync(k + ".png", b);
    reg.push({ k, cost: r.cost, s: (Date.now() - t) / 1000 }); console.log("ok", k, r.cost);
  } catch (e) { console.log("FALLO", k, e.message.slice(0, 200)); reg.push({ k, error: e.message.slice(0, 200) }); }
}));
const t = Date.now();
try {
  const m = await A.generarMusica({ prompt: "Mystical ambient cinematic instrumental, deep warm pads, soft ethereal choir, subtle tribal hand drums, middle eastern oud touches, slow build, meditative but modern, 75 bpm" });
  for (let i = 0; i < m.urls.length; i++) writeFileSync(`musica-${i + 1}.mp3`, Buffer.from(await (await fetch(m.urls[i])).arrayBuffer()));
  reg.push({ k: "musica", cost: m.cost, s: (Date.now() - t) / 1000, dur: m.duraciones }); console.log("ok musica", m.cost, m.duraciones);
} catch (e) { console.log("FALLO musica", e.message.slice(0, 200)); }
writeFileSync("costos.json", JSON.stringify(reg, null, 1));
