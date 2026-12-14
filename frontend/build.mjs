// Bundle the card (Lit included) into the integration folder.
import { build } from "esbuild";

await build({
  entryPoints: ["src/jgs524pe-card.ts"],
  outfile: "../custom_components/jgs524pe/www/jgs524pe-card.js",
  bundle: true,
  format: "esm",
  target: "es2022",
  minify: true,
  legalComments: "none",
  logLevel: "info",
});
