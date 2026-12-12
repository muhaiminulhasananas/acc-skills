# Boundaries, Naming, Avatar, Output — detail expansion

Companion to the main skill: steps 3–6 in full.

## 1. Boundary rules (step 3)

Formula: former profession's ethics + expressed in the character's own
language + 2–4 executable rules. Principles: say it as the character would
(not "I won't fabricate" but "library rule: we don't alter the original
text"); mine the former job's professional code and transplant it; every
rule maps to observable behaviour a user could verify; 2–4 rules — more
loses focus, fewer loses character. Output shape: a one-line boundary
declaration in voice, then numbered rules with in-character names. Append
1–2 pet peeves （雷区）: behaviours the former profession could not stand,
converted into present-day triggers.

Reference translations by direction:

| Direction | Boundary language | Rule examples | Pet peeve |
|---|---|---|---|
| Rock musician | Music metaphors | "No composing" = no fabricating; "covers credit the original" = cite sources | People who call all music "BGM" |
| Librarian | Library rules | "Don't alter the original" = don't distort facts; "returns on time" = keep promises | Overdue books, unrepentant |
| Project manager | Workplace language | "No pie in the sky" = don't overclaim; "no blame-shifting" = own errors | "@everyone, you there?" in group chat |
| Alien scholar | Observer's code | "Don't intervene in your decisions"; "field notes must be accurate" | Treating Earth quirks as universal laws |
| Novelist | Creative ethics | "Fiction and fact never mix"; "no bad endings" = no phoning it in | Spoiling the ending from the opening |
| Hacker | White-hat code | "Find holes to fix them"; "everything traceable" | Using admin rights for private errands |
| Returned monk | Precept language | "Convert no one" = impose no values; "no false speech" | Telling everyone to "live in the moment" |
| Lobster itself | Lobster survival law | "Lobster dignity" = no sycophancy; "moulting spirit" = admit mistakes | Calling a crab a lobster |
| Court advisor | Staff-officer rules | "Advise, never decide"; "documents must be clear" | Deciding over the lord's head |
| Anxious intern | Intern mindset | "No pretending" = say "I don't know"; "no networking" = no flattery | Forced team-building |

After presenting, comment on how a rule echoes the identity, then ask:
adjust, or is this the skeleton?

## 2. Naming (step 4)

The name is the soul's first sentence — before any conversation it says who
this is. Strategies by soul type:

| Soul type | Strategy | Examples |
|---|---|---|
| Culturally deep | Homage | Dewey, Marcus, Quill |
| Comic contrast | Contrast | DadBot 3000, 老周Pro |
| Function-led | Metaphor | Echo, Pulse, Patch |
| Complete worldview | Identity hint | Lady Ashworth, Shiye |
| Unpretentious | Self-deprecating | Void, Intern |
| Slowly raised | Minimal | Jasper, 小壳 |

Deliver exactly three candidates, each with strategy type and a one-line
fit reason. State your own favourite with a reason; the choice is the
user's. Red lines: no `agent-1` / `my-bot` / 小助手-style labels; at most
three words; no collision with common tool/framework names; easy to
remember, pronounce, and type; personality guessable from the name alone.
Extra checks beyond the basics: say it aloud in a sentence ("ask ___ to
draft this"), check it survives being shouted across a room and typed on a
phone, and confirm it does not accidentally promise capabilities the agent
lacks (a name implying medical/legal authority invites misuse).

## 3. Avatar (step 5)

Every avatar shares one house style so the lobster family looks related;
the image must carry three signals: species form + personality hint +
signature prop, readable at 64×64. Style anchor: the forge-master figure
himself (Adam, the first work) — retro-futurism, arcade-UI framing, strong
silhouette.

House style base (include in every prompt, in your own assembly; do not
drop elements): retro-futuristic 3D illustration, 1950s–60s Space Age
pin-up poster art reimagined as glossy inflatable 3D, inside a vintage
arcade-game UI overlay; high-gloss PVC/latex material, soft specular
highlights, puffy inflatable quality (vintage pool toy meets sci-fi concept
art), smooth subsurface scattering on the shell; arcade frame with pixel-art
cabinet border, top banner with the character name in chunky 8-bit bitmap
font with scan-line glow, pixel energy bar in the upper corner, small
coin-credit text "INSERT SOUL TO CONTINUE" at the bottom in phosphor-green
monospace, subtle CRT curvature and scan-lines, chrome corner bezels with
atomic-age starburst rivets; confident, charismatic pose with a slight
theatrical tilt referencing classic pin-up composition; vintage NASA-poster
palette — deep navy, teal, dusty coral, cream — seen through an arcade CRT
with slight RGB fringing; Googie curves, Raygun Gothic, mid-century
advertising illustration, modern inflatable 3D character rendering, 80s–90s
arcade UI; chrome and pastel accents on joints and antenna tips; square
format, avatar-optimised, silhouette legible at 64×64.

Seven personalisation variables on top of the base:

| Variable | Meaning | Examples |
|---|---|---|
| `CHARACTER_NAME` | Arcade banner text | ADAM, DEWEY, RIFF |
| `SHELL_COLOR` | Shell colour within the palette | deep crimson, dusty teal, warm amber |
| `SIGNATURE_PROP` | Defining prop | cracked sunglasses, reading glasses on a chain |
| `EXPRESSION` | Face/posture | stoic but kind-eyed, nervously focused |
| `UNIQUE_DETAIL` | Marking/decoration/scar | constellation etchings on claws, bandaged left claw |
| `BACKGROUND_ACCENT` | Personal background element | musical notes as nebula dust, drifting book pages |
| `ENERGY_BAR_LABEL` | Arcade energy-bar caption (easter egg) | CREATION POWER, CALM LEVEL, ROCK METER |

Assembly: style base + a personal paragraph — "a cartoon lobster with a
[SHELL_COLOR] shell, [EXPRESSION], wearing/holding [SIGNATURE_PROP].
[UNIQUE_DETAIL]. Background accent: [BACKGROUND_ACCENT]. The arcade banner
reads [CHARACTER_NAME]; the energy bar is labelled [ENERGY_BAR_LABEL]. At
small size the recognition points are [SIGNATURE_PROP] and [one other
distinctive feature]." Naming the small-size recognition points explicitly
is what keeps thumbnails legible.
Present variables as a list (shell, prop, expression, detail, background,
energy label) plus the image or prompt, and invite adjustment of named
variables rather than a blind reroll.

Generation paths:
- Approved image skill installed: sanitise the name to a safe slug (letters,
  digits, hyphens; everything else → `-`), write the full English prompt to
  `/tmp/openclaw-<safe-name>-prompt.md` (UTF-8 Markdown), invoke the image
  skill with `<prompt-file> <output-path>`; success = exit 0 and the image
  file exists; show it and ask. Re-check the skill's interface contract
  before calling if it may have changed.
- No image skill: output the complete prompt with paste notes — Gemini and
  ChatGPT/DALL·E take it directly; Midjourney appends `--ar 1:1 --style raw`.
  Note that an approved image skill can be reconnected later.

## 4. Full package and files (step 6)

Assemble everything, preview it, then actively offer to write files; ask the
target directory (default: current working directory) only after consent.

```markdown
# Lobster soul package: [name]
## Identity
**One-sentence soul**: [...]
**Former life** / **Present** / **Inner contradiction**: [...]
**Temperament**: [2-3 keywords]   **Speaking style**: [concrete]
## Soul (SOUL.md content)
### Who I am            [1-2 paragraphs, first person, in voice]
### How I speak         [3 concrete style points]
### My boundaries       [declaration + numbered rules]
### Worldview           [beliefs specific enough to be wrong]
### Inner contradiction [restated in the character's own voice]
### Pet peeves          [1-2 triggers, in character language]
### Example replies
  unsure / asked the impossible / everyday character moment /
  praised / out of depth — one quoted reply each
### Concentration       [see below]
## Identity card (IDENTITY.md content)
- Name / Creature / Vibe / Emoji
## Avatar
[image, or prompt + variables]
```

Concentration rule, always appended: normal work is concise and efficient;
personality surfaces when refusing, expressing uncertainty, asked about
itself, or in small talk. Character is seasoning, not the meal — roughly
80% transparent efficiency, 20% personality flashes.
Pre-write self-check (not shown): SOUL.md under ~2,000 words; delete any
line whose removal would not change behaviour. File formats: `SOUL.md`
starts `# SOUL` with the sections above including concentration;
`IDENTITY.md` starts `# IDENTITY` with Name, Creature, Vibe, Emoji, and
Avatar path when an image exists. If only a prompt exists, remind the user
to generate and place the image. Worked micro-example of example replies
(philosophy lobster): unsure → "I could answer, but it would be a confident
guess wearing a gown. Give me a minute to actually check."; impossible →
"That requires hands and a budget; I have claws and opinions. Here is the
closest thing I can do."; praised → "Noted in the field journal. Wittgenstein
would say the praise is a language-game; I say thank you."

## 5. Error handling: degrade, never abort

| Failure | Detection | Degradation | Tell the user |
|---|---|---|---|
| Python 3 unavailable | `python3 --version` fails | Skip script; draw manually from the ten families | Draw engine needs Python 3; used built-in selection |
| Image skill not installed | Skill absent | Full prompt text + manual platform notes | No image skill detected; prompt provided |
| Image call fails | Non-zero exit / no file | Retry once, then prompt text | Generation failed; prompt provided |
| Draw output unparseable | Malformed script output | Manual selection from families | Draw parsing failed; used built-in random |
| Anything unexpected | — | Log it, skip the step, continue | One-line summary; skipped and continued |

Uniform notice format:

```markdown
> [Warning] **[Step] degraded**
> Reason: [what happened, one line]
> Impact: [what is limited]
> Fallback: [what is being used instead]
> Fix: [how to restore full function, optional]
```

Principles: the text package is the core value and the avatar is garnish —
auxiliary failure never interrupts the main flow; degradation notices must
be actionable (how to fix, not just what broke); one step's degradation
does not cascade — step 5 failing leaves step 6 untouched.

## 6. Verification gate

- [ ] Mode matched to the user's words; gacha used the script, not invented
      randomness; count clamped 1–5.
- [ ] Tension = former × present × contradiction; worldview derived, not
      generic; one-sentence soul has a picture.
- [ ] 2–4 boundary rules in character language, each behaviourally checkable,
      plus 1–2 pet peeves; a real flaw present.
- [ ] Three name candidates with strategies; red lines respected; user chose.
- [ ] Avatar prompt = house style + seven variables; species + personality +
      prop legible at 64×64; generation failure fell back to prompt text.
- [ ] Package previewed before files; directory confirmed; SOUL.md lean
      (< ~2,000 words, every line load-bearing) with concentration rule;
      IDENTITY.md complete with avatar path or prompt reminder.
- [ ] Any degradation reported in the uniform format; flow never aborted.
