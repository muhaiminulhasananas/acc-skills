---
name: vite-patterns
description: "Vite configuration and build patterns: config structure, plugins, HMR, environment variables and their security boundary, dev-server proxy, dependency pre-bundling, code splitting, library mode, and SSR externals. Use when working with vite.config files or debugging Vite dev/build behavior."
---

# Vite Patterns

Vite's dev server (native ESM, esbuild pre-bundling) and its production build (Rollup) are different systems sharing a config. Most Vite confusion comes from expecting one to behave like the other. Keep that split in mind and the patterns below fall into place.

## Config structure

```ts
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  return {
    plugins: [react()],
    server: { port: 5173, proxy: { "/api": "http://localhost:8080" } },
    build: { sourcemap: mode !== "production" },
  };
});
```

Use the function form when config depends on mode/command. Keep config declarative; heavy logic belongs in plugins or scripts. Resolve path aliases in both Vite (`resolve.alias`) and TypeScript (`paths`) — one without the other gives "works in editor, fails in build" or the reverse.

## Environment variables: the security boundary

Only `VITE_`-prefixed variables are exposed to client code via `import.meta.env`, and they are **embedded in the shipped bundle** — public by definition. API keys, secrets, and tokens never get the prefix. Server-side config code can read unprefixed vars via `loadEnv`/process env, but anything imported into client code must be treated as published. Audit with a grep of the build output for a known secret value if there's any doubt.

`.env.local` for machine-specific values (gitignored), `.env.production` etc. for mode-specific. Document required variables in `.env.example` with dummy values.

## Dev server proxy

Proxy API calls in dev to avoid CORS and mimic production routing:

```ts
server: {
  proxy: {
    "/api": { target: "http://localhost:8080", changeOrigin: true },
    "/ws": { target: "ws://localhost:8080", ws: true },
  },
}
```

Remember the proxy exists only in dev (and `vite preview` if configured under `preview`). Production needs the real reverse proxy/CDN rules; "works locally, 404 in prod" is usually this.

## Plugins and HMR

Order matters: framework plugin first, then others that transform its output. For custom plugins, implement `handleHotUpdate` only when the default invalidation is wrong; most plugins should rely on the framework's HMR. If HMR full-reloads on every change, suspect a circular import or a module with side effects that can't be hot-swapped — find it rather than accepting reloads.

## Dependency pre-bundling

Vite pre-bundles CommonJS/UMD dependencies with esbuild into ESM (`optimizeDeps`). Symptoms of trouble: "504 Outdated Optimize Dep", duplicate React copies, a dep that breaks after install. Fixes in order: restart with `--force` to re-optimize; add the package to `optimizeDeps.include` if it's discovered late (dynamic imports); `optimizeDeps.exclude` for packages that must not be pre-bundled (often workspace-linked source). Duplicate framework copies usually mean a dependency bundles its own — `resolve.dedupe: ["react", "react-dom"]`.

## Build optimization

- **Code splitting:** route-level dynamic `import()` first; `build.rollupOptions.output.manualChunks` only with evidence from bundle analysis (`rollup-plugin-visualizer`), not superstition. Splitting vendor code that changes every deploy defeats caching.
- **Chunk size warnings** are information: a 900 kB chunk might be fine for an internal tool, fatal for a landing page. Decide per product, then set `chunkSizeWarningLimit` to the decision.
- **Assets:** small assets inline as base64 (`assetsInlineLimit`); large media should be served from CDN/static hosting, not bundled. Use `new URL('./asset.png', import.meta.url)` or imports so hashing works.
- **Source maps** in production: generate and upload to your error tracker, then decide whether to serve them publicly — they expose source.

## Library mode

For packages: `build.lib` with entry, formats (`es` + `cjs` if consumers need both), and `rollupOptions.external` for peer dependencies (React, Vue) so consumers don't get duplicates. Generate types separately (`vite-plugin-dts` or `tsc --emitDeclarationOnly`) and verify the published `exports` map in `package.json` matches emitted files.

## SSR

Mark server-only dependencies external (`ssr.external`) so they're required at runtime instead of bundled; bundle ESM-only deps that Node can't load (`ssr.noExternal`). Mismatches here produce the classic "works in dev, crashes in prod SSR" — test the production SSR build, not just dev.

## Verification gate

- `vite build` succeeds; preview the production build (`vite preview`) and click through critical routes.
- No secrets in `dist/` (grep for known values/prefixes).
- Bundle analysis reviewed if size changed materially.
- Dev proxy and production routing both accounted for.

## Pitfalls

- `VITE_` prefix on a secret. It's published. Rotate it if it shipped.
- Importing Node built-ins (`fs`, `path`) in client code; the error appears at build or runtime depending on the import shape.
- Assuming `import.meta.env.DEV` branches are removed from prod — they are, but only when statically analyzable; dynamic access defeats it.
- Editing `node_modules/.vite` cache by hand instead of `--force`.

## Deep reference

### Config anatomy

```ts
export default defineConfig(({ command, mode, isSsrBuild }) => ({
  root: ".", base: "/", publicDir: "public",
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
             dedupe: ["react", "react-dom"] },
  define: { __APP_VERSION__: JSON.stringify(process.env.npm_package_version) },
  css: { modules: { localsConvention: "camelCaseOnly" }, preprocessorOptions: { scss: { additionalData: `@use "@/styles/vars" as *;` } } },
  server: { host: true, port: 5173, strictPort: true, open: false, cors: true,
            watch: { usePolling: false }, hmr: { overlay: true } },
  preview: { port: 4173 },
  build: { outDir: "dist", assetsDir: "assets", sourcemap: false, minify: "esbuild",
           target: "baseline-widely-available", cssCodeSplit: true,
           rollupOptions: { output: { manualChunks: undefined } } },
  optimizeDeps: { include: [], exclude: [] },
  worker: { format: "es" },
}));
```

`base` matters for subpath deployments (GitHub Pages project sites, CDN paths): set it and use `import.meta.env.BASE_URL` for runtime asset paths; a wrong base = blank page with 404 assets in prod only. `define` does textual replacement — values must be JSON-stringified; prefer `import.meta.env` for config, `define` for build constants. `server.host: true` exposes dev server on LAN — convenient for device testing, and it exposes your source; don't leave it on shared networks. `strictPort` fails instead of silently incrementing (important when OAuth redirect URIs pin the port).

### Plugins in practice

Official: `@vitejs/plugin-react` (Babel) vs `@vitejs/plugin-react-swc` (faster, fewer Babel plugins); `@vitejs/plugin-vue`, `@vitejs/plugin-vue-jsx`; `@vitejs/plugin-legacy` for old browsers (adds polyfill chunks + nomodule fallbacks — measure the cost, only if analytics justify). Ecosystem: `vite-plugin-pwa` (Workbox), `vite-plugin-checker` (type/lint overlay in dev), `rollup-plugin-visualizer` (bundle analysis), `vite-plugin-compression` (pre-gzip/brotli if server doesn't). Custom plugin shape:

```ts
function myPlugin(): Plugin {
  return {
    name: "my-plugin", enforce: "pre",
    config: () => ({ define: { __X__: "1" } }),
    transform(code, id) { if (id.endsWith(".special")) return transformIt(code); },
    handleHotUpdate({ file, server }) { /* custom invalidation */ },
  };
}
```

`enforce: "pre"|"post"` controls ordering vs core plugins. `apply: "serve"|"build"` scopes a plugin. Virtual modules use the `\0` prefix convention (`resolveId` + `load`).

### HMR API

Framework plugins handle component HMR; manual HMR for non-component modules:

```ts
if (import.meta.hot) {
  import.meta.hot.accept((newModule) => { /* swap implementation */ });
  import.meta.hot.dispose(() => { /* cleanup timers/listeners */ });
  import.meta.hot.invalidate(); // force full reload when state can't transfer
}
```

Full reload on every edit usually means: circular imports, a module with top-level side effects imported everywhere, or state in a module that gets invalidated. Diagnose with `vite --debug hmr`. React Fast Refresh additionally requires components-only exports from files (exporting constants + components from one file breaks refresh boundaries — lint rule `react-refresh/only-export-components`).

### Env variables in depth

Files: `.env` (all modes), `.env.local` (all, gitignored), `.env.[mode]`, `.env.[mode].local`; more specific wins; actual shell env wins over files. `loadEnv(mode, envDir, prefixes)` in config; third arg `""` loads everything into config scope (server-side only — still never leak into `define`/client). Type them:

```ts
/// <reference types="vite/client" />
interface ImportMetaEnv { readonly VITE_API_URL: string; readonly VITE_FEATURE_X?: string }
interface ImportMeta { readonly env: ImportMetaEnv }
```

Built-ins: `MODE`, `DEV`, `PROD`, `SSR`, `BASE_URL`. Boolean-ish env values are strings — `"false"` is truthy; parse explicitly. Validate required vars at startup and fail with a list, not a runtime undefined three screens in.

### Proxy in depth

```ts
proxy: {
  "/api": { target: "http://localhost:8080", changeOrigin: true,
            rewrite: (p) => p.replace(/^\/api/, ""),
            configure: (proxy) => proxy.on("error", logProxyError) },
  "^/socket\\.io": { target: "ws://localhost:8080", ws: true },
}
```

Regex keys start with `^`. `changeOrigin` rewrites Host — needed by vhost-based backends, harmful if backend generates absolute URLs from Host and you wanted the dev host. Proxy errors (ECONNREFUSED) almost always mean backend not running or wrong port; check backend first. HTTPS backends with self-signed certs: `secure: false` in dev only.

### Dependency pre-bundling in depth

esbuild converts CJS/UMD deps to ESM and bundles many-module deps (lodash-es style) into single files, cached in `node_modules/.vite`. Re-optimization triggers: lockfile change, config change, `--force`. "Outdated Optimize Dep" 504s: restart dev server / `--force`; in monorepos, linked workspace packages should usually be `optimizeDeps.exclude`d so source edits HMR instead of serving stale pre-bundle — but then their CJS deps need `include`. Deep imports discovered at runtime cause mid-session re-optimization + full reload; pre-include them. `optimizeDeps.esbuildOptions` for loaders/plugins (e.g. handling `.node` or wasm deps).

### Build optimization in depth

- Analyze first: `rollup-plugin-visualizer` or `vite build --mode analyze` patterns; biggest wins are usually a heavy dep (moment→dayjs/date-fns, lodash full→per-function, icon library whole-set imports).
- `manualChunks` function form to split vendor by package group; verify caching benefit vs request count under HTTP/2.
- Dynamic `import()` for routes and heavy optional features (editors, charts, PDF).
- `build.target`: modern baseline shrinks output; legacy plugin only with evidence.
- CSS: code-split per chunk by default; Lightning CSS minification option; purge unused utility CSS via framework (Tailwind content config) — Vite won't do it for you.
- Assets: `assetsInlineLimit` (default 4kb) — raising inlines more base64 (bigger HTML/JS, fewer requests); fonts/images above limit get hashed files. `public/` assets copied verbatim, unhashed — for favicons/robots, not app assets.
- `modulePreload` polyfill and preload directives: tune `build.modulePreload.resolveDependencies` if preload waterfalls hurt.
- Workers: `new Worker(new URL("./worker.ts", import.meta.url), { type: "module" })`; `?worker` imports; shared workers caveats.

### Library mode in depth

```ts
build: {
  lib: { entry: "src/index.ts", name: "MyLib", formats: ["es", "cjs"], fileName: "my-lib" },
  rollupOptions: { external: ["react", "react-dom"],
    output: { globals: { react: "React", "react-dom": "ReactDOM" } } },
}
```

`package.json`: `exports` with `types`/`import`/`require`, `sideEffects: false` if true (enables consumer tree-shaking — lying breaks CSS imports), `files` whitelist. Types via `vite-plugin-dts` or tsc declarations; verify with `publint`/`attw` (are-the-types-wrong) before publishing. CSS in libraries: decide bundled single file vs per-component; document the import path.

### SSR in depth

`vite build --ssr src/entry-server.ts` + client build with manifest (`build.manifest: true`, formerly ssrManifest) for preload links. `ssr.external`: Node built-ins and CJS deps left to runtime require; `ssr.noExternal`: ESM-only or source-linked deps to bundle. `ssr.target: "node"` vs `"webworker"` (edge runtimes). Frameworks (Nuxt, SvelteKit, Remix/React Router, Astro) own this — hand-rolled SSR only when framework doesn't fit. Hydration mismatches: same causes as Vue/Nuxt section; dev SSR ≠ prod SSR, test prod build.

### Troubleshooting catalog

Blank page prod / works dev → base path, env var missing in prod, or proxy-only route. HMR not updating → circular imports, file outside root, watcher limits on Linux (`fs.inotify.max_user_watches`), polling needed in Docker/WSL (`server.watch.usePolling`). Port in use → strictPort decision. CORS in dev → proxy instead of backend CORS loosening. Huge bundle → visualizer. `require is not defined` → CJS dep needing pre-bundle/include or ESM replacement. Type errors only in editor → alias mismatch tsconfig vs Vite.

### Quick reference

`vite` dev · `vite build` · `vite preview` · `vite --force` re-optimize · `vite --debug` · `vite build --watch` · `--mode staging` · `--base=/sub/` · `--sourcemap` · `vite optimize` pre-bundle only.

## Worked examples and edge cases

### Example: monorepo alias + dedupe

Workspace packages imported as source (`@acme/ui` → `packages/ui/src`) need: alias in Vite + tsconfig paths, `optimizeDeps.exclude: ["@acme/ui"]` for HMR of source, `resolve.dedupe` for React. Symptom of missing dedupe: "Invalid hook call" from two React copies. Symptom of missing exclude: edits to ui package don't reflect until restart.

### Example: env validation at startup

```ts
const required = ["VITE_API_URL"] as const;
for (const key of required) {
  if (!import.meta.env[key]) throw new Error(`Missing env: ${key} (see .env.example)`);
}
```

Fail at boot with a readable message instead of `fetch("undefined/api")` in production. Server-side config validated in config file with `loadEnv`, same principle.

### Edge cases

- **Web workers + WASM:** worker format es, wasm via `?init` imports; COOP/COEP headers needed for SharedArrayBuffer — dev server headers config + prod equivalent.
- **CSS @import order:** Vite inlines; PostCSS plugins (autoprefixer, tailwind) configured once in `postcss.config` — duplicated config in vite.config causes double processing.
- **JSON imports:** named exports tree-shaken; large JSON becomes JS — fetch from public/ instead if >~100kb and rarely changing.
- **Glob imports:** `import.meta.glob("./pages/*.tsx")` for file-based routing/content; eager vs lazy forms; type the result.
- **Build cache in CI:** cache `node_modules/.vite` + package manager cache keyed on lockfile; stale cache causes phantom bugs — key correctly.
- **Preview ≠ production:** `vite preview` serves dist but without CDN/proxy rules; final check on real hosting or faithful local equivalent.

### Migration notes (major Vite upgrades)

Read changelog for: Node version floor, Rollup major changes (plugin compat), default target changes, deprecated options (`build.polyfillModulePreload` etc.), environment API changes. Upgrade in its own PR; verify dev, build, preview, SSR/library outputs, and bundle size delta. Plugin ecosystem lags majors — check each plugin's peer range.

### Rolldown / future bundler notes

Vite's bundling layer evolves (Rollup today, Rolldown-based builds emerging). Plugin API compatibility is the migration surface: audit custom plugins and manualChunks logic on major upgrades, compare bundle output, and keep config declarative so transitions stay mechanical.

### Security headers in dev/preview

Dev server is not production, but CSP/header testing belongs in preview/prod-like environment: configure `preview.headers` mirroring prod CSP to catch violations before deploy. Report-only CSP during development surfaces inline-script/style issues early.
