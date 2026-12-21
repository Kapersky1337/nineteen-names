declare const LEDGERS: {
  positions: string[];
  faces: Record<string, number[]>;
  routes: number[][];
};
const { positions, faces, routes } = LEDGERS;
const descriptions = [
  "The 2020 proposal fits the selected entries on all 14 faces. It skips 41 labels. Try “Reshuffle” to see a completely different set of neighbors.",
  "All 14 sequences still fit in the same directions. Every single neighbor has changed. The tradeoff is a longer trip between entries.",
  "On HT 122a, include the entry the authors numbered 16. The best circle now needs 70 skips, with a different order near the end.",
  "Allow the direction to change on each face. The best circle takes 33 skips, but breaks the link between the two sides of HT 85. Try HT 85b.",
];
function element<T extends HTMLElement | SVGSVGElement = HTMLElement>(id: string): T {
  const node = document.getElementById(id);
  if (!node) throw new Error("Missing control " + id);
  return node as T;
}
const dial = element<SVGSVGElement>("dial");
const select = element<HTMLSelectElement>("face");
const keys = Object.keys(faces);
const buttons = [...document.querySelectorAll<HTMLButtonElement>("button[data-set]")];
const params = new URLSearchParams(location.search);
const initial = Number(params.get("set"));
let mode = Number.isInteger(initial) && initial >= 0 && initial < routes.length ? initial : 0;
function readable(id: string) {
  return id.replace("HT", "HT ").replace("PH31a", "PH (?) 31a");
}
for (const id of keys) select.add(new Option(readable(id), id));
select.value = keys.find((k) => k === params.get("face")) ?? (mode === 3 ? "HT85b" : "HT122a");
const size = 19;
const angle = (at: number) => (2 * Math.PI * at) / size - Math.PI / 2;
const point = (at: number, r: number) =>
  [270 + r * Math.cos(angle(at)), 263 + r * Math.sin(angle(at))].map((v) => +v.toFixed(3));
const joined = (at: number, r: number) => point(at, r).join(" ");
const accent = "#ffbc86",
  off = "#aec5bd",
  deep = "#122e2d";
function trace(id: string, view = mode, ring = routes[view], forceReverse = false) {
  const row = view === 2 && id === "HT122a" ? [3, 4, 6, 13, 16, 14, 15, 19, 1] : faces[id];
  const indices = row.map((n) => ring.indexOf(n));
  const direction = ["HT13", "HT10a", "HT6b"].includes(id) ? -1 : 1;
  const moves = (d: number) =>
    indices.slice(1).map((to, j) => ((to - indices[j]) * d + size) % size);
  const sum = (v: number[]) => v.reduce((x, y) => x + y, 0);
  const backward = forceReverse || (view === 3 ? sum(moves(-1)) < sum(moves(1)) : direction < 0);
  const steps = moves(backward ? -1 : 1);
  const loop = row[0] === row.at(-1);
  const skipped = loop ? 0 : sum(steps) - steps.length;
  return { ring, row, indices, steps, backward, loop, skipped };
}
function draw() {
  const id = select.value;
  const { ring, row, indices, steps, backward, loop, skipped } = trace(id);
  const sign = backward ? -1 : 1;
  const total = keys.reduce((a, k) => a + trace(k).skipped, 0);
  const parts = [
    '<title id="dialTitle">' +
      readable(id) +
      " on a circle in the order " +
      ring.join(", ") +
      ". Reading " +
      row.join(", ") +
      ".</title>",
    '<circle cx="270" cy="263" r="204" fill="none" stroke="#436360"/>',
    '<circle cx="270" cy="263" r="145" fill="none" stroke="#355451" stroke-dasharray="1 6"/>',
  ];
  for (let i = 0; i < size * 6; i++) {
    const t = i / 6;
    parts.push(
      '<path d="M' +
        joined(t, 238) +
        "L" +
        joined(t, i % 6 === 0 ? 251 : 242) +
        '" stroke="' +
        (i % 6 === 0 ? "#78938d" : "#4b6b68") +
        '"/>',
    );
  }
  for (const [j, delta] of steps.entries()) {
    const at = indices[j];
    const r = 204;
    const end = at + sign * (delta - 0.34);
    const start = at + sign * 0.33;
    const arc = delta > 0.68 + size / 2 ? 1 : 0;
    const sweep = backward ? 0 : 1;
    parts.push(
      '<path d="M' +
        joined(start, r) +
        " A204 204 0 " +
        arc +
        " " +
        sweep +
        " " +
        joined(end, r) +
        '" stroke="' +
        accent +
        '" fill="none" stroke-width="3.4"/>',
    );
    const tip = at + sign * (delta - 0.29);
    parts.push(
      '<path d="M' +
        joined(tip, r) +
        " L" +
        joined(tip - sign * 0.15, r - 5) +
        " L" +
        joined(tip - sign * 0.15, r + 5) +
        'Z" fill="' +
        accent +
        '"/>',
    );
  }
  for (const [i, label] of ring.entries()) {
    const on = row.includes(label),
      first = row[0] === label;
    const [x, y] = point(i, 204);
    parts.push(
      '<g transform="translate(' +
        x +
        " " +
        y +
        ')"><title>' +
        label +
        " · " +
        positions[label - 1] +
        "</title>",
    );
    if (first)
      parts.push('<circle r="24" stroke="' + accent + '" fill="none" stroke-width="1.5"/>');
    parts.push(
      '<circle r="19.5" fill="' +
        (on ? accent : deep) +
        '" stroke="' +
        (on ? accent : "#6f8882") +
        '"/><text text-anchor="middle" y="6.2" font-weight="' +
        (on ? 650 : 450) +
        '" font-size="18" fill="' +
        (on ? deep : off) +
        '">' +
        label +
        "</text></g>",
    );
  }
  const center = (y: number, label: string, font: number, fill: string, family: string) =>
    '<text x="270" y="' +
    y +
    '" text-anchor="middle" font-family="' +
    family +
    '" font-size="' +
    font +
    '" fill="' +
    fill +
    '">' +
    label +
    "</text>";
  parts.push(
    center(209, loop ? "RETURN TO START" : "THIS FACE", 14, off, "Mono"),
    center(303, loop ? "↻" : String(skipped), 111, "#fff3de", "Deck"),
    center(337, loop ? "not scored" : skipped === 1 ? "skip" : "skips", 19, accent, "DM"),
  );
  dial.innerHTML = parts.join("");
  element("direction").textContent =
    (backward ? "↺ Reverse" : "↻ Forward") + " · " + total + " total skips";
  element("plate").textContent = readable(id);
  element("sequence").textContent = row.join(" → ");
  element("names").textContent = row.map((n) => positions[n - 1]).join("  ·  ");
  element("scenario").textContent = descriptions[mode];
  buttons.forEach((b, i) => b.setAttribute("aria-pressed", String(i === mode)));
  if (location.protocol === "http:" || location.protocol === "https:") {
    history.replaceState(null, "", "?set=" + mode + "&face=" + id + location.hash);
  }
}
buttons.forEach((btn, index) =>
  btn.addEventListener("click", () => {
    mode = index;
    if (index === 2) select.value = "HT122a";
    if (index === 3) select.value = "HT85b";
    draw();
  }),
);
select.addEventListener("change", draw);
element("next").addEventListener("click", () => {
  select.selectedIndex = (select.selectedIndex + 1) % keys.length;
  draw();
});
draw();

const lock = element<HTMLInputElement>("lock");
let flip = true;
function showSwap() {
  const ring = [...routes[0]];
  if (flip) [ring[17], ring[18]] = [ring[18], ring[17]];
  const entries = keys.map((id) => ({
    id,
    paper: trace(id, 0).skipped,
    chosen: trace(id, 0, ring, id === "HT49a" && flip && !lock.checked).skipped,
  }));
  const shown = ["HT9a", "PH31a", "HT49a"];
  const rest = entries.filter((x) => !shown.includes(x.id)).reduce((s, x) => s + x.chosen, 0);
  const cost = entries.reduce((s, x) => s + x.chosen, 0);
  const rows = entries
    .filter((x) => shown.includes(x.id))
    .sort((a, b) => shown.indexOf(a.id) - shown.indexOf(b.id));
  rows.push({ id: "Other faces", paper: rest, chosen: rest });
  element("checks").innerHTML = rows
    .map(
      (r) =>
        '<tr><th scope="row" class="py-3 font-normal">' +
        readable(r.id) +
        '</th><td class="text-right">' +
        r.paper +
        '</td><td class="text-right font-medium">' +
        r.chosen +
        "</td></tr>",
    )
    .join("");
  element("normal").setAttribute("aria-pressed", String(!flip));
  element("swapped").setAttribute("aria-pressed", String(flip));
  element("swap-cost").textContent = String(cost);
  element("swap-result").textContent = !flip
    ? "Both columns follow the published order."
    : lock.checked
      ? "Going forward from 18 to 19 now means passing every other label."
      : "A tie. HT 49a can go in reverse, so 18 and 19 remain one step apart.";
}
element("normal").onclick = () => {
  flip = false;
  showSwap();
};
element("swapped").onclick = () => {
  flip = true;
  showSwap();
};
lock.onchange = showSwap;
showSwap();

const weight = element<HTMLInputElement>("weight");
weight.oninput = () => {
  const units = weight.valueAsNumber;
  const margin = units - 17;
  element("fraction").textContent = units + " / 18";
  element("rival").textContent = String(111 + margin);
  weight.setAttribute("aria-valuetext", units + " eighteenths");
  element("winner").textContent =
    margin === 0
      ? "Both circles tie at 111 skips. No other circle scores as low."
      : margin > 0
        ? "The published circle wins by one. Move the slider one step to the left."
        : "The rival saves " + (margin === -1 ? "one skip" : "two skips") + " compared with the published circle.";
};
