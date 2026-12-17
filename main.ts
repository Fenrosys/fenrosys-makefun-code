import { readFileSync, readdirSync, mkdirSync, writeFileSync, existsSync } from "node:fs";
function flatten(obj: any, prefix: string, out: Map<string,string>) {
  for (const k of Object.keys(obj)) {
    const key = prefix ? prefix + "." + k : k;
    const v = obj[k];
    if (v !== null && typeof v === "object" && !Array.isArray(v)) flatten(v, key, out);
    else if (v === null || v === undefined) out.set(key, "");
    else if (Array.isArray(v)) out.set(key, JSON.stringify(v));
    else out.set(key, String(v));
  }
}
function esc(s: string): string {
  return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}
function solve(text: string): string {
  const data = JSON.parse(text || "[]");
  const rows: Map<string,string>[] = [];
  const cols = new Set<string>();
  for (const item of data) {
    const m = new Map<string,string>();
    if (item !== null && typeof item === "object" && !Array.isArray(item)) flatten(item, "", m);
    for (const k of m.keys()) cols.add(k);
    rows.push(m);
  }
  const header = [...cols].sort(); // lexicographic, UTF-16 code units
  const lines = [header.map(esc).join(",")];
  for (const m of rows) lines.push(header.map(h => esc(m.get(h) ?? "")).join(","));
  return lines.join("\n") + "\n";
}
if (existsSync("/input")) {
  const fs = readdirSync("/input").filter(f => f.endsWith(".in")).sort();
  if (fs.length) {
    mkdirSync("/output", { recursive: true });
    for (const f of fs) writeFileSync("/output/" + f.slice(0,-3) + ".out", solve(readFileSync("/input/"+f, "utf8")));
  } else process.stdout.write(solve(readFileSync(0, "utf8")));
} else process.stdout.write(solve(readFileSync(0, "utf8")));
