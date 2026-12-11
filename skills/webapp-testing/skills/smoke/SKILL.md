---
name: webapp-testing-smoke
description: Phase 1 of webapp-testing — confirm a newly built web app is up and loads: start a local dev server if needed, check HTTP status with curl, read the page as text, decide static vs dynamic, and inventory the visible controls for the flows phase.
---

# Smoke (Webapp Testing, Phase 1)

Answer one question before anything else: is the app actually up, and what kind of app is it.

## Inputs

- The app: a deployed URL, a local project folder, a local HTML file, or a dev-server command (`npm run dev`, `npm start`).
- The port the dev server should listen on, if it is a local app. Read it from `package.json` scripts and the framework's default (Vite 5173, Next.js 3000). If no script names a port, ask the user — never guess silently; always say which port you used.

## Steps

1. **Decide static vs dynamic.** Read the entry file (`index.html`, the framework's entry point, or the deployed page's text). A page that is plain HTML with no build step and no API calls is static; anything with a framework, a build, or data fetching is dynamic. Record the verdict — the flows phase plans differently for each.
2. **Start the server, if local.** Run the dev command with `exec` in the background (it is a long-running process).
3. **Poll the port until it answers.** Run `curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>` repeatedly until it answers 200, waiting up to 30 seconds.
4. **Stop on a dead server.** If the port does not answer in time, report SERVER DID NOT START with the last lines of the server log. Never proceed to flows on a dead server.
5. **If deployed, check reachability directly.** `curl -s -o /dev/null -w "%{http_code} %{url_effective}" <url>` — record the status code and the final URL after redirects. A 4xx/5xx here is a FAIL before any flow runs.
6. **Read the page as text.** `browser.open` on the URL (or read the local HTML file). Record: the page title, whether the main content rendered as text, and whether the page is a JavaScript shell with no readable content (that means the live browser is mandatory for flows — say so now).
7. **Inventory the visible controls.** From the text read (or the HTML): list every button, link, and input with its visible text or label. This is the selector inventory the flows phase builds its brief from. If the text read shows no controls on a dynamic app, say so — the inventory will come from the live browser's first look instead.
8. **Decide ready or not.** The app is ready for flows only when: the server answers (local) or the URL returns 2xx (deployed), AND the page shows its main content as text or the live browser can render it. Otherwise return NOT READY with the exact blocker.

## Return contract

Return to the coordinator:

- `url:` the exact URL tested (localhost with port, or the deployed URL).
- `http_status:` the curl status code.
- `app_type:` static or dynamic; local or deployed.
- `controls:` the inventory of buttons, links, and inputs with visible text.
- `ready:` yes or no, with the blocker if no.
- `server_log:` last lines if the server failed to start.

## Rules

- Never invent a URL. Test only the URL the user gave, the deploy returned, or `http://localhost:<port>` for the local server.
- Never claim the app loads because the source code looks right. The curl status and the text read are the evidence.
- If the server command is missing (no `package.json` script, no start command), stop and ask — do not guess a command.
- Leave a started dev server running for the later phases; note its process so the report phase can stop it. Never leave it running silently after the report is delivered without saying so.
