import js from "@eslint/js";
import esX from "eslint-plugin-es-x";
import globals from "globals";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  // ESLint doesn't read .gitignore. These hold the opponents' files and the game's own, and a
  // report would quote them: see docs/originality.md.
  globalIgnores(["tools/local/", "work/"]),
  {
    files: ["**/*.js"],
    plugins: { js },
    extends: ["js/recommended"],
    rules: {
      curly: ["error", "all"],
      "no-unused-vars": ["error", { caughtErrors: "none" }],
    },
  },
  {
    // The mod's scripts run in PA's CEF (Chromium 150), which has all of ES2026. es-x has no
    // restrict-to-es2026. restrict-to-es2025 gains each edition that es-x adds after it, and
    // esnext holds the rest, so ES2026 is switched back on.
    files: ["ui/**/*.js"],
    languageOptions: {
      ecmaVersion: 2026,
      parserOptions: { ecmaFeatures: { impliedStrict: true } },
      sourceType: "script",
      globals: {
        ...globals.browser,
        ...globals.jquery,
        _: "readonly",
        api: "readonly",
        ko: "readonly",
        loc: "readonly",
        model: "readonly",
      },
    },
    plugins: { "es-x": esX },
    rules: {
      ...esX.configs["flat/restrict-to-es2025"].rules,
      ...esX.configs["flat/restrict-to-es2025-intl-api"].rules,
      ...esX.configs["flat/no-new-in-esnext"].rules,
      ...esX.configs["flat/no-new-in-esnext-intl-api"].rules,
      ...Object.fromEntries(
        Object.keys({
          ...esX.configs["flat/no-new-in-es2026"].rules,
          ...esX.configs["flat/no-new-in-es2026-intl-api"].rules,
        }).map((rule) => [rule, "off"])
      ),
      // Scene scripts run in sloppy mode, where a function declared in a block also replaces the
      // enclosing function's variable of that name. ESLint parses them as strict, so it can't see that.
      "es-x/no-block-scoped-functions": "error",
      // Every script in a scene shares one global scope, and a name that two of them declare with
      // let, const, or class is a SyntaxError: the second script never runs.
      "no-restricted-syntax": [
        "error",
        {
          selector: "Program > VariableDeclaration[kind!='var']",
          message: "Scene scripts share one global scope: declare it inside a function.",
        },
        {
          selector: "Program > ClassDeclaration",
          message: "Scene scripts share one global scope: declare the class inside a function.",
        },
      ],
    },
  },
  {
    files: ["tools/*.js"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "commonjs",
      globals: globals.node,
    },
  },
  {
    // The game server's own script engine runs these, not CEF. The stock server scripts use
    // nothing past ES5, so that's all it's known to parse.
    files: ["tools/server-script/**/*.js"],
    languageOptions: {
      ecmaVersion: 5,
      sourceType: "commonjs",
      globals: {
        clearInterval: "readonly",
        clearTimeout: "readonly",
        file: "readonly",
        server: "readonly",
        setInterval: "readonly",
        setTimeout: "readonly",
        sim: "readonly",
      },
    },
  },
]);
