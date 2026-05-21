---
name: code-app-deploy
description: >
  Build and deploy a Power Apps code app to a Power Platform environment
  (dev / uat / prod). Bakes in the lessons learned across multiple production
  code-app deployments — interactive user auth only (SPN paths are unreliable
  for code apps), use `npx power-apps push` rather than `pac code push`, retry
  on 409 AppLeaseMissing, and link the deploy commit back to the relevant
  work item. Use when the user says "deploy to dev", "push to UAT", "ship to
  prod", or "redeploy the code app".
---

# code-app-deploy

Build a Power Apps code app and push it to a Power Platform environment, observing every hard-won lesson from production code-app deploys:

- **Never use SPN auth for `power-apps push`.** Service-principal authentication is broken on the Node CLI's push path for code apps in many tenants — `CI=true` and any `SP_TENANT_ID` / `SP_CLIENT_ID` / `SP_CLIENT_SECRET` env vars must be unset for the duration of the push. Interactive user auth (cached `pac auth` credentials) is the reliable path.
- **Use `npx power-apps push`, not `pac code push`.** The standalone `pac` CLI's path discovery for the Node CLI is brittle and fails with `FileNotFoundException` on some version combinations.
- **Retry on 409 AppLeaseMissing.** An orphan lease from a prior failed push self-heals via retry. Poll the push every 90 seconds until success. Do not tell the user to "open in maker portal Edit" — code apps are not editable in Studio.
- **Link the commit to the relevant work item.** Either via a commit-message token (e.g. ADO picks up `AB#<id>` automatically) or via an explicit post-deploy link call against your work-tracker.

This skill assumes the conventional Power Apps code-app layout: each app lives in its own folder containing `power.config.<env>.json` per environment, and `package.json` exposes `npm run deploy:<env>` scripts (which chain `build:<env>` then `push:<env>`).

## Inputs to gather

1. **Which code app?** If the workspace holds several, infer from current working directory or the most recent commit; ask if it's ambiguous.
2. **Target environment.** `dev`, `uat`, or `prod`. If the user said "deploy to UAT and dev" — do them in order, dev first, UAT second; PROD only on explicit request.
3. **Linked work item (optional).** If the user mentions a defect fix or feature item, capture the ID for the commit message and the post-deploy link.

If any of these is unclear, ask before deploying. Do not assume PROD unless the user explicitly asked for prod.

## Pre-flight (every deploy)

1. **No uncommitted changes** in the code app's source. If there are:
   - If docs / config / unrelated, ask whether to include.
   - If code-relevant, surface them and ask whether to commit first.

2. **`pac auth list`** has a usable interactive entry (not just a service principal) for the target environment. If the active profile is wrong, switch via `pac auth select` or warn the user.

3. **Per-env config exists.** Confirm `power.config.<env>.json` is present in the code app folder. The deploy script copies that file over `power.config.json` before pushing — if the per-env file is missing, the push would deploy to whatever was last in `power.config.json`, which is dangerous.

4. **Typecheck before pushing.** Run `node_modules/.bin/tsc -b`. If it fails, stop and report rather than pushing broken TypeScript.

## Push procedure

```bash
cd <code-app-folder>
unset CI SP_TENANT_ID SP_CLIENT_ID SP_CLIENT_SECRET
npm run deploy:<env>
```

`deploy:<env>` runs `build:<env>` then `push:<env>`. The `push:<env>` script copies `power.config.<env>.json` over `power.config.json` and invokes `npx power-apps push --non-interactive`.

### Handling 409 AppLeaseMissing

If the push fails with `409 AppLeaseMissing`, do **not** abandon. Retry every 90 seconds until success — the orphan lease self-heals within one or two retries in practice.

```bash
until npm run push:<env>; do
  sleep 90
done
```

Run the loop in foreground; explain to the user what's happening if it doesn't resolve in three attempts.

### Multi-environment chain (dev → UAT)

If pushing to two environments in one go, do them sequentially. Wait for dev to succeed before starting UAT — don't run them in parallel, since both invoke `npx power-apps push` which mutates `power.config.json`.

## Post-deploy

1. **Print the play URL** the push command returned. The URL identifies the environment and app ID — easy to confirm we deployed to the right place.

2. **Link to the work item** if an ID was provided. If the commit message contained the work-item link token already (e.g. `AB#<id>` for Azure DevOps), the tracker has picked it up — confirm in your report. Otherwise, add the artifact link explicitly via your tracker's API.

3. **If this was a UAT push for a defect that was just fixed**, suggest the resolution-note workflow on the linked work item (see the `azure-devops-work-item-update` skill's resolution-note mode).

4. **Report back** with:
   - Code app folder + environment pushed to
   - Build status (clean / warnings)
   - Number of retries (if any)
   - Play URL
   - Work-item link status

## When NOT to use this skill

- **Canvas Apps** — that's a different push mechanism (solution import, not `npx power-apps push`).
- **Power Platform solution imports** — pipelined task with HoldingSolution + ApplySolutionUpgrade pattern; don't try to push solutions via this skill.
- **Power Pages sites** — those have their own deploy command (`pac pages publish` or similar).

## Things to watch for

- **Wrong active `pac auth` profile.** Check before pushing; the deploy script doesn't switch profiles for you. A push under the wrong tenant fails with auth errors that look unrelated.
- **`power.config.json` left in the wrong env state.** After a push, the deploy script leaves `power.config.json` matching the last env you pushed to. If the user opens the file expecting one env and gets another, that's why. Mention this in the report if it's likely to matter.
- **Bundle size warnings.** Vite warns about chunks over 500 kB — informational; only stop the push on an actual error.
- **PROD is a one-way door.** Always confirm explicitly before pushing to prod. Don't infer.
