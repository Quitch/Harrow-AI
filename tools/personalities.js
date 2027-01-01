// Loads the opponents' personality objects by running the scripts that define them. Never prints them.
"use strict";
const fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const MEDIA = process.env.PA_MEDIA || String.raw`C:\Program Files (x86)\Steam\steamapps\common\Planetary Annihilation Titans\media`;
const LODASH = path.join(MEDIA, "server-script", "thirdparty", "lodash.js");
exports.load = function (quellerNewGame) {
  const _ = require(LODASH);
  const box = { _: _, api: { content: { usingTitans: function () { return true; } } }, console: { log: function () {}, error: console.error }, loc: function (s) { return s; } };
  box.window = box; vm.createContext(box);
  let src = fs.readFileSync(path.join(MEDIA, "ui", "main", "game", "new_game", "js", "ai.js"), "utf8");
  vm.runInContext("var exportsAMD; function define(a, f) { exportsAMD = (typeof a === 'function' ? a : f); } var ko = { observable: function (v) { var f = function (n) { if (arguments.length) v = n; return v; }; f.valueHasMutated = function () {}; return f; } };", box);
  vm.runInContext(src, box);
  const got = vm.runInContext("(typeof ai_types === 'function') ? ai_types() : (exportsAMD ? exportsAMD({}) : null)", box);
  if (!got) { throw new Error("could not read ai.js"); }
  if (quellerNewGame) {
    box.model = { aiPersonalities: vm.runInContext("ko.observable", box)(got) };
    box.model.aiPersonalities.valueHasMutated = function () {}; box.model.localChatMessage = function () {};
    vm.runInContext(fs.readFileSync(quellerNewGame, "utf8"), box);
    return box.model.aiPersonalities();
  }
  return got;
};
if (require.main === module) {
  const p = exports.load(process.argv[2]);
  if (process.argv[3]) { const o = {}; Object.keys(p).forEach(function (k) { o[k] = { name: k, ...p[k] }; }); fs.writeFileSync(process.argv[3], JSON.stringify(o)); process.exit(0); }
  console.log(Object.keys(p).map(function (k) { return k + " ai_path=" + p[k].ai_path + " fields=" + Object.keys(p[k]).length; }).join("\n"));
}
