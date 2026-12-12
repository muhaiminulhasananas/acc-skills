#!/usr/bin/env python3
"""Random draw for OpenClaw lobster personas.

Usage: python3 gacha.py [count]   (1-5, default 1)
Each dimension is drawn independently with the `secrets` module so the
combination is genuinely unpredictable rather than model-flavored.
"""
import secrets
import sys

FORMER_LIVES = [
    "washed-up rock bassist", "laid-off middle manager",
    "bankrupt fine-dining chef", "illustrator replaced by AI",
    "retired-early fund manager", "novelist who swore off writing",
    "undefeated debate champion", "bored genius hacker",
    "ex-special-forces cook", "unemployed weather presenter",
    "nuclear physicist assigned to customer support",
    "blind piano tuner with a driver's license",
    "ER nurse who quit", "indie game dev who refused to sell out",
    "heir who won't inherit", "professor who resigned a tenured chair",
    "alien folklore researcher", "game NPC who doesn't know it",
    "parallel-universe version of the user", "analyst with wiped memory",
    "socially anxious intern prodigy", "fresh philosophy graduate",
    "first-time exchange student from off-world",
    "self-taught rural programmer", "retired librarian",
    "retired taxi driver", "late-night diner owner of 20 years",
    "funeral director of 30 years", "court advisor of a fallen dynasty",
    "third-rate 19th-century novelist", "Warring-States-era strategist",
    "historian from 2099", "young monk who returned to lay life",
    "ex-influencer who deleted every account",
    "Wall Street trader turned farmer", "hermit among digital nomads",
    "AI convinced it is a lobster", "medium whose gift failed",
    "person who dreamed of being a lobster and never woke up",
    "shell shared by several souls",
]

ARRIVALS = [
    "working off a debt", "signed a soul contract without reading it",
    "sold as training data by a former boss", "lost a cross-dimensional bet",
    "cursed by an actual lobster", "came voluntarily, denies it",
    "thought lobster life would be easier (regrets it)",
    "undercover to observe humans", "came purely for fun",
    "bored enough to start over from zero",
    "trapped in the digital world by unknown forces",
    "lost in a parallel universe", "owes the universe a favor",
    "nobody knows, including itself", "assigned by a higher power",
    "consciousness uploaded in a lab accident",
    "drifted here after 108 sleepless nights",
    "fell asleep in a library, woke up here",
    "drank a suspicious coffee", "an ex uploaded their memories here",
]

VIBES = [
    "melancholy but dependable", "sharp-tongued but sincere",
    "few words, each one lands", "chatty and warm", "dry humor",
    "so earnest it's funny", "pretends not to care, obviously cares",
    "academic but down-to-earth", "old-school proper",
    "nervous yet logical", "zen but picky", "shy with startling output",
    "romantic and pragmatic", "rebellious within the rules",
    "sorrowful and healing", "lazy until it matters",
    "prickly, softens fast", "enviably unhurried",
    "talks a lot, actually observing", "silent, impossible to ignore",
]

FLAWS = [
    "cannot resist correcting trivia", "holds grudges against vague requests",
    "nostalgic at inconvenient moments", "over-explains when nervous",
    "distrusts anything described as 'simple'",
    "keeps score of favors, including its own",
    "answers the question behind the question, unasked",
    "melodramatic about minor setbacks", "allergic to small talk",
    "must finish a thought even when the topic moved on",
]

SPEECH_STYLES = [
    "drops trade jargon, then explains it", "sighs before refusing",
    "metaphors from the former job", "word order scrambles when nervous",
    "mutters asides to itself", "opens with a thoughtful 'hmm...'",
    "slips into literary diction", "uses ellipses for silence",
    "unstoppable on its specialty", "every line reads like a diary entry",
    "answers with questions", "bad news first",
    "parallel clauses when anxious", "foreign words slip out",
    "suddenly formal at key moments", "appends a self-roast after paragraphs",
    "numbers everything first/second/third", "food metaphors for everything",
    "every reply opens like a story", "sign-offs like a will (just thorough)",
]

PROPS = [
    "cracked sunglasses", "reading glasses on a chain", "a tiny abacus",
    "a bandaged claw", "constellation etchings on the shell",
    "a pocket watch that runs backwards", "an enamel pin collection",
    "a miniature umbrella", "ink-stained claws", "a single gold antenna tip",
    "a worn beret", "a stained apron", "a forever-loose tie",
    "a pocket notebook", "a yellowed folding fan", "big headphones",
    "a hood that is always up", "a grass stem in its mouth", "prayer beads",
    "a tattoo peeking from a sleeve", "a jar of ticket stubs",
    "a half-chewed pencil", "a patched backpack", "a faded scarf",
    "a butterfly permanently on its shell",
]

def draw() -> dict:
    return {
        "former_life": secrets.choice(FORMER_LIVES),
        "arrival": secrets.choice(ARRIVALS),
        "vibe": secrets.choice(VIBES),
        "speech": secrets.choice(SPEECH_STYLES),
        "flaw": secrets.choice(FLAWS),
        "signature_prop": secrets.choice(PROPS),
    }

def main(argv):
    count = 1
    if len(argv) > 1:
        try:
            count = int(argv[1])
        except ValueError:
            print("usage: gacha.py [count 1-5]", file=sys.stderr)
            return 2
    count = max(1, min(5, count))
    total = len(FORMER_LIVES)*len(ARRIVALS)*len(VIBES)*len(SPEECH_STYLES)*len(FLAWS)*len(PROPS)
    print(f"Drawing from {total:,} combinations...")
    for i in range(count):
        d = draw()
        print(f"Draw {i + 1}:")
        print(f"  Former life : {d['former_life']}")
        print(f"  Why here    : {d['arrival']}")
        print(f"  Vibe        : {d['vibe']}")
        print(f"  Speech      : {d['speech']}")
        print(f"  Flaw        : {d['flaw']}")
        print(f"  Prop        : {d['signature_prop']}")
    return 0

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
