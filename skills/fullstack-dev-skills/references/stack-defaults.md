# Stack Defaults (the user)

The defaults every phase starts from. A phase may override a default only with a written reason in its return — the override and the reason both go in the handoff.

## The default stack

| Layer | Default | Why |
|---|---|---|
| Frontend | Next.js (React + TypeScript, strict mode) | the user's Vercel-first stack; SSR for shop and listing pages; React has the largest ecosystem |
| Backend | Next.js API routes for simple features; Supabase (Postgres + Auth + Storage) for data | One deploy, no separate server to run; Supabase is the user's chosen backend |
| Database | Supabase Postgres, with Row Level Security (RLS) on every table | RLS is the authorization layer at the data level; no table ships without an RLS policy |
| Auth | Supabase Auth (email + Google) | Managed, no password storage in app code; short-lived JWT access tokens |
| Validation | Zod schemas, shared between frontend and backend | One schema, two layers; the server re-validates every request |
| State | TanStack Query for server state; Zustand for client state | Server state stays out of global state |
| Hosting | Vercel (preview per change, production on approval) | the user's preferred deploy target |
| Payments | Stripe (already connected) | Use the Stripe connector; never handle raw card numbers |
| Automation | Zapier (already connected) | For cross-app workflows the app itself does not do |

## When the default does not fit

- **Separate backend needed** (heavy background jobs, websockets at scale, a Python ML service): FastAPI or NestJS behind the Next.js frontend, chosen in scoping with the decision matrix from the design phase. The frontend still deploys on Vercel.
- **Realtime** (live order tracking, chat): Supabase Realtime channels first; a dedicated websocket service only when scoping proves Realtime cannot meet the requirement.
- **Mobile (ExampleApp)**: Kotlin Android app, out of scope for this skill's UI work. This skill covers only the web app and any API the Android app consumes.

## Project context the phases must use

- **ShopExample** — the user's first project, a quick-delivery app. Priority categories in order: (1) fashion items, (2) medicine, (3) gadget accessories; everyday grocery and daily essentials as a starting category. Shops within a user-selected 4–5 km radius, under two delivery tiers — quick (nearby, fast, cheaper) vs express (farther, slower, higher fee). Launch Phase 1 cluster: example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate–Kolabagan. Strategy: launch first where orders and profit margin are highest, expand fast on that profit.
- **ExampleApp** — finished as of 2026-11-15. No further work unless the user returns to it.
- **HSC Chemistry** — exams 30 November 2026, target 90%+. Study and exam material is delivered in Bengali; code stays in English.

## Rules that follow from the user's context

- **Secrets:** keys and connection strings live in environment variables (Vercel dashboard or `.env.local`, never committed). A deploy that needs a key stops and asks the user to set it. No password or token is ever pasted in chat or written into a skill file.
- **No Supabase connector exists here.** Supabase is used through code (client libraries, SQL migrations, RLS policies) and the Supabase dashboard, which the user operates himself. The skill never claims a live Supabase connection it does not have.
- **Approval before any outward action:** deploying to Vercel, sending an email, posting, or messaging needs the user's explicit approval for that action. A preview deploy is still a deploy — ask first.
- **Token discipline:** never pad work, never fake results, explicit stop conditions (see the run contract constants). A phase that hits its budget returns what it has.
- **Bengali delivery:** explanations, reports, and study material in Bengali script when the user writes in Bengali. Code, identifiers, and comments stay in English.
