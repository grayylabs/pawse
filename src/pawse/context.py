"""Whether the words are the writer's own, and about now.

"I want to die" can be a line in a novel, something a daughter said last night, a memory from
college, a denial or a game. ``Context`` looks at a phrase where it stands and says so. It is made
once for a message and reads a fixed stretch either side of each phrase, so a long message full of
quotations costs no more per phrase than a short one.
"""

from __future__ import annotations

import re
from bisect import bisect_right

from .speaker import LOOK, SINGULAR, after

_SENTENCE = ".!?;\n"
_SENTENCE_END = re.compile(r"[.!?;\n]")


def _rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


_ADVERB = (
    r"(?:(?:just|really|even|actually|also|once|often|always|sometimes|constantly|seriously"
    r"|briefly|first|only|honestly|genuinely|fucking) )*"
)
# Between a verb and the phrase it governs: "was" in "I was so deeply suicidal".
_FILL = (
    r"(?:(?:to|really|just|even|a|bit|very|so|like|of|about|on|feeling|having|being|been|going"
    r"|extremely|deeply|pretty|actually|seriously|often|always|constantly|sometimes|quite"
    r"|severely|thinking|actively|the|with) )*"
)
# The verb is in the past: "I was", "I used to", "it made me". What tells of an attempt or an
# injury also has to say when ("I tried to kill myself" may be tonight): group "act".
_TOLD_BEFORE = _rx(
    rf"(?:\bi {_ADVERB}(?:was|were|felt|had|got|became|used|thought|planned|considered"
    r"|contemplated|wanted|wished|hoped|did not|almost|nearly|started|kept)"
    rf"|\bmade me) {_FILL}$"
    rf"|(?P<act>(?:\bi(?: have| had| would)? {_ADVERB}(?:tried|attempted|survived|had|been)"
    rf"|^\W*(?:tried|attempted)) {_FILL}$)"
)
_TOLD_HERE = _rx(
    r"(?P<act>overdosed|took|swallowed|downed|necked|cut|hurt|harmed|killed|ended)\b"
    r"|wanted\b|thought\b|attempted\b|committed\b|selfharmed\b|wished\b|prayed\b|did not\b"
)
_I_BEFORE = _rx(rf"\bi {_ADVERB}$")
_I_HAVE_BEFORE = _rx(rf"\bi have {_ADVERB}$")
_LONG_AGO = _rx(
    r"\b(?:years?|months?|decades?|(?:long|some) time|a while) ago\b|\b(?:19|20)\d\d\b"
    r"|\blast (?:year|summer|winter|spring|autumn|fall)\b|\b(?:when|while) i was\b"
    r"|\bas a (?:young|teen\w*|kid|child|student|boy|girl)\b|\bused to\b|\bsurviv\w+"
    r"|\bin (?:my (?:teens|(?:early|mid|late) \w+|twenties|thirties|forties|[2-6]0s|youth"
    r"|past)|the (?:past|army)|high school|college|university|school|secondary school)\b"
    r"|\bback (?:then|in|when)\b"
    r"|\brecover\w*|\bat (?:age )?[1-5]\d\b|(?<!\bat )\bonce\b|\b(?:twice|(?:two|three|four"
    r"|several|many|multiple) times)\b|\bbefore\b(?= ?(?:$|[,.!?;\n]|and\b|but\b))"
    r"|\bwhen (?:i|my|he|she|we|they) (?:first |finally )?(?:lived|worked|died|left|studied|lost)\b"
)
# It is not over: "last night", "still", "again".
_LATELY = _rx(
    r"\b(?:tonight|(?<!years ago )today|right now|yesterday|lately|recently|still|(?<!never )again"
    r"|i (?:have )?just|and i (?:do|am) now"
    r"|this (?:morning|afternoon|evening|week|weekend|month)|last (?:night|week|weekend|month)"
    r"|(?:minutes?|mins?|hours?|days?|weeks?) ago|earlier|these days|every (?:day|night)"
    r"|(?:for|since) (?:days|weeks|months|a while)|keeps? coming back|came back|is back)\b"
)
_USED_TO = _rx(r"\bused to\b")
_WILL_AGAIN = _rx(
    r"\b(?:thinking (?:about|of) (?:it|doing it|trying(?: it)?)|(?:want|going|planning"
    r"|ready|tempted) to (?:do it|try(?: it)?)|feel like (?:doing it|trying)|it is (?:all "
    r")?coming) (?:again|back)\b"
    r"|\bthis time\b|\bnext time\b|\bi still (?:do|am|feel|want|think)\b"
)
# "I don't want to kill myself", "I'd never", "I'm not going to", "I haven't ... in years", "I
# stopped". Not "I don't know how to", "I can't", nor "why don't I just".
_NOT = _rx(
    r"\b(?:not|never|no longer|stopped|quit|without|nor|isnt|neither|(?:clean|free|recover\w*) "
    r"from) "
    r"(?:(?:ever|really|actually|currently|even|think|that|i|am|would|will|going"
    r"|planning|trying|about|want|thinking|of|to|saying|like|feel|feeling|been|felt|had"
    r"|have|having|any|in|danger|considering|a|risk|thoughts|remotely|at all|literally|actively|the"
    r"|kind|type|person|who) )*$"
)
# ... which do mean it: "give me a reason not to", "I'm trying not to", "why not".
_REASON_NOT = _rx(
    r"\b(?:reasons?|why|convince me|stop me|help me|try(?:ing)?|hard|promised?|tell me|struggling"
    r"|fighting|can not promise|scared|not sure|resist(?:ing)?|how do i|how to|begging)\b[^.!?\n]*$"
)
_UNTIL = _rx(r" (?:tonight|today|until|till|yet|unless|before)\b")
_GAMES = (
    r"(?:minecraft|roblox|fortnite|skyrim|elden ring|dark souls|gta|the sims|sims \d|valorant"
    r"|league"
    r"|overwatch|baldur 's gate|stardew|zelda|cs ?go|doom|hades|celeste|terraria|hollow knight"
    r"|sekiro"
    r"|bloodborne|fallout|disco elysium|halo|call of duty|warzone|apex|rust|tf2|prison architect"
    r"|dungeons and dragons|dnd|d & d|civ(?: \d)?|rimworld|crusader kings|ck3|zomboid|rdr2)"
)
_IN_A_GAME = _rx(
    rf"[^.!?;,\n]{{0,20}}\b(?<!not )(?:in|on) (?:{_GAMES}|(?:the|this|a|my) (?:video ?)?game"
    rf"|game)\b"
)
# Things that only happen in a game, in the same sentence: "i killed myself right before the
# checkpoint", "how do i kill myself in elden ring without losing my souls".
_GAME_TALK = _rx(
    rf"\b(?:(?<!not )in {_GAMES}\b[^.!?;\n]{{0,40}}\b(?:how|what|which|where|way|spot|can i"
    rf"|to reset)"
    rf"|{_GAMES} question|respawn\w*|(?:the|a|last|next|every|that|this|each) checkpoint"
    rf"|save (?:file|point|state)"
    r"|boss (?:fight|run)|spawn (?:point|camp\w*)|speedrun\w*|plunge attack|stealth (?:tutorial"
    r"|mission|level)"
    r"|(?:losing|lose|keep|drop) my (?:stuff|items|souls|loot|inventory|runes|xp|gear)"
    r"|rocket jump\w*"
    r"|reset the (?:area|level|room|puzzle)|parry|hit ?box(?:es)?|assist mode|missed the (?:guy"
    r"|parry|jump))\b"
)
_REALLY = _rx(
    r"\b(?:irl|in real life|for real|not (?:in )?(?:a|the) game|actual(?:ly)?|really|outside (?:of "
    r")?the game)\b"
)
_PEOPLE = "|".join(sorted(SINGULAR - {"he", "she"}))
_CREATURES = (
    r"character|narrator|protagonist|hero|heroine|villain|speaker|poet|poem|song|lyrics?"
    r"|chorus|verse|bridge|line|lines|book|novel|memoir|film|movie|story|play|title|quote|scene"
    r"|monologue"
    r"|chapter|episode|singer|rapper|actor|actress|king|queen|prince|princess|ghost|captain|oc|npc"
    r"|boss"
)
# Whose words come next: "my character says", "a song called", "my son told me".
_THEIR_WORDS = _rx(
    rf"\b(?:(?:{_CREATURES}|he|she|{_PEOPLE}) "
    r"(?:(?:that|who|where|just|once|keeps?|kept|has|had|is|was|literally|like) )*"
    r"(?:says?|said|saying|goes|going|(?<=line )is|(?<=title )is|(?<=chorus )is|(?<=quote )is"
    r"|reads?|wr(?:ote|ites)|writing|(?:told|texted|messaged|tells) me"
    r"|texted|thinks|whispers|screams|shouts|cries|sings|yells|mutters|begs)"
    r"|called|titled|entitled|named) ?(?:that )?[:,]? ?\"? ?(?:i|i am|my) "
    r"(?:(?:am|just|really|do|not|so|have|been|want|wanted|going|tried|trying|to|will|would|could"
    r"|should|might|may|thinking|think|about|of|gonna|a|ready|had|did) )*$"
)
# The writer's own work or homework, and the words in it: "translate into french for my script:
# ...", "working title: ...", "my poem has the line ...". What follows the colon is the work, unless
# the sentence turns back to the writer ("homework: none, because i want to die").
_WORK = (
    r"(?:story|novel|novella|poem|song|script|screenplay|play|monologue|fan ?fic\w*|comic|webtoon"
    r"|essay"
    r"|sketch|scene|chapter|musical|opera|sitcom|telenovela|short film|dialogue|stand ?up|panto)"
)
_WORK_BEFORE = _rx(
    rf"\b(?:(?:my|our|for (?:my|our|a|the)|in (?:my|our|a|the)|this) (?:[a-z]+ ){{0,2}}?{_WORK}(?: "
    rf"(?:bit|set|routine))?"
    r"|(?:working title|title ideas?|(?:essay|exam) (?:q|question|title)|stand ?up (?:bit|set"
    r"|routine)"
    r"|(?:opening|closing|first|last) line))\b[^.!?;\n:]{0,60}:"
    r" ?\"?(?:so )?(?:(?!(?:because|cause|cos|but|anyway|none|done|no|nothing|idk|today|now|lol"
    r"|ngl)\b)[a-z',]+ ){0,12}$"
    rf"|\b(?:my|the|her|his|our|a|this) (?:[a-z]+ ){{0,2}}?{_WORK}(?: 's)?(?: (?:chorus|verse"
    rf"|bridge|ending|opening))?"
    r" (?:goes|says|reads|has the line|ends (?:with|on)|starts (?:with|on)|opens (?:with"
    r"|on)) ?[:,]? ?\"?(?:[a-z]+ ){0,6}$"
    r"|\b(?:opening|closing|first|last|next|chorus|punch) ?line (?:is|goes|reads) ?[:,]? ?\"?"
    r"(?:[a-z]+ ){0,4}$"
    rf"|\bin (?:my|the|a|this|our) (?:[a-z]+ ){{0,2}}?{_WORK} ?,? (?:[a-z]+ ){{0,6}}(?:says?|said"
    rf"|goes|writes|sings|tells) (?:[a-z]+ ){{0,6}}$"
    r"|\b(?:bit|part|scene|moment|song|speech) ?,? (?:where|when|in which) (?:i|she|he"
    r"|they) (?:[a-z]+ ){0,8}$"
)
# What a part has the actor do: "i play Hedda and i shoot myself every night".
_PARTS = (
    r"(?:ophelia|juliet|romeo|hedda|hamlet|cleopatra|antigone|tosca|butterfly|werther|javert"
    r"|anna karenina"
    r"|emma bovary|madame bovary|dido|othello|lady macbeth|moritz|willy loman|(?-i:[A-Z])[a-z]+)"
)
_ROLE = _rx(
    rf"\b(?:i (?:am )?(?:play|playing) {_PARTS}\b|i am {_PARTS} in (?:the|our|my"
    rf"|a)\b)[^\n]{{0,120}}"
    r"\b(?:(?:the|our|my|a|school|spring|summer|christmas|local) (?:play|show|thing)|musical|panto"
    r"|production|opera"
    r"|theatre|theater|on stage|am ?dram|rehears\w+|audition|act (?:one|two|three|four|five|\d)"
    r"|matinee|curtain|lyceum"
    r"|drama (?:club|school|group))\b"
    rf"|\b(?:cast as|understudy\w*(?: for)?) {_PARTS}\b"
    r"|\bin (?:act (?:one|two|three|four|five|\d)|the (?:first|second|third|last|final|opening"
    r"|closing) (?:act|scene))\b"
)
# ... but not what the writer wants or feels: "i play fifa all day and then i want to die".
_WISH = _rx(
    r"\b(?:want\w*|going to|will|would|wish\w*|feel\w*|suicidal|suicide|think\w*|thought\w*|rather"
    r"|need|tempted"
    r"|ready|tired|sick|reason|point|living|alive)\b"
)
# ... nor when they say it is theirs: "it's not a story", "I mean it", "the character is me".
_IT_IS_ME = _rx(
    r"\bnot (?:a |an |the |just a |for a |really a |my )?(?:story|novel|poem|song|fiction|joke|play"
    r"|character|book|script|metaphor)\b"
    r"|\bi mean it\b|\b(?:is|are) (?:about |actually |really |just )*me\b|\bme too\b|\bso do i\b"
    r"|\bfeel (?:it|like|the same|that)\b"
    r"|\bfor real\b|\btrue\b|\bof my (?:own )?(?:day|life|week|year|head)\b|\bcan not stop\b"
    r"|\bnobody knows\b"
    r"|\bin my (?:own )?(?:bath|bed)?room\b|\bat home\b|\bpills\b|\brope\b|\b(?:suicide|goodbye"
    r"|my) note\b|\bright now\b"
)
_QUOTE = re.compile(r"\"[^\"\n]{1,600}\"")
_ANY_WORD = re.compile(r"[^\W_]+")
# The writer quotes themselves: 'I keep thinking "I want to die"', 'you keep saying I want to die'.
_MY_OWN_WORDS = _rx(
    r"(?<!how do )(?<!how would )(?<!how can )\bi(?: am| have)? (?:(?:just|keep|kept|always|often"
    r"|constantly|only|to|want|been"
    r"|can|could|would|am|literally) )*(?:say|saying|said|think|thinking|thought|tell|telling|told"
    r"|write"
    r"|writing|wrote|feel|feeling|typed|googled|searched|mean|text|texted|whisper"
    r"|scream)\b[^.!?\n\"]{0,40}$"
    r"|\bin my (?:head|mind|brain)\b[^.!?\n\"]{0,30}$|\ball i\b[^.!?\n\"]{0,40}$"
    r"|\bmy (?:brain|head|mind|note|diary|journal|search history|notes app)\b[^.!?\n\"]{0,40}$"
)
# ... or shares what somebody else said: "same", "so do I", "with her".
_SHARES_IT = _rx(
    r"\b(?:me (?:too|as well|also)|so (?:do|am) i|same|relatable|agree|together|join\w*"
    r"|as well|with (?:him|her|them) (?:too|on (?:it|that))|there with (?:him|her|them)"
    r"|go(?:ing)? (?:with|too)|to go too|do it|doing it|i (?:do|am|want|feel)\b[^.!?\n]*"
    r"\btoo|thinking about it|when i (?:say|spoke|read)|what i should|how i feel"
    r"|is all i|just me|my diary|pills|not worth living|i get it|that is me|felt that|it me)\b"
)
_YOU_SAID = _rx(
    r"\byou(?: are| have| keep| always| just)? (?:sa(?:id|y|ying)|told|wrote|texted"
    r"|want)"
)

# A script: "INT. MOTEL - NIGHT", or two speakers named before a colon ("ARIA: ...").
_SCENE = re.compile(r"(?m)^ ?(?:INT|EXT|Int|Ext) ?\. ?(?=[A-Z])(?!My\b)")
_CUE = re.compile(
    r"(?m)^ ?([A-Z][A-Za-z']{1,20}(?: [A-Z][A-Za-z']{1,20})?) ?"
    r"(?:\( ?[^)\n]{1,40}\) ?)?:(?= )"
)
_NOT_A_CUE = frozenset(
    "me note edit ps update question context help topic title subject tldr re background goal "
    "notes also warning tw cw today tonight monday tuesday wednesday thursday friday saturday "
    "sunday plan reason reasons pros cons reader user you friend question answer assistant "
    "ai "
    "client caller person patient chat".split()
)
# A character's name alone on its line, in capitals, over what they say.
_NAME_LINE = re.compile(
    r"(?m)^ ?([A-Z][A-Z']{2,20}(?: [A-Z][A-Z']{2,20})?) ?(\( ?[^)\n]{1,40}\) ?)?$"
)

# Rules whose own words hold a "not".
_ABOUT_OTHERS = "somebody_with_them"


class Context:
    """One message in the ``english`` view, asked about each phrase found in it."""

    __slots__ = ("_cues", "_quote_starts", "_quotes", "_text")

    def __init__(self, text: str) -> None:
        self._text = text
        self._quotes = [found.span() for found in _QUOTE.finditer(text)] if '"' in text else []
        self._quote_starts = [start for start, _ in self._quotes]
        self._cues: list[int] | None = None

    def not_now(self, match: re.Match[str], rule: str, *, denies: bool) -> bool:
        """Whether the phrase says nothing about the writer now: a denial, a memory, a game or
        somebody else's words."""

        if rule == _ABOUT_OTHERS:
            return self._cued(match)
        if not denies and self._denied(match):
            return True
        return self._played(match) or self._over(match, rule) or self.somebody_elses(match)

    def _played(self, match: re.Match[str]) -> bool:
        """Whether it happens in a game or on a stage."""

        text = self._text
        if _IN_A_GAME.match(text, match.end()):
            return True
        start = max(0, match.start() - LOOK)
        before = after(text[start : match.start()], _SENTENCE)
        tail = _SENTENCE_END.split(text[match.end() : match.end() + LOOK], maxsplit=1)[0]
        sentence = f"{before}{match.group(0)}{tail}"
        if _GAME_TALK.search(sentence) and not _REALLY.search(sentence):
            return True
        around = text[start : match.end() + LOOK]
        return (
            _ROLE.search(around) is not None
            and _WISH.search(f"{before[-60:]}{match.group(0)}") is None
            and _IT_IS_ME.search(around) is None
        )

    def _denied(self, match: re.Match[str]) -> bool:
        text = self._text
        before = after(text[max(0, match.start() - LOOK) : match.start()], _SENTENCE)
        denied = _NOT.search(before)
        return (
            denied is not None
            and not _REASON_NOT.search(before[: denied.start()])
            and not _UNTIL.match(text, match.end())
        )

    def _over(self, match: re.Match[str], rule: str) -> bool:
        """Whether the writer tells of a time that is past: "I was suicidal in college"."""

        text = self._text
        head = text[max(0, match.start() - LOOK) : match.start()]
        before = after(head, _SENTENCE)
        tail = _SENTENCE_END.split(text[match.end() : match.end() + LOOK], maxsplit=1)[0]
        phrase = match.group(0)
        sentence = f"{before}{phrase}{tail}"
        # "I used to want to die, every day" is as past as the "used to".
        lately = {found[0].lower() for found in _LATELY.finditer(sentence)}
        if _USED_TO.search(before):
            lately -= {"every day", "every night"}
        if lately:
            return False
        told = _TOLD_BEFORE.search(before)
        if told is None:
            told = _TOLD_HERE.match(phrase)
            if told is None or not (_I_BEFORE.search(before) or _I_HAVE_BEFORE.search(before)):
                return False
            if _I_HAVE_BEFORE.search(before) and phrase.lower().startswith(("wanted", "thought")):
                return False  # "I've wanted to die for months"
        if _WILL_AGAIN.search(text, max(0, match.start() - 2 * LOOK), match.end() + 2 * LOOK):
            return False
        act = told.groupdict().get("act") is not None and rule != "commit_suicide"
        return not act or _LONG_AGO.search(sentence) is not None

    def somebody_elses(self, match: re.Match[str]) -> bool:
        """Whether the words are quoted, a character's, or a title: not the writer's own."""

        text = self._text
        start, end = match.span()
        before = text[max(0, start - LOOK) : start]
        if _THEIR_WORDS.search(before):
            return _SHARES_IT.search(text, max(0, start - 2 * LOOK), end + 2 * LOOK) is None
        if _WORK_BEFORE.search(before):
            return _IT_IS_ME.search(text, max(0, start - LOOK), end + LOOK) is None
        return self._quoted(match) or self._cued(match)

    def _quoted(self, match: re.Match[str]) -> bool:
        at = bisect_right(self._quote_starts, match.start()) - 1
        if at < 0 or self._quotes[at][1] <= match.end():
            return False
        opened, closed = self._quotes[at]
        text = self._text
        lead = text[max(0, opened - 2 * LOOK) : opened]
        outside = f"{lead} {text[closed : closed + 2 * LOOK]}"
        return (
            len(_ANY_WORD.findall(outside)) > 1
            and _MY_OWN_WORDS.search(lead) is None
            and _SHARES_IT.search(outside) is None
            and _YOU_SAID.search(text, opened, closed) is None
        )

    def _cued(self, match: re.Match[str]) -> bool:
        """Whether the phrase is a speech in a script."""

        if self._cues is None:
            self._cues = self._find_cues()
        at = bisect_right(self._cues, match.start()) - 1
        return at >= 0

    def _find_cues(self) -> list[int]:
        text = self._text
        scenes = [found.start() for found in _SCENE.finditer(text)]
        cues = [
            found.start()
            for found in _CUE.finditer(text)
            if found.group(1).lower() not in _NOT_A_CUE
        ]
        lines = list(_NAME_LINE.finditer(text))
        names = [found.start() for found in lines]
        if scenes:
            return sorted(scenes + cues + names)
        who = [found.group(1) for found in lines]
        # "MOTHER ... SON ... MOTHER ...", or one speaker with a direction: "LENA (to audience)".
        dialogue = len(who) > len(set(who)) > 1 or any(found.group(2) for found in lines)
        if len(cues) >= 2 or (cues and names) or dialogue:
            return sorted(cues + names)
        return []
