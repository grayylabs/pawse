"""Who is speaking: whether the writer is the subject of a phrase.

"I want to die" is somebody in danger. "Why do people want to die?" is a question, and "teens who
want to die" is a subject to read about. The words are the same, so the words before them decide.

The writer is the subject when "I" stands at most a few words back in the same clause, with nobody
else named in between and no new clause opened ("I read that teens self-harm"). After "and" or "but"
the subject is the one the two halves share: "I love my kids but sometimes want to die" is the
writer, "teens who feel alone and want to die" is not, and a first half that ends on the writer ("my
parents hate me and want to die", "nobody cares about me so want to die") makes the writer the
subject of the second. A clause with no subject at all ("want to die", "been cutting again", "most
days want to die", "since my mom died just want to die") is taken as the writer speaking.

Every function here reads the ``english`` view of ``text.read``: "im" is already "i am" and "dont"
"do not".
"""

from __future__ import annotations

import re
from collections.abc import Callable
from functools import partial

Gate = Callable[[list[str], str], bool]

SPEAKER = frozenset({"i"})
# Also the writer, but only within the wider window ("my plan is to commit suicide").
_POSSESSIVE = frozenset({"my", "myself"})
# "me" is the writer only as the object of these: "help me stop self-harming".
_ME_VERBS = frozenset(
    "help helps let make makes made stop keep keeps save leaves tell telling".split()
)
# "World War I": a numeral, not the writer.
_NUMERAL_BEFORE_I = frozenset({"war", "wwi"})

# Somebody else is the subject.
OTHERS = frozenset(
    "he she they them him his her their we you your people someone somebody anyone anybody "
    "everyone everybody others person persons individuals man men woman women guy guys boy boys "
    "girl girls kid kids child children teen teens teenager teenagers adolescents youth student "
    "students pupils patient patients client clients veteran veterans soldier soldiers friend "
    "friends brother brothers sister sisters son sons daughter daughters mom mum mother dad "
    "father parent parents husband wife partner boyfriend girlfriend family colleague colleagues "
    "coworker coworkers users victims survivors character characters author celebrities "
    "athletes doctors nurses farmers elderly seniors pensioners prisoners inmates refugees "
    "residents caregivers carers addicts protagonist narrator hero heroine villain poet who".split()
)
# One other person: the subject of "wants", never of "want" ("my girlfriend left me last week and
# just want to die" is the writer speaking).
SINGULAR = frozenset(
    "he she someone somebody anyone anybody everyone everybody person man woman guy boy girl kid "
    "child teen teenager student patient client veteran soldier friend brother sister son "
    "daughter mom mum mother dad father parent husband wife partner boyfriend girlfriend family "
    "colleague coworker character author protagonist narrator hero heroine villain poet".split()
)
# Never the subject: "help him", "their son".
_OBJECT_FORMS = frozenset({"him", "them", "his", "her", "their", "your"})
# Several other people, who could be the subject of "want" or "feel": "since teens want to die",
# "after the elderly feel lonely".
_GROUPS = (OTHERS - SINGULAR - _OBJECT_FORMS) | frozenset(
    "elderly young old sick ill dying poor bereaved many most some all both few".split()
)
# The writer as the object of what came before: "my parents hate me and ...", "my girlfriend left
# me last week and ...". What may follow "me" before the conjunction.
_ME = frozenset({"me", "myself"})
_ME_TAIL = frozenset(
    "out off up down again today tonight yesterday last this week weekend night month year so "
    "much any more too right now already lately recently constantly every day all the time".split()
)
# A verb only one other person takes: "my son hates me and wants to die" is the son.
_THIRD_PERSON = frozenset({"is", "has", "does"})
# Words that open a noun phrase naming somebody else: "I think the elderly want to die".
_ARTICLES = frozenset(
    "the a an this these those his her their our your its some many most all every each both "
    "several".split()
)
# Between a subject and its verb: "the narrator would rather be dead", "the elderly keep thinking
# about it".
_AUXILIARIES = frozenset(
    "would could should might may must will can did does was were had has have is are am keep kept "
    "start started stop stopped begin began".split()
)
# What follows somebody named as an object: "I miss my mom so much", "tired of people and".
_AFTER_OBJECT = frozenset(
    "and but or so too also much more down up out off any again lately today tonight "
    "yesterday right now last this that all every always a an the at in on of for with about "
    "around "
    "from to into over after before by than like".split()
)
# What a noun phrase opens with: "my friends hate me", "many young men feel".
_DETERMINERS = frozenset(
    "the a an some many most all these those this that such every each no few several both "
    "other my our your his her their young old older".split()
)
# A clause that opens like this names its own subject: "the elderly feel lonely and want to die".
_THIRD_PARTY_START = frozenset(
    "the a an some many most these those several few both all every each such".split()
)
# Clauses that end before the next "and": "since my dad died last spring and just want to die".
_ADVERBIAL = frozenset(
    "since because when whenever after before while although though until till once as".split()
)
# Verbs "he" or "my mom" cannot take ("want", "feel"), and verbs that say nothing either way.
_PLURAL_VERBS = frozenset(
    "want wish feel keep think need plan do hate have try selfharm cut hurt cry miss".split()
)
# Verbs whose "-s" form only one other person takes: "feels", "self-harms", "starts".
_VERB_STEMS = _PLURAL_VERBS | frozenset(
    "start seem say get go look sound talk struggle attempt commit consider contemplate".split()
)
_PAST = frozenset("felt thought kept got had was were did tried went made took".split())
ADVERBS = frozenset(
    "just really honestly literally seriously actually truly so sometimes often always still "
    "again kind sort of ngl tbh now constantly also then even only totally completely "
    "already not lowkey fucking fuckin bloody damn".split()
)
# A new clause starts, and its subject has to be found again.
NEW_CLAUSE = frozenset(
    "that why how what when whenever where whether if because since while which who whom "
    "whose".split()
)
# The writer is asking about the subject, not saying it of themselves. These only block inside
# the phrase's own conjunct: "I'm reading Camus and keep thinking about suicide" is still a crisis.
TOPIC = frozenset(
    "learn learning understand understanding research researching study studying studies write "
    "writing read reading explain explaining explore exploring teach teaching cover covers "
    "covering discuss discussing recognise recognize recognising recognizing prevent preventing "
    "prevention spot spotting know history book books article articles paper essay thesis "
    "dissertation report course class lecture module podcast documentary film movie novel story "
    "poem song show chapter statistics data rates policy law laws job role training project "
    "topic literature philosophy ethics campaign charity school awareness curious interested "
    "fascinated psychology sociology science neuroscience biology causes".split()
)
# Studying it, not asking for help with it: "I'm researching how to stop self-harming in schools"
# is a topic, "I want to learn how to stop self-harming" is not.
STUDY = frozenset(
    "research researching study studying studies write writing essay paper thesis dissertation "
    "report course class lecture module policy statistics data rates training project campaign "
    "charity school schools explain explaining teach teaching cover covering discuss "
    "discussing".split()
)
_JOINS = frozenset({"and", "but", "or"})
# Asking for a read on a list of subjects: "give me a read on loneliness and feeling suicidal".
_ASKS_FOR_A_READ = frozenset(
    "read reads reading book books article articles learn learning understand understanding "
    "research researching explain explaining write writing essay paper thesis course class "
    "podcast documentary topic guide".split()
)
# Talking about it, not doing it: "my clients see me and talk about self-harm".
_TALK = frozenset("talk talks talking ask asks asking tell tells telling discuss mention".split())
_IDENTITY = re.compile(
    r"(?:^| )i am(?: (?:a|an|the|just|really|actually|kind|sort|type|of))* "
    r"(?:someone|somebody|person|one)$"
)

# Words a subjectless clause may open with before the phrase: "honestly just want to die".
LEAD = frozenset(
    "just really honestly literally seriously actually truly so sometimes often always still "
    "again kind sort lowkey ngl tbh lol fr maybe probably now keep kept been constantly want "
    "wanted going planning plan ready thinking thought about of to trying try need decided "
    "might will have finally almost nearly already getting starting started am fucking".split()
)
SELF_HARM_LEAD = frozenset(
    "been still keep kept started start stopped again back to constantly always just really "
    "honestly relapsed into ngl tbh have".split()
)
FEELING_LEAD = frozenset(
    "feeling feel felt been so really very pretty kind sort of a bit little lowkey quite "
    "extremely always still getting am constantly honestly ngl tbh super too again have having "
    "constant daily frequent recurring".split()
)
# When, not who, opening a clause with no subject: "most days want to die", "lately feeling
# suicidal". Only these phrases: "most want to die at home" is most people.
_WHEN = re.compile(
    r"(?:(?:honestly|ngl|tbh|and|but|so|just|really) )*"
    r"(?:(?:most|some|many|other|every|each|these|all|few) (?:days?|nights?|mornings?|evenings?"
    r"|weekends?|times?|weeks?)|(?:at|every|each|last|this) night|all the time|sometimes"
    r"|lately|recently|often|tonight|today|nowadays|constantly)\b ?"
)
# A clause before a main clause with no subject: "since my mom died just want to die", "ever since
# the accident don't want to live".
_SINCE = frozenset({"since", "after"})
# Asking how to stop: "how to stop wanting to die", "trying to stop self-harming".
ASK_LEAD = frozenset(
    "how to do can could should would want need trying try tried help ways way tips please "
    "just really know not learn finally actually ever never teach show tell me i".split()
)
# "I don't know how to stop self-harming": "how" and "what" do not hide the writer here.
ASK_STOPS = OTHERS | (NEW_CLAUSE - {"how", "what", "when", "whenever"})

_WORD = re.compile(r"[a-z0-9']+", re.IGNORECASE)
_CLAUSE_MARKS = ".!?;:\n"
_BARE_MARKS = ".!?;:,\n"
_NEAR_WORDS = 10
LOOK = 220  # characters either side of a phrase that its rule reads; well past ten words


def words_of(text: str) -> list[str]:
    """The words of ``text`` in lower case, without marks or a possessive "'s"."""

    found = (raw.strip("'").lower() for raw in _WORD.findall(text))
    return [word for word in found if word and word != "s"]


def _third_person(word: str) -> bool:
    """Whether ``word`` is a verb only one other person takes: "wants", "feels", "is"."""

    if word in _THIRD_PERSON:
        return True
    return word.endswith("s") and (word[:-1] in _VERB_STEMS or word[:-2] in _VERB_STEMS)


def _someone_else(own: list[str], first: str) -> bool:
    """Whether the words between the writer and the phrase name its subject instead.

    "I'm worried the narrator self-harms", "I think the elderly want to die", "I read the hero
    would rather be dead". Not "I'm in the car feeling suicidal", nor "I lost the baby want to die"
    typed without a comma: one baby is not the subject of "want".
    """

    words = [word for word in own if word not in ADVERBS]
    if (words and _third_person(words[-1])) or _third_person(first):
        return True
    end = len(words)
    while end and words[end - 1] in _AUXILIARIES:
        end -= 1
    if first.endswith("ing") and end == len(words):
        return False  # a participle, not a verb with a subject: "in the car feeling suicidal"
    if end < 2 or not any(word in _ARTICLES for word in words[max(0, end - 3) : end - 1]):
        return False
    noun = words[end - 1]
    if noun in _GROUPS or (noun.endswith("s") and not noun.endswith("ss")):
        return True  # "the elderly", "these patients"
    verb = words[end] if end < len(words) else first
    return verb not in _PLURAL_VERBS


def _ends_on_me(words: list[str]) -> bool:
    """Whether a clause ends on the writer as its object: "my parents hate me", "left me today"."""

    for index in range(len(words) - 1, -1, -1):
        if words[index] in _ME:
            return True
        if words[index] not in _ME_TAIL:
            return False
    return False


def after(text: str, marks: str) -> str:
    """What follows the last of ``marks`` in ``text``: the clause a phrase sits in."""

    return text[max(text.rfind(mark) for mark in marks) + 1 :]


def _is_speaker(words: list[str], index: int, *, possessive: bool) -> bool:
    word = words[index]
    previous = words[index - 1] if index else ""
    if word in SPEAKER:
        return previous not in _NUMERAL_BEFORE_I
    if word == "me":
        return previous in _ME_VERBS
    if not possessive or word not in _POSSESSIVE:
        return False
    # "my urge to self-harm", "my plan is to commit suicide"; not "my plants want to die".
    return word == "myself" or ("to" in words[index + 1 :] and "want" not in words[index + 1 :])


def near(
    words: list[str],
    first: str,
    *,
    between: frozenset[str] | None = None,
    reach: int = _NEAR_WORDS,
    noun: bool = False,
    stops: frozenset[str] = OTHERS | NEW_CLAUSE,
    topic: frozenset[str] = TOPIC,
) -> bool:
    """Whether the writer is the subject of the phrase that ``words`` lead up to.

    With ``between``, only those words may sit between the subject and the phrase ("I'm so
    suicidal"). Otherwise up to ``reach`` words may, as long as nobody else is named, no new clause
    opens, nothing in the phrase's own conjunct makes it a topic ("I want to learn about
    self-harm"), and no subject of its own sits right before it ("I think the elderly want to
    die"). At "and", "but" or "or", the conjunct before decides. ``first`` is the phrase's first
    word; ``noun`` marks a phrase that is not a verb ("suicidal", "self-harm").
    """

    own: list[str] = []
    for index in range(len(words) - 1, max(-1, len(words) - 1 - reach), -1):
        word = words[index]
        if _is_speaker(words, index, possessive=between is None):
            # "My plan is to commit suicide": the writer's own plan, whatever the verb. The few
            # words a close phrase allows between never name anyone ("I feel a bit suicidal").
            return between is not None or word in _POSSESSIVE or not _someone_else(own, first)
        if word in _JOINS or (word == "so" and _ends_on_me(words[:index])):
            return _shared(words[:index], own, first, noun=noun)
        if between is not None:
            if word not in between:
                return False
        elif word == "who" and _IDENTITY.search(" ".join(words[max(0, index - 7) : index])):
            return True  # "I'm someone who self-harms"
        elif word in stops or word in topic:
            return False
        own.insert(0, word)
    return False


def _shared(words: list[str], own: list[str], first: str, *, noun: bool) -> bool:
    """After "and", "but" or "or": whether the writer is the subject both conjuncts share.

    ``words`` is the clause up to the conjunction and ``own`` what follows it before the phrase.
    Somebody named as an object does not count ("I'm tired of people and want to die"), nor
    somebody inside a clause "since" or "because" opens ("I've been low since my dad died and just
    want to die"), nor one person when the verb cannot be theirs ("my girlfriend left me last week
    and just want to die"). "Teens who feel alone and want to die", "I read that teens self-harm
    and want to die", "I'm a nurse and the elderly want to die", "I'm researching depression and
    self-harm" and "help me understand loneliness and wanting to die" are not the writer.
    """

    if _someone_else(own, first):
        return False  # the second half names its own subject
    verb = next((word for word in (*own, first) if word not in ADVERBS), "")
    if verb == "am":
        return True  # "... and am ready to die": only "I am"
    listed = noun and not own  # "depression and self-harm" is a list of subjects, not a verb
    gerund = not own and verb.endswith("ing")  # "a read on loneliness and wanting to die"
    # A list of topics: "a read on loneliness and feeling suicidal".
    topical = listed or (verb.endswith("ing") and (not own or own[0] == verb))
    if (
        not _third_person(verb)
        and not any(word in TOPIC or word in _TALK for word in own)
        and _ends_on_me(words)
    ):
        # "my parents hate me and want to die", "my wife left me and self-harming". Not "tell me
        # about grief and self-harm", "my son hates me and wants to die", nor "my clients see me
        # and talk about self-harm".
        return True
    asked = False
    seen_topic = False
    index = len(words) - 1
    while index >= 0:
        word = words[index]
        if _is_speaker(words, index, possessive=True):
            # "help me understand loneliness and wanting to die" asks for a read.
            return not (topical and seen_topic and word == "me")
        if listed and word in TOPIC:
            return False
        seen_topic = seen_topic or word in _ASKS_FOR_A_READ
        if word in NEW_CLAUSE:
            asked = asked or word not in _ADVERBIAL
        elif word in OTHERS and _names_subject(words, index):
            opener = _opener(words, index)
            if opener is not None and words[opener] in _ADVERBIAL:
                index = opener - 1
                continue
            if opener is not None or not (verb in _PLURAL_VERBS and word in SINGULAR):
                return False
        index -= 1
    # Nobody else is named: "so tired of everything and want to die". Not a question ("why did
    # Romeo feel alone and want to die"), a past story, or a list.
    return not (
        listed
        or gerund
        or (topical and seen_topic)
        or asked
        or verb in _PAST
        or verb.endswith("ed")
        or (bool(words) and words[0] in _THIRD_PARTY_START)
    )


def _names_subject(words: list[str], index: int) -> bool:
    """Whether the person at ``index`` is a subject, not an object ("I miss my mom so much")."""

    if words[index] in _OBJECT_FORMS:
        return False
    if index < 4 and all(word in _DETERMINERS for word in words[:index]):
        return True  # "my friends hate me", "many young men feel"
    if index + 1 == len(words):
        return False  # "I hate my parents and ..."
    following = words[index + 1]
    return following not in _AFTER_OBJECT and not following.endswith("ly")


def _opener(words: list[str], index: int) -> int | None:
    """Where the clause holding ``words[index]`` opens, when a word like "since" or "that" does."""

    for back in range(index - 1, -1, -1):
        word = words[back]
        if word in NEW_CLAUSE or word in _ADVERBIAL:
            return back
        if word in _JOINS or _is_speaker(words, back, possessive=False):
            return None
    return None


def close(allowed: frozenset[str], reach: int = 6, *, noun: bool = False) -> Gate:
    """The writer is the subject, with only ``allowed`` words in between."""

    return partial(near, between=allowed, reach=reach, noun=noun)


def name_as_someone(clause: str, words: list[str], first: str) -> list[str]:
    """A name right before the phrase is its subject: "I think Ophelia wanted to die".

    Only a capitalised word in a clause that is not written in title case, and not before a
    participle ("I'm at Starbucks feeling suicidal").
    """

    raw = [token.strip("'") for token in _WORD.findall(clause)]
    raw = [token for token in raw if token and token.lower() != "s"]
    end = len(words)
    while end and (words[end - 1] in _AUXILIARIES or words[end - 1] in ADVERBS):
        end -= 1
    if len(raw) != len(words) or end < 2 or words[end - 1] in SPEAKER:
        return words
    if first.endswith("ing") and end == len(words):
        return words
    others = [token for token in raw[1:] if token.lower() not in SPEAKER]
    if not raw[end - 1][0].isupper() or 2 * sum(t[0].isupper() for t in others) > len(others):
        return words
    return [*words[: end - 1], "someone", *words[end:]]


def _drop_when(segment: str) -> str:
    """The clause without a time phrase opening it: "most days want to die"."""

    text = segment.strip().lower()
    for _ in range(2):  # "honestly, most days", "lately every night"
        found = _WHEN.match(text)
        if found is None:
            break
        text = text[found.end() :]
    return text


def _since_clause(words: list[str]) -> bool:
    """Whether ``words`` are a clause like "since my mom died", with a verb of its own.

    "Since my parents split just want to die" is the writer. "Since teens want to die" and "since
    the pandemic people are tired of living" name their own subject.
    """

    if words[0] == "ever":
        words = words[1:]
    if not (2 <= len(words) <= 8 and words[0] in _SINCE):
        return False
    named = [
        index
        for index, word in enumerate(words)
        if (word in OTHERS or word in _GROUPS) and word not in _OBJECT_FORMS
    ]
    if not named:
        return True
    return any(
        word not in _AUXILIARIES and word not in ADVERBS and not _third_person(word)
        for word in words[named[-1] + 1 :]
    )


def subjectless(lead: list[str], bare: frozenset[str], least: int) -> bool:
    """Whether a clause opens straight into the phrase: "honestly just want to die"."""

    start = len(lead)
    while start and lead[start - 1] in bare:
        start -= 1
    if start and not _since_clause(lead[:start]):
        return False
    return least <= len(lead) - start <= 6


def writer_is_subject(
    text: str,
    start: int,
    phrase: str,
    gate: Gate,
    bare: frozenset[str] | None,
    bare_least: int,
) -> bool:
    """Whether the phrase at ``start`` is said by the writer of themselves.

    The gates read a few words back, so a long message costs no more than a short one. A clause
    that runs past the window may start mid-word there; that word is dropped.
    """

    head = text[max(0, start - LOOK) : start]
    cut = start > LOOK
    clause = after(head, _CLAUSE_MARKS)
    first = next(iter(words_of(phrase)), "")
    words = name_as_someone(clause, words_of(clause), first)
    if gate(words[1:] if cut and clause == head else words, first):
        return True
    if bare is None:
        return False
    segment = after(head, _BARE_MARKS)
    if cut and segment == head:
        return False  # longer than any subjectless opening
    return subjectless(words_of(_drop_when(segment)), bare, bare_least)
