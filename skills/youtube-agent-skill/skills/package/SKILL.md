---
name: youtube-agent-skill-package
description: "Use when the youtube-agent-skill needs its package phase — writing and linting the title and thumbnail for a video as one pairing, writing the description and tags, and building validated chapters from a transcript. Triggers inside the skill only, when a title, thumbnail text, description, tags, or chapters are the ask. Do NOT use for the script itself (run the script phase), for publishing or scheduling (use youtube-automation phases 5-6), or for a title that misrepresents the video to chase clicks."
---

# Package (youtube-agent-skill phase 2)

The title and the thumbnail are ONE unit. Writing them separately is why most packaging fails: the thumbnail repeats the title, and half the click surface says the same thing twice.

## Inputs

- The script or video topic, the winning hook from phase 1, the voice profile, and the transcript when chapters are needed.
- A thumbnail description (expression, framing, background) or a thumbnail image to describe.

## Steps

1. Generate TEN titles, each promising only what the video delivers.
2. Run all ten through `scripts/title.py` (with `--thumb` for the thumbnail text) and show the top three with their scores and the specific issue on each. The linter enforces: 100 characters is YouTube's hard limit, 60 is where desktop search truncates, 40 is a mobile home feed; the thumbnail must not repeat the title; three words maximum on the thumbnail; two all-caps words is the ceiling before a title reads as spam; a number, a name, or a date beats every adjective.
3. For the winner, write the thumbnail brief: the expression, the framing, the three words, and what the background has to do to hold contrast at feed size.
4. Write the description: the first two lines say what the video gives the viewer, in the words they would have typed (these show above "...more" and form the search snippet); then the link or resource when one exists, so it sits above the fold; then chapters; then the long version — what is covered, who it is for, what it assumes.
5. Write tags for disambiguation only — spellings, tool names, abbreviations people type — and stop at fifteen. Tags are a weak signal; a wall of tags is not a strategy and stuffing unrelated ones breaks YouTube's terms.
6. Write the three search queries this video should win, and check the title and first two description lines contain the words in those queries. When they do not, the problem is the title, not the description.
7. Build chapters from the transcript with `scripts/chapters.py` (`--target 8`), then retitle every line as the promise of that section, in the creator's voice, three to five words. A chapter called "Thumbnails Titles Packaging" is a placeholder. YouTube's rules, enforced by the tool: the first entry must be 00:00, at least three entries, each at least 10 seconds long. A section that cannot be named in five words is two sections or filler.

## Return contract

- `titles`: ten titles with scores; the top three with their score and the specific issue on each.
- `thumbnail`: brief for the winning title — expression, framing, three words, background contrast note.
- `description.md`: first two lines, resource link, chapters, long version.
- `tags`: at most fifteen, each with the reason it disambiguates.
- `queries`: the three search queries the video should win, with the check that title and description contain their words.
- `chapters`: validated chapter list (00:00 first, 3+ entries, 10 s minimum each), retitled in the creator's voice.

## Rules that never bend

- Never write a title the video does not deliver, even when it scores high.
- Never let the thumbnail repeat the title. Different words, same promise.
- Never stuff tags. Fifteen is plenty, and every tag must disambiguate something.
- Never paste a chapter block that fails YouTube's three rules — the tool checks, and an invalid block sits in the description doing nothing.
- Never invent a number, a result, or a source in a title or description.

## Example

Input: script "ShopExample 10-minute delivery in example-city", Bengali, 60 s. Output: ten titles run through `title.py`; top three — "ধানমন্ডিতে ১০ মিনিটে ডেলিভারি — আসল খরচ কত?" (score 88, 34 chars, carries a concrete figure, mobile cut keeps the subject), "10 মিনিটে খাবার, কিন্তু রাইডার পায় কত?" (score 81), "example-city Delivery in 10 Minutes" (score 64, issue: no number in the first three words, vague promise); thumbnail brief for the winner — rider at a door, three words "১০ মিনিটে ডেলিভারি", high-contrast background; description with first two lines in search words, 12 tags, 3 queries ("ধানমন্ডি ১০ মিনিট ডেলিভারি", "shop-example delivery charge", "ঢাকায় ফাস্ট ডেলিভারি"); 5 chapters, all valid, retitled in the creator's voice.
