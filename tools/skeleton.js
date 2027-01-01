// Prints the STRUCTURE of a JSON file: keys and value types, no values. Clean-room structure checks only.
"use strict";
const fs = require("node:fs");
function shape(v, d) {
  if (Array.isArray(v)) {
    const seen = {}; v.forEach(function (x) { seen[shape(x, d + 1)] = 1; });
    const k = Object.keys(seen);
    return "[" + k.slice(0, 12).join(" | ") + (k.length > 12 ? " | ..." : "") + "]";
  }
  if (v && typeof v === "object") {
    const keys = Object.keys(v);
    // a map of user-chosen names (templates, unit map keys): collapse to <name>
    if (d === 1 && keys.length > 8) {
      const seen = {}; keys.forEach(function (k) { seen[shape(v[k], d + 1)] = 1; });
      return "{<name>: " + Object.keys(seen).slice(0, 12).join(" | ") + "}";
    }
    keys.sort(function (a, b) { return a.localeCompare(b); });
    return "{" + keys.map(function (k) { return k + ": " + shape(v[k], d + 1); }).join(", ") + "}";
  }
  return typeof v;
}
process.argv.slice(2).forEach(function (f) { console.log(f.split(/[\\/]/).slice(-3).join("/") + "\n  " + shape(JSON.parse(fs.readFileSync(f, "utf8")), 0)); });
