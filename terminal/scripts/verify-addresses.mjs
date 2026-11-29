// Cross-checks bell's token and Chainlink feed addresses against Base's official Tokenized Stocks API.
// Read-only, no API key. Usage: node scripts/verify-addresses.mjs
import { readFileSync } from "node:fs";

const src = readFileSync(new URL("../src/lib/config.ts", import.meta.url), "utf8");
const ours = [...src.matchAll(/symbol: "(\w+)",[^}]*?token: "(0x[0-9a-fA-F]{40})", feed: "(0x[0-9a-fA-F]{40})"/g)].map((m) => ({ symbol: m[1], token: m[2].toLowerCase(), feed: m[3].toLowerCase() }));
const base = "https://api.coinbase.com/v1/tokenized-stocks";

const feeds = new Map(((await (await fetch(`${base}/nav-feeds?page_size=500`)).json()).nav_feeds ?? []).map((f) => [f.contract_address.toLowerCase(), f.nav_feed_address.toLowerCase()]));
const tokens = new Map();
for (let tok = ""; ; ) {
  const j = await (await fetch(`${base}?page_size=500${tok ? `&page_token=${tok}` : ""}`)).json();
  for (const t of j.tokens ?? []) tokens.set(t.contract_address.toLowerCase(), t);
  if (!j.next_page_token) break;
  tok = j.next_page_token;
}

let bad = 0;
for (const o of ours) {
  const t = tokens.get(o.token);
  const officialFeed = feeds.get(o.token);
  const issues = [];
  if (!t) issues.push("token not in official list");
  else if (t.symbol !== o.symbol) issues.push(`symbol differs (official ${t.symbol})`);
  if (!officialFeed) issues.push("no official NAV feed listed");
  else if (officialFeed !== o.feed) issues.push(`feed differs (official ${officialFeed})`);
  const note = t ? `multiplier ${t.multiplier}${t.paused_features?.length ? `, paused: ${t.paused_features.join(",")}` : ""}` : "";
  console.log(`${issues.length ? "✗" : "✓"} ${o.symbol.padEnd(7)} ${issues.length ? issues.join("; ") : note}`);
  bad += issues.length ? 1 : 0;
}
console.log(bad ? `\n${bad} mismatch(es)` : `\nAll ${ours.length} token and feed addresses match Base's official list.`);
process.exit(bad ? 1 : 0);
