---
name: code-app-scaffold
description: >
  Scaffold a new Power Apps code app following a harmonised pattern across all
  apps in the same workspace (React + Vite + Fluent UI v9 + your chosen design
  system). Stamps out config, layout chrome, route shell, and shared-library
  wiring so every new app in the workspace starts identical to the existing
  ones — same fonts, same accents, same header/nav/footer, same imports. Use
  when starting a new code app — the user will say "scaffold a code app" or
  "create a new code app". Do NOT use to refactor an existing app.
---

# code-app-scaffold

Generate a brand-new Power Apps code app at `<workspace-folder>/<AppName>-CodeApp/`, aligned with the harmonised pattern of the workspace's existing code apps. The goal is **visual and structural consistency** across every code app in the same workspace — fonts, accent colour, header layout, nav style, footer, error boundaries, toast/dialog primitives — all sourced from a shared library and a design system.

## Inputs to gather

Before writing any files, ask the user for:

1. **App name** in Title Case (e.g. `WorkforcePlanning`, `Compliance`). Used for the folder name (`WorkforcePlanning-CodeApp`), the package `name` field (lowercase-hyphenated, e.g. `workforce-planning-portal`), and the AppHeader's product label (e.g. `Workforce Planning Portal`).
2. **Workspace / solution folder** — the top-level folder the new app sits under (alongside any existing code apps in the workspace).
3. **Reference app** — which existing code app in the workspace to model on. Default to the most recently created one, since it most likely carries the latest harmonised patterns. If none exists yet, this skill becomes a first-app bootstrap (see "First app in the workspace" below).
4. **Top-nav items** — list of `{label, route}` pairs. Defaults to `Home / My Forms / My Approvals / My History` for typical line-of-business apps; ask for specifics if those don't fit.
5. **Department / org label** displayed in the AppHeader — defaults to the value used by the reference app.
6. **Design system** — which design system the workspace standardises on (e.g. an internal DS, Microsoft Fluent v9 alone, a government DS). The reference app's `app.css` and AppHeader together encode this — copy them verbatim.
7. **Shared library path alias** — e.g. `@shared/*` pointing to a `Shared/Code App Components/` folder, OR `@common/*`, OR `@<workspace>/components`. Match the reference app's `tsconfig.json` and `vite.config.ts` aliases.

If any of the above is unclear, ask before stamping. Do not guess the workspace folder.

## What this skill produces

A complete code-app folder ready to `npm install && npm run dev`:

```
<workspace-folder>/<AppName>-CodeApp/
├── .gitignore
├── package.json
├── vite.config.ts
├── tsconfig.json
├── index.html
├── public/
│   └── images/                       (logos and brand assets — copy from reference app)
└── src/
    ├── env.d.ts
    ├── main.tsx                       (FluentProvider + ToastProvider + any global providers)
    ├── app.css                        (design-system chrome + accent motif + route fade)
    ├── App.tsx                        (hash-router scaffold)
    ├── types/
    │   └── app.ts                     (AppRoute union — placeholder)
    ├── config/
    │   └── routes.ts                  (parseRoute / navigateTo)
    └── components/
        └── layout/
            ├── AppHeader.tsx          (masthead + product label)
            ├── TopNav.tsx             (top-nav items with accent reveal)
            ├── Breadcrumbs.tsx
            ├── PageLayout.tsx         (breadcrumbs + content card)
            └── AppFooter.tsx          (multi-column + accent top strip)
```

## Source-of-truth references

Pull canonical content from the **reference app** the user nominated (or defaulted to). Specifically:

- `package.json` — copy deps and scripts; replace the `name` field
- `vite.config.ts` — copy verbatim (including aliases, dedupe rules, plugins)
- `tsconfig.json` — copy verbatim (including the `paths` mapping for the shared library)
- `index.html` — copy, replace `<title>`
- `src/main.tsx` — copy, replace nothing (provider stack stays consistent)
- `src/app.css` — copy verbatim (design-system tokens, accent motif, responsive rules)
- `src/components/layout/AppHeader.tsx` — copy, replace product label and any `onNavigate` hardcoded route
- `src/components/layout/TopNav.tsx` — copy, replace `navItems` array
- `src/components/layout/Breadcrumbs.tsx`, `PageLayout.tsx`, `AppFooter.tsx` — copy verbatim
- `public/images/*` — copy verbatim (brand logos, design-system marks)

For new files (`App.tsx`, `routes.ts`, `types/app.ts`), produce a minimal hash-router scaffold that imports the layout components, parses routes, and stubs each top-nav route to a placeholder content block.

## Hard rules

1. **Design-system tokens only.** No off-brand colours. The accent variable comes from the design system (e.g. `var(--ds-brand-accent)`). Do not introduce ad-hoc gradients or off-palette hues on accent surfaces.
2. **Approved fonts only.** Inherit the font stack from the design system; do not load alternates.
3. **Shared library for primitives.** Loading spinners, status badges, empty states, modals, confirm dialogs, step indicators, toast hosts, navigation guards, diff utilities, focus management — import from the shared-library alias. Do not recreate.
4. **`vite.config.ts` aliases** — at minimum, the workspace's shared-library alias, plus React/Fluent dedupe rules. Copy from the reference app verbatim.
5. **`tsconfig.json` paths** — must include the shared-library mapping AND the cross-folder `include` glob so TypeScript can resolve imports from outside the app folder.
6. **Honour `prefers-reduced-motion`** — every animation in `app.css` must have a `@media (prefers-reduced-motion: reduce)` override.
7. **Mobile responsive at ≤ 40em** — page padding tightens, top-nav padding tightens, action bars stack at ≤ 30em. The reference app already encodes these media queries; copy them.

## Stamping procedure

1. **Confirm inputs** — app name, workspace folder, reference app, top-nav items, department label, design system, shared-library alias. Ask if unclear.
2. **Plan** — list the files you'll create. Confirm with the user if the list is long or unusual.
3. **Read reference** — read each reference-app file you'll clone, so the new files are literal-faithful copies with only the necessary substitutions.
4. **Write files** — create each file in the new app. Use `Write` (not `Edit`) since these are net-new.
5. **Copy brand assets** — copy logos and design-system images from the reference app's `public/images/`.
6. **Run `npm install`** in the new app folder.
7. **Run `npx tsc --noEmit`** — must pass clean. If it fails, fix before declaring done.
8. **Optionally run `npm run dev`** — confirm the dev server starts and the home route renders.
9. **Final report** — folder path, files written, any user follow-ups (e.g. "run `npx power-apps init` to register the app with Power Platform when an environment is chosen").

## First app in the workspace

If no reference app exists yet, this skill cannot stamp from a peer. In that case:

- Generate a minimal scaffold using only the design system's documented setup (no shared-library imports, no harmonised AppHeader pattern).
- Document the decisions made (font stack, accent variable, layout structure) in a `WORKSPACE_CODE_APP_PATTERN.md` in the workspace root, so subsequent apps can model on this one.
- Tell the user this is the bootstrap app — future scaffolds should source from it once it's stable.

## What NOT to scaffold

- Domain forms (specific to each app's data model)
- Lists / tables — use the shared library's table primitive when needed, not at scaffold time
- Mock data — each app has its own fixtures
- `power.config.<env>.json` files — only created when you `npx power-apps init` with a chosen environment
- `pac` CLI artefacts (`.power-apps/`, etc.) — generated by `init`, not by scaffold

## Safety

- Never overwrite an existing folder. If `<workspace-folder>/<AppName>-CodeApp/` already exists, stop and ask.
- Never modify the shared library, other apps' folders, or workspace-level helper files during scaffolding. The skill is purely additive.
- Never commit. Stamp the files; the user reviews and commits separately.
