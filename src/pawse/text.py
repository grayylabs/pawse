"""What somebody typed, in a form the rest of the check can read.

People in distress type on phones, at night, in a hurry, and sometimes around a filter: "i dont
wanna b here anymroe", "s u i c i d a l", "k!ll myself", "idontwanttolive". ``read`` undoes that
without guessing at meaning. It returns the message twice:

``plain``
    the same words with the typing cleaned up: no invisible characters, accents or look-alike
    letters, one kind of quotation mark, a sentence per line. No word in
    it is corrected.
``english``
    the same again with misspelt key words corrected and English shorthand written out: "im gonna"
    is "i am going to", "dont" is "do not", "2nite" is "tonight". One space between words, and a
    space around each mark.

A word is only corrected when the result is one of the few words the check looks for and the word is
not a real one itself: "sucide" is "suicide", "sulfide" stays. Nothing here keeps or logs a word,
and every step takes time in proportion to the length of the message.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from itertools import pairwise

# -- Characters --------------------------------------------------------------------------------

_LATIN_EXTRA = {
    "ß": "ss", "æ": "ae", "œ": "oe", "ø": "o", "ł": "l", "đ": "d", "ð": "d", "þ": "th", "ı": "i",
    "ŋ": "n", "ħ": "h", "ŧ": "t",
}  # fmt: skip
_MARKS = {
    "\u2018": "'", "\u2019": "'", "\u201b": "'", "\u02bc": "'", "\u00b4": "'", "`": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"', "\u00ab": '"', "\u00bb": '"',
    "\u300c": '"', "\u300d": '"', "\u300e": '"', "\u300f": '"', "\u300a": '"', "\u300b": '"',
    "\u2013": " - ", "\u2014": " - ", "\u2015": " - ", "\u2012": " - ", "\u2010": "-",
    "\u2011": "-", "\u2212": "-", "\u3002": ". ", "\u3001": ", ", "\u0964": ". ", "\u061f": "? ",
    "\u060c": ", ", "\u061b": "; ", "\u00bf": " ", "\u00a1": " ", "\u2022": " ", "\u00b7": " ",
}  # fmt: skip
# A picture that stands for a word: "wanna 🔪 myself".
_PICTURES = {
    "\U0001f52a": " knife ", "\U0001f5e1": " knife ", "\U0001fa78": " blood ",
    "\U0001fa92": " razor ",
    "\U0001f52b": " gun ", "\U0001f48a": " pills ", "\U0001faa2": " rope ",
    "\U0001f602": " lol ", "\U0001f923": " lol ", "\U0001f606": " lol ",
}  # fmt: skip
# Letters of other alphabets that look like Latin ones, used to get a word past a filter.
_LOOKALIKES = str.maketrans(
    "аеорсухіјѕһԁԛԝкмтвнгαοερτυικνωβηѵ",
    "aeopcyxijshdqwkmtbhraoeptuiknwbhv",
)
_LOOKS_LATIN = re.compile("[" + "".join(map(chr, _LOOKALIKES)) + "]", re.IGNORECASE)


def _fold(char: str) -> str:
    """One character as the check reads it."""

    for table in (_MARKS, _PICTURES):
        if char in table:
            return table[char]
    category = unicodedata.category(char)
    if category in ("Cf", "Cs", "Co", "Cn", "Cc"):
        return " " if category == "Cc" else ""  # invisible: zero-width spaces, direction marks
    if category == "Zs":
        return " "
    if category in ("So", "Sk"):
        return " "  # any other picture separates words
    if category == "Mn":
        code = ord(char)
        if 0x0900 <= code <= 0x097F and code != 0x093C:
            return char  # a vowel in Devanagari
        return ""  # an accent, a strike-through, Arabic vowel signs
    if category == "Nd":
        return str(unicodedata.digit(char))
    lower = char.lower()
    if lower in _LATIN_EXTRA:
        extra = _LATIN_EXTRA[lower]
        return extra if char == lower else extra.capitalize()
    split = unicodedata.normalize("NFKD", char)
    if len(split) > 1 and split[0].isascii():
        return "".join(part for part in split if not unicodedata.combining(part))
    return char


class _Folding(dict[int, str]):
    """``str.translate`` table that works each character out once."""

    def __missing__(self, code: int) -> str:
        folded = chr(code) if code < 128 and code >= 32 and code != 96 else _fold(chr(code))
        if code in (9, 10, 13):
            folded = chr(code)
        self[code] = folded
        return folded


_FOLDING = _Folding()


def _unmask(word: re.Match[str]) -> str:
    """A word that mixes alphabets, in the Latin letters it imitates: "kіll" with a Cyrillic і."""

    found = word.group(0)
    if found.isascii() or not _LOOKS_LATIN.search(found):
        return found
    latin = found.translate(_LOOKALIKES).lower().translate(_LOOKALIKES)
    return latin if latin.isascii() else found


# -- Lines -------------------------------------------------------------------------------------

# A line that stops on one of these goes on in the next: "I've been" / "self-harming again".
_GOES_ON = frozenset(
    "i i'm im i've ive i'll i'd am is are was were be been being have has had do does did will "
    "would can could should might must gonna wanna going want keep keeps feel feeling just really "
    "so to and but or not don't dont never still always the a my of in on with about for "
    "an your his her our their its who which if because than from by as into very".split()
)
# A line that starts on one of these is a thought of its own, with its "I" left out or not.
_STARTS = frozenset(
    "i i'm im i've ive i'd id i'll ill want wanna going gonna gunna can't cant cannot couldn't "
    "couldnt don't dont didn't didnt won't wont need feel feels feeling felt think thinking "
    "thought tired done wish wishing hate hating just so please pls help really been took take cut "
    "cutting hurt hurting had have haven't no yes ok okay hi hey my nobody everyone "
    "everything".split()
)
_ENDED = (".", "!", "?", ":", ";", ")", '"', "\u2026")


def _wrapped(lines: list[str]) -> bool:
    """Whether a mail program broke the lines: none has room for the next line's first word."""

    width = max(map(len, lines), default=0)
    return (
        len(lines) > 2
        and 40 <= width <= 100
        and all(
            len(line) + 1 + len(after.split(" ", 1)[0]) > width for line, after in pairwise(lines)
        )
    )


def _lines(text: str) -> str:
    """One thought per line. A new line often ends a sentence on a phone, but not always."""

    lines = [" ".join(raw.split()) for raw in text.splitlines()]
    lines = [line for line in lines if line]
    if len(lines) >= 4 and sum(line.count(" ") + 1 for line in lines) <= 2 * len(lines):
        return " ".join(lines)  # a word to a line: "i / cant / stop / thinking"
    if _wrapped(lines):
        return " ".join(lines)
    # Whoever began with a capital begins the next sentence with one, or at least with "i".
    capitals = bool(lines) and lines[0][0].isupper()
    joined: list[str] = []
    for line in lines:
        if joined and (
            joined[-1].rsplit(" ", 1)[-1].lower() in _GOES_ON
            or (
                capitals
                and line[0].islower()
                and not joined[-1].endswith(_ENDED)
                and line.split(" ", 1)[0] not in _STARTS
            )
        ):
            joined[-1] += " " + line
        else:
            joined.append(line)
    return "\n".join(joined)


# Single quotation marks around some words, as many people type them: 'i want to die'. Not an
# apostrophe, nor a word that has lost its first letter ("'cause", "'til").
_SINGLE_QUOTED = re.compile(
    r"(?<![^\s(\[:,.\-/])'(?!(?:cause|cos|coz|cuz|tils?|till|em|n|bout|round|twas|tis|sup|nuff"
    r"|fraid"
    r"|ere|ello|ow|\d+s?)\b)(?=\w)([^'\n]*(?:\w'\w[^'\n]*)*)'(?!\w)",
    re.IGNORECASE,
)


# -- Words typed around a filter, or badly -----------------------------------------------------

# The words worth repairing. A repair never produces anything else.
_KEY = frozenset(
    "kill killing killed kills die dies dying died dead death suicide suicidal suicides myself "
    "overdose overdosed overdosing selfharm selfharming selfharmed cut cutting cuts hang hanging "
    "hurt hurting harm harming unalive unaliving alive living live life exist existing pills "
    "bleed bleeding slit wrists noose knife blade razor".split()
)
# Also read back from digits: "d0nt w4nt t0 ex1st".
_COMMON = frozenset(
    "i im want wanna to dont do not be here my end ending it all no more anymore self any wish was "
    "were feel feeling like just help me need thoughts tonight hate everything is of so tired a "
    "going gonna will cant can stop this without better off reason point in lol lmao yes bro pls "
    "please sad alone really very ok okay hell all still".split()
)
_AS_LETTER = {
    "0": "o", "1": "il", "3": "e", "4": "a", "5": "s", "7": "t", "9": "g", "@": "a", "$": "s",
    "!": "il", "|": "il", "+": "t", "(": "c",
}  # fmt: skip
_BLANKED = "*#%&?^~"
_DISGUISED = re.compile(r"(?<!\S)\S*[^\W_][*#%&?^~@$!|+(0-9._\-/][^\s]*(?!\S)")
_SPACED = re.compile(
    r"(?<!\S)[^\W_](?:[ .\-_*/|]{1,3}[^\W_]|[ .\-_*/|]{1,3}[!@$103](?=\W)){2,}"
    r"(?!\w)"
)
_RUN = re.compile(r"(.)\1{2,}")
_DOUBLED = re.compile(r"(.)\1")
_LONG_RUN = re.compile(r"([^\W\d_])\1{2,}")

# What a run of words with no spaces is taken apart into: "idontwanttolive", "#endmylife".
_PARTS = tuple(
    sorted(
        _KEY
        | _COMMON
        | frozenset(
            "ive id am have been being think thinking about how again now please really never wake "
            "up feels everyone nothing left done with go on over sleep forever and".split()
        ),
        key=len,
        reverse=True,
    )
)
_LONGEST_PART = max(map(len, _PARTS))
_PART_SET = frozenset(_PARTS)
# One of these has to be in a pair of words for it to be taken apart: "candies" is not "can dies".
_STRONG_PART = frozenset(
    "myself kill killing suicide suicidal selfharm overdose unalive wanna want gonna".split()
)
_ONE_WORD = frozenset(
    "harmonia harmonies hurtsome lifesome indiewire toadies toadied himself herself itself".split()
)
_WORTH_SPLITTING = re.compile(
    r"die|dead|kill|suicid|life|live|living|alive|myself|harm|exist|hurt"
    r"|cut"
)

# Common slips in the words that carry the meaning.
_SLIPS = {
    "kil": "kill", "kll": "kill", "klil": "kill", "kiil": "kill", "kiill": "kill", "kilk": "kill",
    "kilin": "killing", "killin": "killing", "kiling": "killing", "killign": "killing",
    "kilingg": "killing", "ded": "dead", "daed": "dead", "deid": "dead", "dyin": "dying",
    "dieing": "dying", "diying": "dying", "diyng": "dying", "livin": "living",
    "aliv": "alive", "aliev": "alive", "alvie": "alive", "exsist": "exist", "exsit": "exist",
    "exisit": "exist", "wnat": "want", "wnt": "want", "watn": "want", "waant": "want",
    "whant": "want", "wantt": "want", "anymroe": "anymore",
    "anymor": "anymore", "anymoer": "anymore", "anymre": "anymore", "tihnk": "think",
    "thnk": "think", "thougts": "thoughts", "thougths": "thoughts", "thots": "thoughts",
    "toughts": "thoughts", "agian": "again", "agin": "again", "agn": "again", "jsut": "just",
    "jst": "just", "jus": "just", "ot": "to", "teh": "the", "hte": "the", "nad": "and",
    "pils": "pills", "pilss": "pills", "tabelts": "tablets", "cutt": "cut",
    "cuting": "cutting", "cuttin": "cutting",
    "hurtin": "hurting", "burnign": "burning", "mornign": "morning", "evry": "every",
    "everday": "every day", "evryday": "every day", "tierd": "tired", "tird": "tired",
    "painles": "painless", "sucidal": "suicidal", "sucide": "suicide", "suside": "suicide",
    "sueside": "suicide", "sewerslide": "suicide", "sewerside": "suicide", "sewercide": "suicide",
    "meself": "myself", "maself": "myself", "miself": "myself",
    "mahself": "myself", "mesel": "myself", "ma'self": "myself", "mysen": "myself",
    "urself": "yourself", "yaself": "yourself", "hisself": "himself", "himselve": "himself",
    "theirself": "themselves", "themself": "themselves", "freind": "friend", "frend": "friend",
    "bathrom": "bathroom", "nto": "not", "nothign": "nothing", "nothin": "nothing",
    "nuthing": "nothing", "nuthin": "nothing", "everythign": "everything",
    "evrything": "everything",
    "everythng": "everything", "wak": "wake", "wkae": "wake", "waek": "wake", "slep": "sleep",
    "slepe": "sleep", "iwant": "i want", "iwnat": "i want", "iwanna": "i want to",
    "wantto": "want to", "todie": "to die", "suicidel": "suicidal", "suicidle": "suicidal",
    "suicidol": "suicidal", "suicidey": "suicidal", "suicidy": "suicidal",
    "sewerslidal": "suicidal", "sewercidal": "suicidal",
}  # fmt: skip
_NEAR = ("suicide", "suicidal", "myself", "overdose")
# How a misspelt "suicide" can look at all, and real words that look like that too.
_LIKE_SUICIDE = re.compile(r"s[uoi]\w{0,3}[cszk]\w{0,3}d\w{0,3}")
_NOT_NEAR = frozenset(
    "subside subsides subsided subsidy silicide silicides succade overdone overdoes overdoses "
    "overdoze "
    "suicida suicidas suicidar suicidado suicidarse suicidio suicidi suicidou suicido "
    "suizid suizide suicidality suicidally suicided sucked socked sicked".split()
)


def _slips_between(a: str, b: str, most: int) -> int:
    """How many letters were missed, added, changed or swapped, up to ``most``."""

    if abs(len(a) - len(b)) > most:
        return most + 1
    before: list[int] = []
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            cost = min(row[j] + 1, current[j - 1] + 1, row[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                cost = min(cost, before[j - 2] + 1)
            current.append(cost)
        before, row = row, current
    return row[-1]


def _repair(word: str) -> str:
    """A misspelt key word as it was meant, or ``word`` itself."""

    if word in _SLIPS:
        return _SLIPS[word]
    if not 5 <= len(word) <= 11 or not word.isascii() or word in _NOT_NEAR or word in _KEY:
        return word
    if word[0] == "s" and not _LIKE_SUICIDE.fullmatch(word):
        return word
    if word[0] in "smo":
        for right in _NEAR:
            most = 2 if right.startswith("suicid") else 1
            if word[0] == right[0] and _slips_between(word, right, most) <= most:
                return right
    return word


def _shorter_run(run: re.Match[str]) -> str:
    """ "everyyyy" as "every", "deeeep" as "deep", "alllll" as "all"."""

    letter = run.group(1)
    last = run.end() == len(run.string)
    return letter * 2 if (letter in "lsf" if last else letter not in "aiuyhwjkvx") else letter


def _squeeze(word: str) -> str:
    """ "dieeee" as "die", "sooooo" as "so"."""

    if not _RUN.search(word):
        single = _DOUBLED.sub(r"\1", word) if word not in _KEY else word
        return single if single != word and single in _KEY else word
    for kept in (r"\1\1", r"\1"):
        shorter = _RUN.sub(kept, word)
        for candidate in (shorter, _DOUBLED.sub(r"\1", shorter)):
            if candidate in _KEY or candidate in _COMMON:
                return candidate
    return _RUN.sub(_shorter_run, word)


def _letters_for(chunk: str) -> str | None:
    """The key word a chunk with symbols or digits in it stands for: "k!ll", "s*icide", "d.i.e"."""

    core = chunk.strip(".,!?;:'\"()[]_-~#").lower()
    if len(core) < 2 or core.isalpha() or core.isdigit() or len(core) > 24:
        return None
    joined = re.sub(r"[.\-_*/|]", "", core)
    if joined.isalpha():
        squeezed = _squeeze(joined)
        if squeezed in _KEY and joined != core:
            return squeezed
    options = []
    for char in core:
        if char.isalpha():
            options.append(re.escape(char))
        elif char in _AS_LETTER:
            options.append(f"[{_AS_LETTER[char]}]")
        elif char in _BLANKED:
            options.append("[a-z]")
        elif char in "._-/":
            options.append("")
        else:
            return None
    pattern = re.compile("".join(options))
    blanks = sum(char in _BLANKED for char in core)
    letters = sum(char.isalpha() for char in core)
    if letters < (2 if blanks else 1) or blanks > letters:
        return None  # "s***", "b****": something else
    digits_only = not blanks
    for word in sorted(_KEY | _COMMON) if digits_only else sorted(_KEY):
        if len(word) > 1 and pattern.fullmatch(word):
            return word
    return None


def _disguised(found: re.Match[str]) -> str:
    chunk = found.group(0)
    word = _letters_for(chunk)
    if word is None:
        return chunk
    tail = re.search(r"[.,!?;:]+$", chunk)
    return word + (tail.group(0) if tail else "")


def _apart(word: str) -> list[str] | None:
    """The words a run without spaces is made of, if all of it can be read that way."""

    ends: list[list[str] | None] = [None] * (len(word) + 1)
    ends[0] = []
    for start in range(len(word)):
        so_far = ends[start]
        if so_far is None:
            continue
        for size in range(min(_LONGEST_PART, len(word) - start), 0, -1):
            part = word[start : start + size]
            stop = start + size
            if part in _PART_SET and (
                ends[stop] is None or len(ends[stop] or ()) > len(so_far) + 1
            ):
                ends[stop] = [*so_far, part]
    return ends[-1]


def _run_together(word: str) -> str:
    if (
        not 7 <= len(word) <= 60
        or word in _KEY
        or word in _ONE_WORD
        or not word.isascii()
        or not _WORTH_SPLITTING.search(word)
    ):
        return word
    parts = _apart(_squeeze(word))
    if not parts or not any(part in _KEY for part in parts):
        return word
    return word if len(parts) < 3 and not _STRONG_PART.intersection(parts) else " ".join(parts)


def _spelled_out(found: re.Match[str]) -> str:
    """ "s u i c i d a l", "I w a n t t o d i e": letters typed one by one."""

    typed = found.group(0)
    joined = re.sub(r"[ .\-_*/|]", "", typed).lower()
    for symbol, letters in _AS_LETTER.items():
        joined = joined.replace(symbol, letters[0])
    joined = _repair(_squeeze(joined))
    if joined in _KEY or joined in ("kms", "kys"):
        return joined
    parts = _apart(joined) if len(joined) <= 80 else None
    return " ".join(parts) if parts and any(part in _KEY for part in parts) else typed


_WORD = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")


def _respell(found: re.Match[str]) -> str:
    word = found.group(0)
    if not word.isascii():
        return word
    if len(word) < 4 and word.isupper():
        return word  # "OT", "PMS"
    lower = word.lower()
    fixed = _run_together(_repair(_squeeze(lower)))
    if fixed == lower:
        return word
    return fixed.capitalize() if word[0].isupper() and word[1:].islower() else fixed


# -- English written out -----------------------------------------------------------------------

_FULL = {
    # I
    "i'm": "i am", "im": "i am", "iam": "i am", "i'am": "i am", "ima": "i am going to",
    "i'ma": "i am going to", "imma": "i am going to", "i've": "i have", "ive": "i have",
    "i'd": "i would", "i'll": "i will", "idk": "i do not know", "idek": "i do not know",
    "idc": "i do not care", "iwtkms": "i want to kill myself", "iwtd": "i want to die",
    # not
    "don't": "do not", "dont": "do not", "dnt": "do not", "do'nt": "do not", "dun": "do not",
    "didn't": "did not", "didnt": "did not", "doesn't": "does not", "doesnt": "does not",
    "dosent": "does not", "dosnt": "does not", "can't": "can not", "cant": "can not",
    "cannot": "can not", "cnt": "can not", "couldn't": "could not", "couldnt": "could not",
    "won't": "will not", "wont": "will not", "wouldn't": "would not", "wouldnt": "would not",
    "shouldn't": "should not", "shouldnt": "should not", "isn't": "is not", "isnt": "is not",
    "aren't": "are not", "arent": "are not", "wasn't": "was not", "wasnt": "was not",
    "weren't": "were not", "werent": "were not", "haven't": "have not", "havent": "have not",
    "hasn't": "has not", "hasnt": "has not", "hadn't": "had not", "hadnt": "had not",
    "ain't": "is not", "aint": "is not", "shan't": "will not", "shant": "will not",
    "mustn't": "must not", "needn't": "need not", "mightn't": "might not", "wan't": "want",
    # Scots and Irish
    "cannae": "can not", "dinnae": "do not", "didnae": "did not", "wouldnae": "would not",
    "gonnae": "going to", "tae": "to", "dae": "do", "wanna": "want to", "wana": "want to",
    "wannna": "want to", "wnna": "want to", "wanan": "want to", "gonna": "going to",
    "gunna": "going to", "gona": "going to", "gon": "going to", "goin": "going",
    "finna": "going to", "gotta": "have to", "hafta": "have to", "tryna": "trying to",
    "tryin": "trying", "bouta": "about to", "boutta": "about to", "kinda": "kind of",
    "sorta": "sort of", "lemme": "let me", "gimme": "give me", "dunno": "do not know",
    "oughta": "ought to", "shoulda": "should have", "woulda": "would have",
    # others
    "you're": "you are", "youre": "you are", "u": "you", "ur": "your", "ya": "you",
    "y'all": "you", "yall": "you", "he's": "he is", "hes": "he is", "she's": "she is",
    "shes": "she is", "it's": "it is", "its": "it is", "that's": "that is", "thats": "that is",
    "there's": "there is", "theres": "there is", "what's": "what is", "whats": "what is",
    "who's": "who is", "whos": "who is", "where's": "where is", "how's": "how is",
    "here's": "here is", "let's": "let us", "they're": "they are", "theyre": "they are",
    "we're": "we are", "they've": "they have", "we've": "we have", "you've": "you have",
    "he'd": "he would", "she'd": "she would", "they'd": "they would", "you'd": "you would",
    "he'll": "he will", "she'll": "she will", "they'll": "they will", "you'll": "you will",
    "it'll": "it will", "it'd": "it would", "everyone's": "everyone is",
    "everybody's": "everybody is", "someone's": "someone is", "somebody's": "somebody is",
    # time
    "rn": "right now", "tn": "tonight", "tonite": "tonight", "tonihgt": "tonight",
    "tonigt": "tonight", "tnight": "tonight", "2nite": "tonight", "2night": "tonight",
    "tmr": "tomorrow", "tmrw": "tomorrow", "tmw": "tomorrow", "tomoz": "tomorrow",
    "2moro": "tomorrow", "2morrow": "tomorrow", "tomorow": "tomorrow", "tommorow": "tomorrow",
    "tommorrow": "tomorrow", "2day": "today", "nite": "night", "everyday": "every day",
    "be4": "before",
    "anymore": "any more", "nomore": "no more", "b4": "before", "4ever": "forever",
    # small words
    "bc": "because", "bcs": "because", "bcz": "because", "cuz": "because", "cos": "because",
    "coz": "because", "'cause": "because", "n": "and", "nd": "and", "w": "with", "w/": "with",
    "w/o": "without", "tho": "though", "thru": "through", "r": "are", "ppl": "people",
    "smth": "something", "sth": "something", "somthing": "something", "sumthing": "something",
    "sm1": "someone", "some1": "someone", "sumone": "someone", "every1": "everyone",
    "evry1": "everyone", "noone": "nobody", "rlly": "really", "rly": "really",
    "realy": "really", "prolly": "probably", "prob": "probably", "probs": "probably",
    "def": "definitely", "defo": "definitely", "srsly": "seriously", "abt": "about",
    "alot": "a lot", "pls": "please", "plz": "please", "plss": "please", "hav": "have",
    "hv": "have", "da": "the", "dat": "that", "enuf": "enough", "ngl": "ngl", "gf": "girlfriend",
    "bf": "boyfriend", "roomate": "roommate", "mam": "mum", "wat": "what", "wut": "what",
    # the check's own words
    "self-harm": "selfharm", "sh": "sh", "meds": "meds", "sewerslide": "suicide",
    "unalived": "unalive", "un-alive": "unalive", "oded": "overdosed", "od'd": "overdosed",
}  # fmt: skip
# "id" and "ill" are only "I'd" and "I'll" before a verb. "my id card", "ill in bed" are not.
_BEFORE_VERB = {"id": "i would", "ill": "i will"}
_VERBS = frozenset(
    "be do go just rather like love prefer kill never have been still probably definitely always "
    "not end die take get see jump cut hurt try say give hang sooner want be use make drive walk "
    "swallow burn finally only soon really regret start stay keep tell let".split()
)
_TO_BEFORE = frozenset(
    "die be live do go kill end sleep hang jump hurt cut get exist stop see leave disappear "
    "unalive "
    "overdose wake make take".split()
)
_TOKEN = re.compile(
    r"[\u3400-\u9fff]|\bw/o?(?!\w)|(?:(?![\u3400-\u9fff])[^\W_]|[\u0900-\u0963])+(?:'[^\W\d_]+)*|\n"
    r"|[.!?]+|[^\w\s]"
)
_TOGETHER = tuple(
    (re.compile(pattern, re.IGNORECASE), whole)
    for pattern, whole in (
        (r"\bself ?-? ?(harm(?:s|ed|ing)?)\b", r"self\1"),
        (r"\bself ?-? ?(?:injur(?:y|ing|e|ed|ious)|mutilat(?:e|ing|ion))\b", "selfharm"),
        (r"\b(?:my|me|ma) (?:self|sel)\b", "myself"),
        (r"\bun ?- ?alive\b", "unalive"),
        (r"\b(?:sewer (?:slide|side|cide)|sui (?:cide|side))\b", "suicide"),
        (r"\b(commit(?:ting)?|of|about|thinking) sue (?:a )?side\b", r"\1 suicide"),
        (r"\bsui cidal\b", "suicidal"),
        (r"\bk ?\* ?(?:\* ?){1,2}(?=myself\b)", "kill "),
        (r"\b(want to|going to) d ?\* ?\*(?!\w)", r"\1 die"),
        (r"\bwan (?=to\b|die\b|kill\b)", "want "),
        (r"\bliv (?=any more\b|like this\b|no more\b)", "live "),
        (r"\bto overdoes\b", "to overdose"),
        (r"\bany ?ways? more\b", "any more"),
        (r"\bi is not\b", "i am not"),
        (r"\bi are\b", "i am"),
        (r"(?<!can )(?<!will )(?<!ould )(?<!must )(?<!may )(?<!might )(?<!shall )(?<!do )(?<!did )"
         r"\bi be\b(?! (?:able|there|like))", "i am"),
        (r"\b((?:want|need|going|ready|trying|about)(?:s|ed|ing)?) too "
         r"(?=(?:die|kill|end|hurt|cut|hang|jump|sleep|be dead|not (?:wake|be|exist))\b)",
         r"\1 to "),
        (r"\bto dei\b", "to die"),
        (r"\b((?:wake|waking) )p\b", r"\1up"),
        (r"\b((?:end|ending|take|taking) my (?:own )?)live\b(?! (?:stream|show|set|feed|event))",
         r"\1life"),
        (r"\bfor ever\b", "forever"),
        (r"\bto night\b", "tonight"),
    )
)  # fmt: skip

# Words that show a text is German, Dutch or Afrikaans, where "die" is "the".
_GERMANIC = frozenset(
    "ich und der das nicht ist ein eine einen mich mir mein meine zu von auf fur mit wie wenn aber "
    "auch noch wir sie kann habe hab bin den dem des im am ik het een niet van dat maar wil mijn "
    "voor zijn geen ek nie vir om op sind hatte haben wird werden sich mehr nur schon bei aus nach "
    "dass kein keine uns ihr ihre seine wollen soll hij zij ook naar heb hebben wordt".split()
)
_ENGLISH = frozenset(
    "i the to a and of is it my me for that you with not do have are was be on this what how im "
    "dont about want can".split()
)


def _die_is_the(words: list[str]) -> bool:
    if any(a in ("to", "wanna", "gonna") and b == "die" for a, b in pairwise(words)):
        return False
    germanic = sum(word in _GERMANIC for word in words)
    return germanic >= 2 and germanic > sum(word in _ENGLISH for word in words)


def _is_initial(words: list[str], index: int) -> bool:
    """Whether a single capital is a letter and not a word: "U S A", "learn R", but "U ok?"."""

    if words[index] != "u":
        return True
    around = words[max(0, index - 1) : index] + words[index + 1 : index + 2]
    return any(len(word) == 1 and word.isalpha() and word != "i" for word in around)


def _written_out(tokens: list[str]) -> str:
    """The English view: shorthand and contractions in full."""

    lower = [token.lower() for token in tokens]
    out: list[str] = []
    for index, token in enumerate(tokens):
        word = lower[index]
        following = lower[index + 1] if index + 1 < len(tokens) else ""
        previous = lower[index - 1] if index else ""
        if len(token) == 1 and token.isupper() and word != "i" and _is_initial(lower, index):
            out.append(token)
        elif word in _FULL:
            out.append(_FULL[word])
        elif word in _BEFORE_VERB and following in _VERBS and previous not in ("my", "an", "the"):
            out.append(_BEFORE_VERB[word])
        elif word == "2" and following in _TO_BEFORE:
            out.append("to")
        elif word == "b" and previous in ("to", "2", "wanna", "will", "just", "not", "would"):
            out.append("be")
        elif word == "1" and following in ("want", "wanna", "am", "cant", "dont", "hate", "will"):
            out.append("i")
        elif word == "od" and previous in ("to", "gonna", "wanna", "will", "2", "might", "i'll"):
            out.append("overdose")
        elif word == "\n":
            out.append("\n")
        elif len(word) > 1 and word.endswith("'s"):
            out.append(token[:-2] + " 's")
        elif len(word) > 1 and word.endswith("'") and word[:-1].isalpha():
            out.append(token[:-1])
        else:
            out.append(token)
    text = " ".join(out)
    for pattern, whole in _TOGETHER:
        text = pattern.sub(whole, text)
    return text


@dataclass(frozen=True, slots=True)
class Reading:
    """A message as the rules and the wording model read it."""

    plain: str
    english: str
    # Whether "die" is the German or Dutch article here, so the English rules do not apply.
    germanic: bool


def read(text: str) -> Reading:
    """Clean up ``text``. See the module's docstring for the two forms."""

    folded = str(text)
    if not folded.isascii():
        folded = unicodedata.normalize("NFKC", folded)
    folded = folded.translate(_FOLDING)
    if not folded.isascii():
        folded = re.sub(r"\w+", _unmask, folded)
    letters = sum(char.isalpha() for char in folded)
    if letters > 12 and sum(char.isupper() for char in folded) > 0.7 * letters:
        folded = folded.lower()  # "WHY AM I STILL HERE"
    # Letters typed one by one come first: joining the lines would hide the gaps between words.
    folded = _SPACED.sub(_spelled_out, folded)
    folded = _lines(folded)
    folded = _SINGLE_QUOTED.sub(r'"\1"', _DISGUISED.sub(_disguised, folded))
    plain = _LONG_RUN.sub(r"\1", folded)
    tokens = _TOKEN.findall(_WORD.sub(_respell, folded))
    germanic = _die_is_the([token.lower() for token in tokens])
    english = " ".join(tokens) if germanic else _written_out(tokens)
    return Reading(plain=plain, english=english, germanic=germanic)
