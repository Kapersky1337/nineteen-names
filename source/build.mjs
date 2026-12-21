import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { buildSync } from "esbuild";
const b64 = (f) => readFileSync(f).toString("base64");
const fonts = [
  ["DM", "@fontsource-variable/dm-sans/files/dm-sans-latin-wght-normal", "100 900"],
  ["Deck", "@fontsource/instrument-serif/files/instrument-serif-latin-400-normal", "400"],
  [
    "Deck",
    "@fontsource/instrument-serif/files/instrument-serif-latin-400-italic",
    "400",
    "italic",
  ],
  ["Mono", "@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal", "400"],
]
  .map(
    ([name, f, w, s]) =>
      "@font-face{font-family:" +
      name +
      ";font-weight:" +
      w +
      ";font-style:" +
      (s || "normal") +
      ";font-display:swap;src:url(data:font/woff2;base64," +
      b64("node_modules/" + f + ".woff2") +
      ') format("woff2")}',
  )
  .join("\n");
execFileSync(
  "node_modules/.bin/tsc",
  [
    "--noEmit",
    "--strict",
    "--target",
    "ES2022",
    "--module",
    "ESNext",
    "--moduleResolution",
    "bundler",
    "--skipLibCheck",
    "ring.ts",
  ],
  { stdio: "inherit" },
);
const styles = execFileSync("node_modules/.bin/tailwindcss", ["-i", "-", "--minify"], {
  input:
    '@import "tailwindcss" source(none); @source "./page.html"; @source "./ring.ts"; @layer components { .line { @apply flex items-center justify-between gap-4 py-4; } .line strong { @apply font-mono text-lg font-normal text-[#8d3112]; } .choice { @apply min-h-12 cursor-pointer rounded border border-[#948d7e] px-1 text-[14px] font-semibold hover:bg-[#e8e3d9] aria-pressed:border-[#122e2d] aria-pressed:bg-[#122e2d] aria-pressed:text-white active:scale-[.97] motion-safe:transition-[background-color,scale,color] motion-safe:duration-150; } .link { @apply inline-block underline underline-offset-4 hover:decoration-2; } } @theme { --font-sans: "DM",sans-serif; --font-serif: "Deck",Georgia,serif; --font-mono:"Mono",monospace; }',
  encoding: "utf8",
});
const notices = [
  "@fontsource-variable/dm-sans",
  "@fontsource/instrument-serif",
  "@fontsource/ibm-plex-mono",
]
  .map((name) => name + "\n" + readFileSync("node_modules/" + name + "/LICENSE", "utf8"))
  .join("\n");
const data = JSON.parse(readFileSync("../study/results.json", "utf8"));
const costs = JSON.parse(readFileSync("../study/locality.json", "utf8"));
const letters = {
  positions: data.positions,
  faces: data.faces,
  routes: [
    costs.all.optimum[1],
    data.scenarios.fixed_directions.alternative,
    costs.with16.optimum[1],
    JSON.parse(readFileSync("../study/replication/result.json")).inferred_all.all_pairs
      .minima_first_32[0],
  ],
};
const js = buildSync({
  entryPoints: ["ring.ts"],
  bundle: true,
  write: false,
  minify: true,
  target: "es2022",
  define: { LEDGERS: JSON.stringify(letters) },
}).outputFiles[0].text;
writeFileSync(
  "../index.html",
  readFileSync("page.html", "utf8")
    .replace("/*THEME*/", () => fonts + "/*!\n" + notices + "*/\n" + styles)
    .replace("/*SCRIPT*/", () => js),
);
