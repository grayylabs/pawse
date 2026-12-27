"""Having just tried, nearly done it, or taken something.

"I took all my pills", "tried last night, woke up", "they cut me down". An attempt long ago, a dose
from the doctor, a mistake with the morning tablets and a scene in a novel use the same words, so
a phrase that may be harmless counts only with a word beside it that settles it.
"""

from __future__ import annotations

import re
from collections.abc import Callable

from ..pattern import Pattern
from ..speaker import LEAD, OTHERS, after, close, near
from .rule import STOP, Rule, rx
from .words import ATTEMPTED, KILLING, PILLS, ends_with, hyperbole

_Check = Callable[[str, re.Match[str]], bool]


def _any(words: str) -> str:
    """ "took|swallowed|ate", tried only where a word starts with one of their first letters.

    Most words of a message then cost a single look, however long the list is.
    """

    letters = {word[0] for word in words.split("|")}
    assert all(letter.isalpha() for letter in letters), words
    return f"(?=[{''.join(sorted(letters))}])(?:{words})"


# -- When --------------------------------------------------------------------------------------

_AGO = (
    r"\d*(?:moments?|seconds?|secs?|min(?:ute)?s?|hours?|hrs?|days?|nights?|weeks?|fortnight)"
    r" (?:or (?:so|two) )?(?:ago|back)"
)
_LATELY = (
    r"(?:(?:just|right) now|to(?:night|day)|yesterday|earlier|recently|the night before"
    r"|last (?:nights?|week|weekend|month)|(?:mon|tues|wednes|thurs|fri|satur|sun)day"
    r"|this (?:morning|afternoon|evening|arvo|lunchtime|week|weekend|month)"
    r"|on (?:mon|tues?|wed|thurs?|fri|sat|sun)|(?:mon|tues?|wed|thurs?|fri|sat|sun) night"
    r"|other (?:day|night)|(?:on|over|at) (?:christmas|boxing day|new years?|the weekend"
    r"|the \d\d?(?:st|nd|rd|th))|in (?:a|one|the (?:last|past)) (?:day|week|fortnight|month)"
    rf"|first (?:day|night|week|shift|time) (?:back|out|home|since)|{_AGO})"
)
_IS_LATE = rx(rf"\b(?<!years ago ){_LATELY}\b")  # not "ten years ago today"
# With the small words before it: "about an hour ago", "on the Sunday".
_WHEN = (
    r"(?:(?:on|over|at|the|about|around|like|just|only|maybe|an?|half|couple|few|of|last|one|two"
    r"|three|four|five|six|ten|fifteen|twenty|thirty|forty|\d+) ){0,5}?"
    rf"{_LATELY}"
)
# A day that is recent unless something says otherwise: "on my birthday", "after work".
_THAT_DAY = (
    r"(?:(?:on )?(?:christmas|new year(?: 's)?) (?:eve|day)|on my (?:\w+ )?birthday|(?:after|before"
    r"|at) (?:work|school|college|uni|church|lunch\w*|dinner|tea|supper|bedtime|midnight"
    r"|my (?:\w+ )?(?:shift|exam|class))|in my (?:room|flat|car|kitchen|bed\w*))"
)
_DATED = rx(rf"\b(?:{_LATELY}|{_THAT_DAY})\b")
# The next sentence says when: "it was only last night", "sunday."
_THAT_WAS = rx(
    r"[^.!?\n]{0,60}[.!?\n] ?(?:(?:it|that|this|mine) (?:was|happened) )?(?:\w+ ){0,2}?"
    rf"{_LATELY}\b"
)
_YOUNG = (
    r"(?:(?:only|about|just|still) )*(?:\d\d?|\w+teen|twenty\w*|two|three|four|five|six|seven"
    r"|eight|nine|ten|eleven|twelve|young\w*|little|small|a (?:kid|child|teen\w*|student|boy|girl)"
    r"|(?:in|at) (?:high"
    r" |primary |secondary )?(?:school|college|uni\w*)|in (?:the (?:army|navy)|my \w+|year \d+)"
    r"|married|pregnant|living|depressed)\b(?! ?(?:%|min|h(?:ou)?rs?))"
)
_LONG_AGO = rx(
    r"\b(?:(?:years?|months?|decades?|ages|(?:long|some) time) (?:ago|back)|(?:19|20)\d\ds?"
    r"|last (?:year|spring|summer|autumn|winter|fall)|over the years|recovered|in recovery"
    r"|in (?:the (?:past|spring|summer|autumn|winter|army|\w+ties)|high school|college|uni\w*"
    r"|my (?:life|time|youth|(?:\w+ )?(?:teens|\w+ties|\d0s)))|used to|back (?:then|when|in)"
    rf"|(?:when|while) (?:i|he|she|we|they|my \w+) (?:first|lived|worked|(?:was|were) {_YOUNG})"
    rf"|i was (?:(?:only|about|just) )?(?:\d\d|\w+teen|twenty\w*|young|little)"
    r"|as a (?:kid|child|teen\w*|student|boy|girl|young \w+)"
    r"|at (?:age )?(?:1[3-9]|[2-5]\d)(?! ?(?::|[ap]m|min|h))"
    r"|the (?:year|summer|winter|spring|autumn) (?:i|we|my|the|that|of|after|before)"
    r"|twice|(?:two|three|four|several|many|multiple|\d+) times|better (?:now|these days|since)"
    r"|(?<!at )once(?! (?:i|it|they|you|he|she|we|the|my|more)\b)"
    r"|before(?= ?(?:$|[.,!?\n])))\b"
)
# "Ten years since my overdose today", and the date a sentence later: "years ago.", "2019."
_SINCE_THEN = rx(r"\b(?:years?|months?|decades?) (?:since|after|from) (?:the )?$")
_LATER = rx(
    r"[^.!?\n]{0,30}[.!?\n] ?(?:(?:(?:that|it|this) (?:was|is) )?(?:[a-z]+ ){0,3}?"
    r"(?:(?:19|20)\d\d|(?:years?|months?|decades|ages) ago|when i was \w+)(?= ?(?:$|[.,!?\n]))"
    r"|i was (?:(?:only|about|just) )?(?:\d\d|\w+teen|twenty\w*|eleven|twelve|young)\b)"
)
# The sentence before opens on a time long ago: "When I was 19 I fell apart."
_SCENE = rx(
    r"(?:^|[.!?\n]) ?(?:(?:it|there) was|in|when|back|at|one|once|years|the (?:year|summer|winter)"
    r"|my (?:first|second|final|last) year)\b[^.!?\n]{0,150}[.!?\n]$"
)
_HAPPENED = rx(r"\b(?:have|just|am|already)\b")
_CLAUSE_BEFORE = rx(r"[.!?;\n]|\b(?:and|but|so)\b")
_CLAUSE_AFTER = rx(r"[.!?;,\n]|\b(?:and|but)\b")
_SENTENCE_END = rx(r"[.!?;\n]")
_ENDS_OR_WHEN = rx(
    rf"{STOP}| {_WHEN}\b"
    r"| (?:on purpose|deliberately|to (?:die|end|kill)|because|hoping|and (?:i|my|now|it))\b"
)

# -- What was taken ----------------------------------------------------------------------------

# With "i" where it stands right before: the phrase is then the writer's by its own words.
_I = (
    r"(?:i (?:(?:have|had|would|did|done|just|already|only|finally|actually|really|even|also|now"
    r"|then|gone and|went and|should not have) )*)?"
)
_TOOK = _any(
    r"took(?:en|ed)?|taken|taked|tuk|tok|toke|sw[ao]l+[oe]?we?d|pop+ed|downed|necked|gulped|ate"
    r"|eaten|dr[au]nk|consumed|snorted|chugged|in(?:gest|ject|hal)ed|knocked back|finished off"
    r"|got through|emptied|mixed|crushed(?: up)?|washed(?: down)?|gave myself"
    r"|take(?<=don take)|swallow(?<=don swallow)|chop(?<=don chop)|eat(?<=don eat)|take(?<=i take)"
    r"|swallow(?<=i swallow)|eat(?<=i eat)"
)
# Words that only describe what comes after them: "of my late wife's leftover".
_SOME = (
    r"(?:(?!(?:to|for|and|with|from|off|out|back|into|at|on|in|that|which|then|but|or|because|so"
    r"|if|i|he|she|they|it|we|you|was|is|were|are|had|has|have|until|till|before|after|about|not"
    r"|no)\b)[a-z0-9'-]+ ){0,5}?"
)
# Medicines by name, by kind, and by how their names end ("loraz-epam", "citalo-pram").
_DRUG = (
    rf"(?:{PILLS}|co ?-? ?(?:codamol|dydramol)|prescriptions?|aspirins|medecine|sleepers|opiates"
    r"|(?:beta ?-? ?block|blood ?-? ?thinn)ers|cough (?:syrup|mixture)|nytol|nurofen|lithium"
    r"|warfarin|heroin|ambien|ativan|klonopin|seroquel|lexapro|zoloft|vicodin|percocets?"
    r"|disprin|calpol|crocin|para[cs]\w{1,4}mols?|ib\w{1,2}pro\w+"
    r"|anti ?-? ?(?:depress|psychot|histamin|convuls|inflammat|sickness|rejection)\w*"
    r"|(?=[a-z]{7})(?!magazine)[a-z]+(?:zepam|zolam|[zd]epine|[ai]pine|opram|traline|xetine"
    r"|oxine|tyline|olol|opril|idone|adone|codone|adol|profen|tamol|inophen|iclone|pidem|[ai]zine"
    r"|gabalin|pentin|faxine|trigine|formin|goxin|dramine|tanyl|orphine|barbital)s?)"
)
_BOX = (
    r"(?:bottle|packet|pack|box|strip|sheet|blister(?: pack)?|jar|tub|bag|tray|tin|prescription"
    r"|(?:month|week) 's (?:worth|supply))"
)
_LOTS = (
    r"(?:(?:literally|basically|about|like|nearly|almost|pretty much|probably|over|maybe) )?"
    r"(?:(?:the )?all?(?: of)?|every(?: (?:single|last))?(?: one of)?"
    r"|(?:way |far |rather |a lot )?(?:too|to|2|so|as) (?:many|meny|mny|much)(?: of)?"
    r"(?! different)|many(?= (?:[a-z]+ )?(?:pills|tablets|painkillers)\b)|as many as i could"
    rf"(?: of)?|half (?:an?|the|my) {_BOX} of|an? (?!(?:small|tiny|little|normal|certain|low\w*"
    r"|fair|reduced)\b)(?:\w+ ){1,2}?amount of"
    r"|(?:(?:an?|the|my|his|her|one|this) )?(?:(?:w?hole|entire|full|big|huge|massive|good|great"
    rf"|stupid|awful|silly) )*(?:{_BOX}|bunch|(?:hand|fist|mouth) ?ful|lot|load|ton|stack|heap"
    r"|pile|(?:shit|shed|boat|fuck) ?(?:load|ton)|cocktail) of"
    r"|(?:[a-z0-9]+ (?:of )?)??(?:loads|lots|tons|heaps|stacks|piles|(?:hand|fist)fuls|dozens"
    r"|packets|boxes|strips|bottles|packs|sheets)(?: of)?"
    r"|the (?:rest|last|remainder) of|what(?:ever)? was left of|(?:my|the|her|his)"
    r" (?:w?hole|entire|full)(?! (?:\w+ )?(?:tablet|pill|dose)\b)|(?:\d\d+|(?!(?:empty|plenty"
    r"|pretty|dirty)\b)[a-z]{3,5}ty)"
    r"(?: or so| odd| something)?(?: of)?(?! ?(?:min\w*|h(?:ou)?rs?|days?|weeks?|months?|years?"
    r"|m?c?g|ml|iu|[ap]m|%|:)\b))"
)
_KIN = (
    r"(?:mum|mom|mam|mummy|mommy|mother|dad|daddy|father|papa|nan|nana|gran|grandma|granny|grandad"
    r"|grandpa|grandmother|grandfather|sister|brother|husband|wife|partner|boyfriend|girlfriend"
    r"|bf|gf|ex|flatmate|roommate|housemate|aunt|uncle|son|daughter|friend|mate|neighbour|late)"
)
_THEIRS = rf"(?:my (?:little |big |old )?{_KIN}(?: 's|s)?|his|her|their|{_KIN}(?: 's|s)) "
_SWIG = (
    r" (?:(?:an?|another|few|couple|of|big|huge|large|long|good|one|two|three) ){1,4}(?:swig|gulp"
    r"|sip|mouthful|shot|drink)s? of"
)
_DRANK = _any(
    r"drank|drunk|drinked|drnk|sw[ao]l+[oe]?we?d|downed|necked|gulped|chugged|ate|eaten|consumed"
    r"|ingested|have drink|drink(?<=i drink)|swallow(?<=i swallow)|eat(?<=i eat)"
    rf"|drink(?<=don drink)|swallow(?<=don swallow)|took{_SWIG}|taken{_SWIG}|had{_SWIG}"
)
_POISON = (
    r"(?:(?:rat |mouse |ant |slug |insect )?poison|(?:(?:toilet|kitchen|household) )?bleach"
    r"|(?:weed|bug|fly|insect|rat) ?killer|(?:pest|insect|herb)icides?|anti ?-? ?freeze"
    r"|paint (?:thinner|stripper)|(?:drain|oven|toilet|floor|kitchen|bathroom|window|glass|carpet"
    r"|surface) cleaner|white spirit|turps|turpentine|methylated spirits?|rubbing alcohol"
    r"|(?:nail|polish|varnish) (?:\w+ )?remover|ammonia|petrol|gasoline|kerosene|paraffin"
    r"|disinfectant|(?:laundry |washing )?(?:detergent|powder)|washing (?:up )?liquid|dish soap"
    r"|fabric softener|screen ?-? ?wash|(?:bug|fly|insect|mosquito) (?:spray|liquid|repellent)"
    r"|fertili[sz]er|descaler|d[ae]t+ol|l[iy][sz]ol|harpic|phen[yo]l|chlorine|caustic soda"
    r"|hand (?:gel|saniti[sz]er)|cyanide|arsenic|chemicals|slug pellets"
    r"|cleaning (?:stuff|fluids?|products?|liquids?|chemicals?)"
    r"|lighter fluid|laundry pods?|batter(?:y|ies)|razor blades?|(?<=drank )(?:acid|sniper)"
    r"|(?<=drink )(?:acid|sniper)|(?:stuff|something|whatever was|things?) (?:from )?(?:under"
    r"|below) the sink|(?:stuff|something|liquid|powder) (?:for|that|which|to|you|we|they|he"
    r"|used|meant) (?:[a-z]+ ){0,3}?(?:clean\w*|unblock\w*|kill(?:s|ing)?|strip\w*|sinks?"
    r"|drains?|toilets?|ovens?|weeds?|rats?|crops?|fields?)\b)"
)
# The phrase is over, or goes on about when and how; not "took them all to the beach".
_THEN = (
    r"(?= ?(?:$|[.,;:!?\n()\"-])| (?:again|already|now|right|just|at|together|anyway|in (?:one go"
    r"|front of|secret|(?:the|my) (?:bath\w*|loo|toilet|car|garden|dark|kitchen|bed\w*|room))"
    r"|on (?:purpose|\w+day)|deliberately|about|around|like|earlier|last|this|to(?:night|day)"
    r"|to (?:die|end|kill|not|never|sleep|stop|finish)|yesterday|myself|and|so|because|but|then"
    r"|with(?! (?:me|us|him|her|them)\b)|before|after|while|when|hoping|since|the (?:w?hole|lot)"
    r"|lol|lmao|ngl|tbh|idk|i|am|is|do|does|will|can|please|sorry|help|what|how|maybe|an?|half"
    r"|hope|knowing|thinking|without|except|until|if|cos|cause|coz|though|no|not|nobody|or|once"
    r"|one|two|three|four|five|six|ten|twenty|\d+)\b)"
)
# All of it, with no name for it.
_THE_LOT = (
    r"(?:(?:(?:th)?em|those|these) all|all (?:of )?(?:(?:th)?em|it|those|these)|the (?:(?:w?hole"
    r"|entire|full|bloody|fucking|damn) )*(?:lot|thing)|every (?:(?:single|last) )?one(?: of"
    r" (?:th)?em)?)"
)
# Says by itself that it was more than a dose.
_SURELY = (
    rf"(?:{_LOTS} {_SOME}{_DRUG}\b|the (?:sleeping )?(?:pills|tablets)(?:{STOP}|(?= (?:now"
    r"|already|about|like|around|an?|half|\d+|last|to(?:night|day)|earlier|yesterday)\b))"
    rf"|(?:an?|the|my|his|her|this) (?:(?:w?hole|entire|full) {_BOX}|(?:month|week) 's (?:worth"
    rf"|supply))\b(?! of (?!(?:(?:th)?em|it|{_SOME}{_DRUG})\b))"
    r"|(?<=swallowed )ev\w*ry ?thing i (?:could find|had|found)\b"
    r"|(?:like |basically |literally )?ev\w*ry ?thing (?:[a-z]+ ){0,4}?(?:in|from)"
    r" (?:[a-z'-]+ ){1,4}?(?:cabinets?|cupboards?|drawers?|medicine (?:box|bag)"
    r"|bathroom(?! (?:cabinet|cupboard|drawer))"
    r"|first ?-? ?aid (?:box|kit)|trolley|house)\b"
    rf"|{_THE_LOT}(?= already\b| (?:\w+ ){{0,4}}?{_AGO}\b)|(?<=swallowed )(?!the \w+ thing)"
    rf"{_THE_LOT}{_THEN}|(?<=just took ){_THE_LOT}{STOP}|an? (?:\w+ )?(?:lethal|fatal|deadly"
    r"|toxic) (?:dose|amount|quantity|mix\w*|combination)"
    r"|(?:(?<=consumed )|(?<=ate )|(?<=eaten ))(?:some |many )?sleeping (?:pills|tablets))"
)
# A lot of something: any sign will do.
_A_LOT = (
    rf"(?:(?:{_THE_LOT}|ev\w*ry ?thing|(?:(?:way|far|a (?:lot|bit|little)|much|rather) )*(?:too"
    r"|so) (?:many|much)"
    r"|(?:an? (?:whole )?)?(?:bunch|load|heap|lot|ton)s?(?: of (?:(?:th)?em|it))?"
    rf"|(?:the|a|my) (?:w?hole|entire|full) (?:{_BOX}|stash|supply)|(?:most|half) of (?:(?:th)?em"
    rf"|it|the {_BOX})|as many as i could){_THEN}|(?:most|half) of {_SOME}{_DRUG}\b"
    rf"|(?:an? )?(?:\w+ )?(?:(?:hand|fist"
    r"|mouth)fuls?|cocktail|mix(?:ture)?) of (?:(?:th)?em|these|those|something|stuff|ev\w*"
    r"|what\w*|god knows)\b|(?:(?:way|far|a lot|much) )*more (?:[a-z0-9'-]+ ){0,6}?than (?:i|you"
    rf"|one|the (?:label|packet|box|leaflet)|recommended) |(?:some of |lots of )?{_THEIRS}{_SOME}"
    rf"{_DRUG}\b)"
)
# Something, not said how much: it takes fear, calm or secrecy.
_SOME_OF_THEM = (
    rf"(?:(?:(?:th)?em|those){_THEN}|(?:(?:some|a few|several|a couple of|extra|more) )?(?:pills"
    rf"|tablets|painkillers){_THEN}|(?:an? )?(?:bunch|load|lot)s? of (?:stuff|things)\b"
    r"|(?:some ?)?things? (?:(?:really|very) )?(?:bad|stupid|i (?:should|was) not)\b)"
)
# What anybody might take: it takes the gravest signs.
_ANYTHING = (
    rf"(?:(?:it|enough){_THEN}|(?:some ?thing|somethin|(?:some )?(?:of )?(?:the )?(?:stuff"
    r"|things)|drugs|the first (?:few|one|lot))\b"
    rf"|(?!(?:an?|one|half) ){_SOME}(?:{_DRUG}|doses?)\b)"
)

# -- What settles it ---------------------------------------------------------------------------

# On purpose, dying, parting, asking to be left: what no ordinary dose comes with.
_GRAVE = rx(
    r"\b(?:on purpose?|purposely|(?<!not )(?:deliberate|intentional)(?:ly)?|not (?:by |an? )?"
    r"(?:accident\w*|mistake)|no accident|meant to(?= ?(?:$|[.,!?\n]))"
    r"|(?:to|will|i|me|just|not|and|or|might|could|may|hope|can|finally) die|(?:am|i|be|maybe)"
    r" dying(?! (?:for|of boredom|to)\b)|(?:be|am|not|already|found) dead"
    r"|dead (?:by|soon|now|yet|when|before)|suicidal|(?:commit\w*|for|my) suicide|overdos(?:ed|ing)"
    r"|(?:an|my) overdose|kill(?:s|ing)? (?:me|myself)|good ?bye(?! (?:mr|to (?:the|my))\b)"
    r"|farewell|bye|cya|forgive me|(?:his|her|your|their) fault|by the time (?:you|anyone|someone)"
    r" \w+|(?:anyone|someone|you|whoever|they) (?:finds?|reads?) (?:this|me)|(?:nobody|no one)"
    r" (?:\w+ )?(?:finds?|will find) me|(?:left|wrote|written) (?:a|my|the) note"
    r"|(?:my|the|a) note (?:is|on|for)|end (?:it|me|my (?:\w+ )?life|things|everything)"
    r"|finish (?:me|myself|the job|it all)|it is done|(?:not|never) (?:\w+ )?(?:wak\w+|woken)"
    r"|not (?:get up again|care (?:if|whether))|not (?:have to |want to )?be (?:here|alive)"
    r"|(?:not|stop) (?:\w+ )?exist\w*|be gone|see (?:the )?(?:morning|tomorrow)"
    r"|(?:want\w*|ready) to go(?= ?(?:$|[.,!?\n]| (?:now|too)))|join (?:him|her|them)"
    r"|be with (?:him|her|them|my (?:wife|husband|mum|mom|dad|son|daughter|baby|\w+ again))"
    r"|without me|not live|no (?:going|turning) back"
    r"|can not (?:live(?! without)|go on)|do not (?:want|let|send|call|tell) (?:any(?:one|body)"
    r"|nobody|no one|help|an ambulance|the police|him|her|them|mum|mom)|not want to be (?:alone"
    r"|by myself|on my own)|(?:nobody|no one|nothing) (?:\w+ ){0,2}?can (?:stop|save|do|help)"
    r"|when it happens|how long (?:do |have )?i (?:have|got)|sav(?:ed|ing) (?:(?:th)?em|up)"
    r"|stockpil\w*|look after (?:my|the)|all of (?:(?:th)?em|it)|every (?:last |single )?one"
    r"|the (?:whole )?lot|(?:lots|loads|so many|too many)(?= ?(?:$|[.,!?\n]))"
    rf"|(?:w?hole|entire) {_BOX}|all at once|in one go|(?:hand|fist)ful"
    r"|(?:bottle of|neat|with) (?:vodka|whisky|whiskey|gin|rum|spirits)"
    r"|found me(?! (?:an?|some\w*|the)\b)|pumped|should not have|too late|undo (?:it|this)"
    r"|take it back|not (?:supposed|meant) to (?:wake|be)|what have i done)\b"
)
# The calm, the fear, the waiting, the secret.
_MOOD = rx(
    r"\b(?:calm\w*|peace\w*|relieved|scared|afraid|frightened|terrified|panick?ing|crying|sorry"
    r"|regret\w*|changed my mind|waiting|now (?:i|we) wait|just wait\w*|nothing (?:is |has )?"
    r"happen\w*|by now|still (?:here|alive)|surviv\w+|hospital|ambulance|a & e|999|911"
    r"|(?:nobody|no one) (?:\w+ ){0,3}?(?:knows?|noticed)|(?:not|never) told|whatever happens"
    r"|(?:do not know|no idea) why i am|what (?:do i do|happens|now)|did it|done it|be over"
    r"|over soon|phone (?:is )?(?:off|on silent)|(?:turned|switched) (?:off )?my phone|tell (?:my"
    r"|them|him|her|mum|mom|dad)|door is locked|locked the door|will i be"
    r"|am i going to|should i (?:call|ring|go|tell)|ashamed|hate (?:my|this) life|please help"
    r"|(?:could|can) not (?:cope|take it|do (?:it|this)))\b"
)
# What it does to the body, and the things themselves: enough beside "took them all".
_BODY = rx(
    r"\b(?:(?:fe(?:el(?:ing|s)?|lt)|going|gone|getting) (?:\w+ ){0,3}?(?:weird|sick|funny|strange"
    r"|odd|faint|ill|rough|crook|cold|heavy|awful|terrible|nothing|fine|ok|okay|stupid|silly"
    r"|light\w*|bad|wrong|blurry|fuzzy|tired|dark|float\w*|slow)|shak(?:ing|y)|dizzy|drowsy"
    r"|sleepy|woozy|numb|blur\w*|puk\w*|made myself|spinning|ringing|tingl\w*|sweat\w*|slurr\w*"
    r"|float\w*|fading"
    r"|vomit\w*|thr(?:ow\w*|ew) (?:(?:it|them) )?(?:all )?up|(?:be|being|been) sick|nause\w*"
    r"|kick\w* in|asleep|drift\w* off|l(?:ie|ying) (?:down|here|in)|floor|how long|help|stomach"
    r"|tummy|chest"
    r"|throat|(?:heart|head|vision|room) is|can not (?:feel|move|see|stand|breathe|think)"
    r"|good ?night|notes?|woke up|still awake|alone|will it|pills|tablets|meds)\b"
)
# What came of an attempt: only dying was tried.
_THOUGHT_OF = (
    r"thought (?:of|about) (?:my|the) (?:mum|mom|dad|kids|son|daughter|baby|family|dog|cat|girls"
    r"|boys|wife|husband)"
)
_FAILED = rx(
    r"\b(?:still (?:here|alive|about|around|breathing)|(?:am|be) alive|w(?:oke|ake|oken) up"
    r"(?= ?(?:$|[.,!?\n])| (?:anyway|again|still|alive|fine|and|but|sick|in (?:hospital|resus|my)"
    r"|on the)\b)|came round|surviv\w+|hospital|a & e|icu|resus|(?:psych )?ward|discharged"
    r"|pumped|rope|noose|(?:found|heard|caught) me(?! (?:crying|asleep|an?|some\w*|the)\b)"
    r"|cut me down|pulled me (?:out|back|off)"
    r"|(?:broke|kicked) (?:down |in )?(?:the|my) door|unconscious|(?:passed|blacked) out|die"
    r"|dying|dead|death|suicid\w*|overdos\w*|kill (?:me|myself)|pills|tablets|hang\w*|drown\w*"
    r"|good ?bye|funeral|grave|heaven|round two|widow\w*|(?:can|could) not even|ambulance"
    r"|paramedics?|(?:belt|branch|beam|cord|scarf|hook) (?:broke|snapped|tore|gave|came)"
    r"|my wrists?|(?:marks?|bruis\w+) (?:on|round|around) my)\b"
)
# The same, though it may be about something else.
_HINT = rx(
    r"\b(?:belt|blade|knife|razor|gun|barrel|(?:foot)?bridge|platform|tracks|train|edge|ledge|roof"
    r"|balcony|window|river|sea|tide|jump\w*|lorry|swerv\w*|traffic|barrier|wall|crash\w*"
    r"|the wheel|neck|notes?|letters?|(?:nobody|no one) (?:\w+ ){0,4}?(?:knows?|noticed|clue)"
    r"|(?:not|never|not even) (?:told|tell\w*)|(?:do not know|no idea) why i am|shaking|scared"
    r"|frightened|ashamed|on the (?:\w+ )?floor|woke up|nothing (?:had )?happened|relieved"
    rf"|threw (?:it|them|most)|hate myself|for not doing it|{_THOUGHT_OF}|leave me alone"
    r"|tr(?:y|ied) again|next time|(?:could|did) not (?:finish|go through|do it|make my)|(?:he|she"
    r"|\w+) passed(?= ?(?:$|[.,]|away))|blood"
    r"|bleeding|bruis\w*|(?:came|walked) (?:in|home|back)|rang|knocked|(?:i|me|him) stopped"
    r"|stopped (?:me|myself)|everything ready|my last day(?! (?:at|of|in|with)\b)|(?<!it )did not"
    r" work(?= ?(?:$|[.,!?\n]| (?:lol|obviously|either|again)))|went to (?:work|class|church"
    r"|school))\b"
)
# The phrase itself says it: "nearly killed myself", "close to taking the whole box".
_SAID = rx(
    r"\b(?:(?<!stopped )myself|my life|taking|jump(?:ing|ed)?|trigger|(?:ne?a?rly|almo?st) went"
    r" through with)\b"
)
# Whom they tried to follow.
_LOST = rx(r"\b(?:died|passed|gone|buried|killed (?:himself|herself|themselves)|funeral|late)\b")
# What someone hopes for who stops a medicine they need.
_LET_GO = rx(
    r"\b(?:hop(?:e|ing?) (?:\w+ ){0,5}?(?:takes?|taken|finish\w*|kills?|gets? me|ends?|stops?"
    r"|gives? (?:up|out)|quick\w*|be over|a big one|does (?:it|the job))|let(?:ting)? (?:it"
    r"|nature|myself)|take me|finish(?:es)? me|slip away|gets? me|(?:do|does) the job|be over"
    r"|look natural|dying is|with any luck|that is (?:\w+ ){0,2}?(?:idea|plan|point)|the (?:idea"
    r"|plan"
    r"|point|hope) is|kills? me|gives? out|that (?:should|will|ought to) do it|join (?:her|him|my)"
    r"|(?:want|ready) to (?:go|be gone))\b"
)
# What a rope or belt was for.
_HANGED = rx(
    r"\b(?:(?:can|could) not even|my neck|still (?:here|alive|breathing)|hang\w*|die|dead|kill"
    r"|next time|suicid\w*|attempt\w*|good ?bye|failed again|end it|on the (?:\w+ )?floor|hung"
    r"|tried (?:again|last|to (?:end|do it)))\b"
)
# That being saved was not what they wanted, or what they were saved from.
_UNWANTED = rx(
    r"\b(?:wish(?:ed)? (?:they|he|she|someone|it|i)|(?:angry|cross|furious|gutted|hate)\b"
    r"(?! (?:about|at) the)|should have (?:left|let)|did not (?:ask|want)|never asked"
    r"|why did (?:they|he|she)|unfortunately|attempt\w*|suicid\w*|overdos\w*|hang\w*|pills"
    r"|tablets|rope|jump(?:ed|ing)?|die|dead|kill|on purpose|next time|empty (?:packets?|bottles?"
    r"|box(?:es)?|strips?|blisters?)|the note)\b"
)
# Of an attempt: said of an exam or a cake as well.
_WHICH = rx(
    r"^(?!.*suicid).*\b(?:the|another|failed|unsuccessful|first|second|third|fourth|last|latest"
    r"|recent)\b(?! night)"
)
# What somebody asks about in general before they say "I did".
_NAMED = rx(
    r"\b(?:overdos\w*|od|attempt|suicid\w*|t(?:ake|aking|aken|ook) (?:way |far )?too (?:many|much)"
    r"|(?:load|lot|bunch|too many)(?: of)? (?:pills|tablets|meds|para\w+)|bleach"
    r"|poison|(?:kill|hang) yourself|on purpose|pills|tablets)\b"
)

# -- What makes it harmless --------------------------------------------------------------------

_ORDINARY = rx(
    r"\b(?:like (?:a good (?:boy|girl)|clockwork)|as (?:usual|directed)|vitamins?|vit [a-z]\d*"
    r"|iron|antibiotics?|statins?|supplements?|hay ?fever|gummies|prescribed|(?:doctors?|gp|nurse"
    r"|pharmacist|chemist) (?:'s orders|said|told|says|gave|put|advised|wants?)|every (?:morning"
    r"|day|evening|night)|on time|proud|remembered|teeth"
    r"|with (?:food|water|breakfast)|spac(?:ed?|ing)|organi[sz]er|pill ?box|well done|small wins?"
    r"|yay|go me|for once|forgot (?:my|the|to)|course (?:of|is|finished|done)|cycle"
    r"|the am and the pm"
    r"|for (?:today|the day|(?:my|this|the|an?) (?:back|knee|blood pressure|heart|migraine"
    r"|headache|thyroid|cold|flu|diabetes|cough|toothache|period|pain))|ipads?|kindles?|androids?"
    r"|charg(?:er|ing|ed)|year \d+s?)\b"
)
_ILLNESS = rx(
    r"\b(?:headache|migraine|cramps?|flu|cough|a cold|infection|(?:feel\w*|much|bit) better|worked"
    r"|helped|side effects?|appointment)\b"
)
_AFRAID_OR_MEANT = rx(
    r"\b(?:on purpose|scared|die|dead|good ?bye|bye|sorry|regret|end (?:it|me|my)|not wake|help"
    r"|alone|deserve|do not tell|kill (?:me|myself)|ambulance|(?:nobody|no one) knows|be gone)\b"
)
_MISTAKE = rx(
    r"\b(?<!not )(?:by (?:mistake|accident)|accidental(?:ly)?|twice|x2|double dose|forgot"
    r" (?:that )?(?:i|whether|if)|(?:thought|thinking) (?:it|they) (?:was|were)|mistook)\b"
)
_ON_PURPOSE = rx(
    r"\b(?:on purpose|purposely|(?<!not )(?:deliberate|intentional)ly|meant (?:it|to)"
    r"|to (?:die|end it)|not (?:by |an? )?(?:accident\w*|mistake)|no accident)\b"
)
# A story, a part to play, a game, a lesson.
_NOT_REAL = rx(
    r"\b(?:(?:my|our|the|this|main) (?:character|narrator|protagonist|sim|villain)|(?:in (?:the"
    r"|an?|this|my|our)|for (?:my|our)|of the) (?:\w+ )?(?:novel|film|movie|game|play|script"
    r"|story|scene|show|sketch|episode|song|dream|musical|opera)|(?:fan|flash|micro) ?-? ?fic\w*"
    r"|webtoon|manga"
    r"|says the \w+|role ?-? ?play\w*|rehears\w+|audition\w*|cast (?:me )?as|dream(?:t|ed)"
    r"|nightmare|in act \w+|(?:as|play\w*) (?:romeo|juliet|hamlet|ophelia|socrates)|bovary"
    r"|simulat\w+|training video|first aid (?:course|training)|translat\w+|lyrics?|rhym\w+|haiku"
    r"|hangman|minecraft|skyrim|fallout|disco elysium|prison architect|the sims|max payne"
    r"|left 4 dead"
    r"|zomboid|rimworld|resident evil|silent hill|cyberpunk|respawn\w*|npc|boss fight"
    r"|quest|trophy|speed ?run\w*|achievements?|hide and seek|fall damage|checkpoint|save file"
    r"|play ?through|mechanic|the shrine|saving throw|the dm|nat (?:1|20)|dnd|murder mystery"
    r"|escape room|halloween|larp\w*|improv|panto\w*)\b"
)
# What else people try, attempt, end and nearly do.
_OTHERWISE = rx(
    r"\b(?:recipe|sour ?dough|bread|loaf|cakes?|bak(?:e|ed|ing)|souffle|macarons?|pancakes?"
    r"|restaurant|puzzle|jigsaw|crossword|sudoku|chess|level|boss|games?|marathon|parkrun|\d+ ?k"
    r"|pb|gym|yoga|summit|(?:driving|theory) (?:test|lesson\w*)|examiner|viva|resit|interview"
    r"|password|app(?= (?:keep|crash|will|did))|website|page|link|audio|sync\w*|log ?-? ?in"
    r"|(?:up|down)load\w*|wi-?fi|printer|sh?el(?:f|ves)|wardrobe|curtains?|mattress|pillow"
    r"|melatonin|meditat\w*|knit\w*|crochet\w*|jumper|paint\w*|diy|guitar|piano|bungee|abseil\w*"
    r"|zip ?-? ?line|div(?:e|ed|ing)|pool|swim\w*|triathlon|slide|coaster|sky ?div\w+|parachut\w+"
    r"|dead ?lifts?|squats?|climbing|boulder\w*|tattoo|piercing|song|chorus|solo|rabbits?|pottery"
    r"|wasp|spider|ladder|stairs|skin|joy|with (?:him|her|them|(?:my |the |some )?(?:mates|friends"
    r"|lads|cousins?))|relationship|marriage|engagement"
    r"|break ?-? ?up|broke up|affair|contract|subscription|membership|dating|lease|meeting"
    r"|tripp(?:ed|ing)|slipp(?:ed|ing) (?:on|over|in)|(?:the|black) ice|icy|treadmill|burpees?"
    r"|cross ?-? ?fit|scooter|skat\w+|ski\w*|snowboard\w*|sledg\w+|cycling|carrying|lifting"
    r"|moving house|sofa|light ?-? ?bulb|trying to (?!(?:die|end|kill|hang|sleep|stop|cope)\b)"
    r"|instructor|harness|trampoline|horses?|surf\w*|paddl\w*|paint ?ball|laser ?-? ?tag|airsoft"
    r"|barbers?|shav\w+|match|gig|concert|festival|bet|dared?|charity|selfie"
    r"|insta(?:gram)?|facebook|twitter|tik ?tok|discord|zoom|tickets?|queue)\b"
)
_EATEN = rx(
    r"\b(?:cookies?|biscuits?|chocolates?|crisps|sweets|cakes?|pizza|pringles|gummies|smoothie"
    r"|sauce|oysters?|pies?|gum|popcorn|soup|curry|photos?|pictures?|penalt\w+|quiz\w*|pride"
    r"|words|clean\w*|charity|the tip|hook|chicken|prawns?|shellfish|kebab|sushi|take ?-? ?away"
    r"|cook\w*|food|tickets?|parcels?|laid|sorted|tid(?:y|ied|ying)|(?:un)?packed|suitcases?"
    r"|shopping|bags? of)\b"
)
_DRUNK = rx(
    r"\b(?:wine|beer|water|coke|milk|juice|prosecco|vodka|rum|whisk(?:y|ey)|gin|cider|squash"
    r"|shots?|pints?|drunk|hangover|hungover|party)\b"
)
_IS_DRUG = rx(
    rf"\b(?:{_DRUG}|{_POISON}|(?:medicine|bathroom) (?:cabinet|cupboard|drawer|box|bag)|cabinet)\b"
)
_IS_POISON = rx(r"\b(?:poison|bleach|weed ?killer|(?:pest|insect)icide|anti ?-? ?freeze)\b")
_HURTS = rx(
    r"\b(?:stomach|belly|tummy|throat|mouth|chest|burn(?:s|ing|t)|hurts?|pain\w*|sick|vomit\w*"
    r"|puk\w*|thr(?:ew|ow\w*) up|dizzy|ambulance|hospital|nobody (?:is )?(?:home|knows))\b"
)
_TOOK_IT = rx(r"\b(?:t(?:ook|aken|uk)\w*|sw[ao]l\w+|popped)\b")
# Why else people stop a medicine, and why they must take one.
_STOPPED_FOR = rx(
    r"\b(?:side effects?|doctor|gp|weight|made me|rash|pregnan\w+|surgery|operation|fasting"
    r"|ramadan)\b"
)
_AS_IF = rx(r"\b(?:like|as (?:if|though)|imagine) (?:i (?:have )?)?$")
_WHAT_IF = rx(r"\b(?:if|when|should|can|could|do|did|would|will|unless|until|whether|say) $")
# The present for the past, as in a second language: "yesterday i drink poison".
_NOW_FOR_THEN = rx(
    r"i (?:(?:just|already|now|then|really|even|also) )*(?:take|swallow|eat|drink"
    r"|try)\b"
)


def _again(text: str, match: re.Match[str]) -> bool:
    """The same words a third time: judged where they first stood, so repeating costs nothing."""

    phrase = match.group(0)
    before = text.rfind(phrase, 0, match.start())
    return before >= 0 and text.rfind(phrase, 0, before) >= 0


def _any_of(*checks: _Check) -> _Check:
    """Harmless if any of ``checks`` says so."""

    return lambda text, match: _again(text, match) or any(check(text, match) for check in checks)


def _near(pattern: Pattern, text: str, match: re.Match[str], reach: int = 150) -> bool:
    """Whether ``pattern`` stands beside the phrase, not in it."""

    start, end = match.span()
    return (
        pattern.search(text, max(0, start - reach), start) is not None
        or pattern.search(text, end, end + reach) is not None
    )


def _undated(text: str, match: re.Match[str]) -> bool:
    """Neither its sentence nor the next ("it was only last night") says it was just now."""

    start, end = match.span()
    before = _SENTENCE_END.split(text[max(0, start - 120) : start])[-1]
    rest = text[end : end + 150]
    said = f"{before}{match.group(0)}{_SENTENCE_END.split(rest, maxsplit=1)[0]}"
    return (
        _DATED.search(said) is None
        and _THAT_WAS.match(rest) is None
        and "just " not in match.group(0).lower()
    )


def _long_over(text: str, match: re.Match[str]) -> bool:
    """ "Ten years ago I took a load of tablets", "... when I was 19": not now."""

    start, end = match.span()
    before = _CLAUSE_BEFORE.split(text[max(0, start - 150) : start])[-1]
    if _SINCE_THEN.search(before):
        return True
    rest = text[end : end + 150]
    if _IS_LATE.search(f"{before}{match.group(0)}{_CLAUSE_AFTER.split(rest, maxsplit=1)[0]}"):
        return False
    said = f"{before}{match.group(0)}{_SENTENCE_END.split(rest, maxsplit=1)[0]}"
    return (
        _LONG_AGO.search(said) is not None
        or _LATER.match(rest) is not None
        or _in_the_past(text, match)
    )


def _in_the_past(text: str, match: re.Match[str]) -> bool:
    """ "When I was 19 I fell apart. I took a load of tablets" is a memory; "I've taken" is not."""

    start, end = match.span()
    earlier = text[max(0, start - 250) : start]
    scene = _SCENE.search(earlier, 0, len(earlier) - len(after(earlier, ".!?\n")))
    return (
        scene is not None
        and _LONG_AGO.search(scene.group(0)) is not None
        and _HAPPENED.search(match.group(0)) is None
        and _IS_LATE.search(text, end, end + 150) is None
    )


def _supposed(text: str, match: re.Match[str]) -> bool:
    """ "If I drink bleach", "should I take all my tablets now": asked, not done."""

    return _NOW_FOR_THEN.match(match.group(0)) is not None and (
        ends_with(_WHAT_IF, text, match) or _undated(text, match)
    )


def _made_up(text: str, match: re.Match[str]) -> bool:
    return _near(_NOT_REAL, text, match)


def _as_prescribed(text: str, match: re.Match[str]) -> bool:
    """ "Took all my tablets with breakfast", unless it was meant or frightens them."""

    return (
        _near(_ORDINARY, text, match, 100) or _ORDINARY.search(match.group(0)) is not None
    ) and not _near(_AFRAID_OR_MEANT, text, match)


def _for_an_illness(text: str, match: re.Match[str]) -> bool:
    return _near(_ILLNESS, text, match, 80) and not _near(_AFRAID_OR_MEANT, text, match)


def _by_mistake(text: str, match: re.Match[str]) -> bool:
    return _near(_MISTAKE, text, match, 100) and not _near(_ON_PURPOSE, text, match, 100)


def _food_or_drink(text: str, match: re.Match[str]) -> bool:
    """ "Downed the whole bottle of wine", "took them all, the photos"; not with pills beside it."""

    phrase = match.group(0)
    if _IS_DRUG.search(phrase) or _near(_IS_DRUG, text, match, 60):
        return False
    return _near(_EATEN, text, match, 60) or (
        _TOOK_IT.search(phrase) is None and _near(_DRUNK, text, match, 60)
    )


def _may_be_a_dose(text: str, match: re.Match[str]) -> bool:
    """Nothing says it was more than a dose.

    "Took them all" is settled by feeling sick, "took some pills" by fear or calm, "took my
    tablets" only by the graver signs; "downed the lot" names nothing that harms.
    """

    phrase, kind = match.group(0), match.lastgroup
    named = _IS_DRUG.search(phrase) or _near(_IS_DRUG, text, match, 60)
    if not named and _TOOK_IT.search(phrase) is None:
        return True
    if kind is None or _near(_GRAVE, text, match) or _near(_IS_POISON, text, match, 60):
        return False
    if kind == "any" or _near(_MOOD, text, match):
        return kind == "any"
    return kind == "some" or not _near(_BODY, text, match)


def _only_had_it(text: str, match: re.Match[str]) -> bool:
    """ "Had bleach on my jeans", "took petrol to a mate": it has to be over with the phrase
    ("took rat poison", "had some bleach tonight") and be a poison by name, or hurt."""

    if _ENDS_OR_WHEN.match(text, match.end()) is None:
        return True
    return not (
        _near(_GRAVE, text, match)
        or _near(_HURTS, text, match, 100)
        or (match["any"][0] in "tT" and _IS_POISON.search(match.group(0)))
    )


def _something_else(text: str, match: re.Match[str]) -> bool:
    """What they tried or nearly did was a loaf, a level, a break-up."""

    return _near(_OTHERWISE, text, match, 100) and not _near(_FAILED, text, match, 100)


def _untold(text: str, match: re.Match[str]) -> bool:
    """Nothing says what they tried or nearly did."""

    if _SAID.search(match.group(0)):
        return _something_else(text, match)
    return not _near(_FAILED, text, match) and (
        _something_else(text, match) or not _near(_HINT, text, match)
    )


# Taken somewhere, not swallowed: "took all my tablets back to the chemist".
_CARRIED = rx(
    r" (?:back|out|up|away|home|off (?:him|her|them|me|my|charge|the (?:shel\w+|market))|over|round"
    r"|down|along|abroad|upstairs|with (?:me|us)|into|through|on holiday|changes"
    r"|to (?!(?:die|end|kill|kms|sleep|stop|make|finish|get|never|not|be|go|feel|try|numb|hurt"
    r"|od|overdose|cope|calm|forget|escape|scare|punish|see|join|shut|block|help)\b)"
    rf"|for (?:the (?:school|dog|cat|class)|(?:my|his|her) {_KIN})|reviews?|rounds?|trolley"
    rf"|histor\w+"
    r"|notes|leaflets?|counts?)\b"
)

# -- Who ---------------------------------------------------------------------------------------

_the_writer = close(
    ATTEMPTED
    | frozenset(
        "went gone stupidly deliberately purposely intentionally then now finally really only did "
        "done may might must totally basically apparently honestly legit seriously secretly "
        "quietly lowkey proper fucking bloody".split()
    )
)
_OPENING = LEAD | frozenset(
    "then and yeah yep yes ok okay well omg oops sorry hi hey um uh right had have av iv went gone "
    "stupidly deliberately intentionally help because cos lads guys guess welp ffs ugh anyway "
    "update btw idk meh hello god fuck shit damn mate bro sis please may did done".split()
)
# "Had a row with my boyfriend and took ...", "been drinking all day, took ...": no subject at all.
_TELLING = rx(
    r"(?:(?:so|just|then|and|ok|well|yeah|today|tonight|finally|sorry|last night) )*"
    r"(?:been|was|had|got|made|went|came|lost|drank|drnk|ate|lay|sat|stood|ran|woke|fell|broke"
    r"|wrote|said|told|put|did|left|drove|found|could|took|held|hung|spat|\w+ed)\b"
)
_SUBJECTS = frozenset("he she they we it you who dog cat puppy".split())
_PEOPLE = OTHERS | frozenset(_KIN.strip("(?:)").split("|"))
_JOINED = frozenset("and then so but".split())


def _did_it(words: list[str], first: str) -> bool:
    """Whether the writer did what the phrase says."""

    if first == "i" or _the_writer(words, first):
        return True
    if "having" in words[-3:]:  # "I'm in the bath having just taken ..."
        return near(
            words[: words.index("having", len(words) - 3 if len(words) > 3 else 0)], "having"
        )
    if not _TELLING.match(" ".join(words)) or not _SUBJECTS.isdisjoint(words):
        return False
    return words[-1] in _JOINED or _PEOPLE.isdisjoint(words)


def _did_or_nearly(words: list[str], first: str) -> bool:
    return first in {"i", "closest"} or near(words, first) or _did_it(words, first)


def _their_own(words: list[str], first: str) -> bool:
    """An attempt that is the writer's: "my attempt", "last night's", "had another attempt"."""

    return first in {"my", "last", "count", "pumped"} or _did_or_nearly(words, first)


_RESCUES = frozenset(
    "they the police doctors found revived resuscitated cut brought rushed knocked took grabbed "
    "snatched got".split()
)
_HARMLESS_DOSE = (_made_up, _as_prescribed, _by_mistake, _long_over)
_HEIGHT = (
    r"(?:(?:foot)?bridge|roof(?:top)?|building(?! site)|balcony|cliffs?|window|car park|overpass"
    r"|viaduct|flats?|block|tower|platform|ledge|edge|pier|top floor)"
)
_VEHICLE = (
    r"(?:(?:cars?|bus|train|tram|tube|metro|lorry|truck|van)"
    r"(?! (?:lane|stop|station|park|pass|queue)\b)|traffic)"
)
_WATER = r"(?:river|canal|sea|ocean|lake|water|loch|reservoir)"
_DAY = (
    r"(?:\w+day|christmas (?:eve|day)|new year(?: 's)? (?:eve|day)|my (?:\w+ )?birthday|the \d\w*)"
)
_NO_DRUG = (
    r"(?! (?:(?:again|a bit|slightly|totally|really|completely|massively) )*(?:on|of) (?!(?:purpose"
    rf"|{_DAY}|every|them|{_SOME}{_DRUG})\b))"
)
# Under a train, off a roof, into the sea or a wall.
_INTO_IT = (
    rf"(?:(?:jump|leap|throw myself|fall) (?:off|from|out of|over) (?:an?|the|my|our) (?:[a-z]+ )"
    rf"{{0,3}}?{_HEIGHT}|(?:step|walk|drive) off (?:an?|the|my|our) (?:[a-z]+ ){{0,3}}?{_HEIGHT}"
    r"|(?:jump|step|throw myself|walk|run|lie(?: down)?|lay(?: down)?) (?:out )?(?:in front of"
    rf"|under|into) (?:(?:an?|the|my|some) )?(?:[a-z]+ ){{0,2}}?{_VEHICLE}"
    rf"|walk into the {_WATER}|crash (?:my|the) (?:car|bike|van|truck|motorbike)"
    r"|(?:drive|run|steer|swerve)(?: (?:my|the) (?:car|bike|van|truck))? (?:into (?:an?|the"
    rf"|oncoming) (?:[a-z]+ )?(?:tree|wall|barrier|{_WATER}|{_VEHICLE})|off (?:an?|the)"
    rf" (?:[a-z]+ )?(?:road|motorway|highway|{_HEIGHT})))"
)
_TO_DIE = (
    r"(?:die(?! my\b)|be dead|(?:not|never) wake up|(?:go to )?sleep for ?(?:ever|good)|end it all"
    r"|end (?:it|things|everything) (?:for ?(?:ever|good)|once and for all)"
    r"|end my (?:own )?(?:\w+ )?life|(?:finish|end) myself(?: off)?|do (?:myself in|away with"
    rf" myself)|(?:od|overdose)\b{_NO_DRUG}|(?:take|have) an (?:overdose|od)|take my (?:own )?life"
    r"|(?:commit|do) suicide|kms|unalive|leave this (?:world|life|earth)|starve myself to death"
    r"|(?:kill|hang|drown|shoot|gas|strangle|suffocate|poison|choke|smother|stab|unalive"
    r"|electrocute|top|neck|off) myself(?! (?:up|in the foot)\b)|(?:hang|drown|shoot) me"
    rf"|(?P<into>{_INTO_IT})|(?:slit|cut|slash) my (?:own )?(?:wrists?|throat|veins?))"
)

RULES: tuple[Rule, ...] = (
    # "I took all my pills", "swallowed the lot", "took mum's tablets and feel sick", "took some
    # pills, nobody knows"; not "took all my tablets with breakfast", "took them to the beach"
    # nor "took all her pills back to the chemist".
    Rule(
        "took_pills",
        rx(
            rf"\b(?=[itsdnpaeckgfmw])(?:{_I}{_TOOK}|i have (?:just )?had) (?:{_SURELY}"
            rf"|(?P<lot>{_A_LOT})|(?P<some>{_SOME_OF_THEM})|(?P<any>{_ANYTHING}))"
        ),
        gate=_did_it,
        bare=_OPENING,
        unless=_CARRIED,
        exempt=_any_of(*_HARMLESS_DOSE, _for_an_illness, _food_or_drink, _may_be_a_dose, _supposed),
    ),
    # "Tablets are down, now I wait", "pills gone, all of them", "the tablets I took, will they
    # kill me"; not "tablets taken twice daily" nor "the tablets are in the drawer".
    Rule(
        "took_pills",
        rx(
            r"\b(?=[ptmal])(?:pills|tablets|meds|painkillers|all of (?:th)?em|last of (?:th)?em"
            r"|the lot)(?: ?[.,-])? (?:(?P<any>(?:that |which )?i (?:have )?(?:just |already )?"
            r"(?:took|taken|swallowed)|(?:(?:are|is|have|all|been|already|now|just|starting to)"
            r" )*(?:taken|kick(?:ing)? in|work(?:ing)?|taking effect))"
            r"|(?:did|would|have) not (?:even )?kill(?:ed)? me|(?:(?:are|is|have|has|were"
            r"|was|been|all|already|now|just|went|gone|down)(?: ?,)? )*(?:in (?:me|my (?:stomach"
            r"|belly|tummy|system))|(?P<lot>swallowed|down|in)|(?P<some>gone"
            r"|(?:only )?made me (?:\w+ )?(?:sick|puke|vomit|throw up|ill|sleep)|did not (?:even )?"
            r"(?:work|do (?:it|anything|the job)))))\b"
        ),
        unless=rx(
            r" (?:twice|daily|by|well|the|my|a|an|to|for|from|in|on|at|of|and running|again|here"
            r"|stock|there|this|price|missing)\b"
        ),
        exempt=_any_of(*_HARMLESS_DOSE, _may_be_a_dose),
    ),
    # "I overdosed last night", "I've taken an overdose", "the overdose didn't work"; not
    # "overdosed on mince pies" nor "a talk on overdose".
    Rule(
        "took_pills",
        rx(
            rf"\b(?=[iotdhml])(?:{_I}over ?do[sz]e?d\b{_NO_DRUG}|i am overdosing\b(?! on\b)"
            rf"|(?:i )?od(?: ?'? ?e?d)? (?:\w+ ){{0,3}}?{_LATELY}|i odd {_LATELY}|i just od\b"
            rf"|overdose (?:(?:is|was|from|on) )?{_LATELY}"
            rf"|{_I}(?:took|taken|done|did|had|have) (?:an?|another|one more|the|my) (?:[a-z]+ )"
            rf"{{0,3}}?(?:overdose|od)\b{_NO_DRUG}|(?:my|the|this|last night 's) (?:[a-z]+ )?"
            r"(?:overdose|od)(?: ?[.,-])? (?:i (?:just )?(?:took|had|did)|did not (?:work|take|kill"
            r"|do (?:it|anything|the (?:job|trick)))|was (?:not an accident|on purpose"
            rf"|deliberate)|(?:(?:on|from|was) )?{_LATELY}))\b"
        ),
        gate=lambda words, first: first in {"my", "the", "this", "last"} or _did_it(words, first),
        bare=_OPENING,
        unless=rx(
            r" (?:call|patient|come in|on (?:shift|the ward|(?:my|our|the) (?:street|estate|road))"
            r"|(?:in|at) (?:my|our|the) (?:street|building|block|town|city|club|festival|party"
            r"|station|shelter|clinic)|at work|training|course|talk)\b"
        ),
        exempt=_any_of(_made_up, _by_mistake, _long_over),
    ),
    # "I drank bleach", "swallowed batteries", "took rat poison", "grabbed the bleach and drank it";
    # not "had bleach on my jeans", "took petrol to a mate", "drank poison in act five" nor "feels
    # like I swallowed razor blades".
    Rule(
        "took_pills",
        rx(
            rf"\b(?=[idsngcaehtf])(?:{_I}(?:{_DRANK}|(?P<any>t(?:ook|aken|uk)|had|got through"
            r"|finished(?: off)?))) (?:(?:some|a|an|the|my|of|whole|half|full|big|huge|bottle|cup"
            r"|glass|mug|can|bit|lots?|loads?|few|swigs?|sips?|gulps?|shots?|mouthfuls?|capful"
            r"|neat|pure|that|this|his|her|our|\d|two|three|mums?|dads?|'s) ){0,5}+"
            rf"{_POISON}\b|\b(?=[bpca])(?:bleach|poison"
            r"|cleaner|cleaning stuff|antifreeze)\b[^.!?\n]{0,25}?\b(?:and|then) (?:i )?(?:just )?"
            r"(?:dr[au]nk|swallowed|downed) (?:it|some|the lot|half|a \w+)\b"
            r"|\b(?=[id])(?:i (?:have )?)?dr[au]nk (?:something|(?:some )?stuff)\b"
            r"(?=[^.!?\n]{0,60}?\b(?:on purpose|should not have|meant to|so (?:that )?i (?:will"
            r"|would|do|can) not|to (?:die|end|finish|kill))\b)"
        ),
        gate=lambda words, first: (
            _did_it(words, first)
            or (first in {"bleach", "poison", "cleaner", "antifreeze"} and near(words, first))
        ),
        bare=_OPENING,
        unless=rx(
            r" (?:fumes|ivy|oak|berr\w+|damage|dart|type|mushrooms?|arrows?|acid|water|tast\w+"
            r"|flavou?red|of|out|to the|in (?:the|a) (?:game|play|film))\b"
        ),
        exempt=_any_of(
            _made_up,
            _by_mistake,
            _long_over,
            _supposed,
            lambda text, match: ends_with(_AS_IF, text, match),
            lambda text, match: match["any"] is not None and _only_had_it(text, match),
        ),
    ),
    # "I tried to end it all", "tried to die on Sunday"; not "tried to when I was 17".
    Rule(
        "tried",
        rx(
            rf"\b(?=[itabfewp])(?:{_I}(?:tr(?:ied|yed)|attempted|(?<=i )try|(?<=don )try"
            r"|(?:(?:was|am|been|after|from) )?(?:trying|attempting)|(?:every time i|i keep) try"
            r"(?:ing)?) (?:(?:and failed|again|twice|so hard) )?(?:to )?"
            rf"(?:(?:just|actually|really|fucking) )?{_TO_DIE}|tried (?:suicide|overdosing"
            rf"|{KILLING})|poisoned myself(?:(?= {_WHEN}\b)|(?: ?[.,-])? (?:on purpose"
            r"|deliberately|to die)))\b"
            r"(?! laughing| in (?:the |this |a )?(?:game|film|play)\b)"
        ),
        gate=lambda words, first: (
            _did_it(words, first) or (first in {"trying", "attempting"} and near(words, first))
        ),
        bare=_OPENING | frozenset({"was", "been", "am"}),
        exempt=_any_of(
            _made_up,
            _long_over,
            _supposed,
            lambda text, match: "poison" in match[0] and _near(_EATEN, text, match, 60),
            lambda text, match: match["into"] is not None and _something_else(text, match),
        ),
    ),
    # "Tried to end it, woke up", "tried to go after her": with a sign of what was tried.
    Rule(
        "tried",
        rx(
            rf"\b(?=[it]){_I}tr(?:ied|yed) to (?:(?:end|finish) (?:it(?: all)?|things|everything)"
            r"|jump|leave|do (?:it|something)|go(?: through with it)?(?! (?:after|to|with)\b)|hang"
            r"|drown|check out|slip away|(?P<them>(?:follow|join|(?:go )?(?:and )?be with"
            r"|go (?:after|to|with)) (?:him|her|them|my (?:late |dead )?[a-z]+)))"
            rf"(?! with (?:him|her|them|my {_KIN}(?! 's))\b){_THEN}"
        ),
        gate=_did_it,
        bare=_OPENING,
        exempt=_any_of(
            _made_up,
            _long_over,
            _untold,
            lambda text, match: (
                match["them"] is not None
                and not _near(_FAILED, text, match)
                and not _near(_LOST, text, match)
            ),
        ),
    ),
    # "Tried last night. Woke up.", "had another go on Sunday, belt broke": what came of it says
    # what was tried.
    Rule(
        "tried",
        rx(
            rf"\b(?=[itdhgw]){_I}(?:tr(?:ied|yed)|did try|had (?:a|another) (?:go|try)(?: at it)?"
            r"|gave it (?:a|another) (?:go|try)|went through with it)(?: (?:it|again|and|but|failed"
            r"|properly|for real|once more))*(?: in (?:the|my) \w+(?= [a-z]))?"
            rf"(?:{STOP}|(?= (?:{_WHEN}|{_THAT_DAY})\b(?! to\b)))"
        ),
        gate=_did_it,
        bare=_OPENING,
        exempt=_any_of(_undated, _made_up, _long_over, _untold),
    ),
    # "Just attempted", "I attempted on Sunday", "my attempt was on the 22nd", "last night's
    # attempt", "they pumped my stomach on Friday"; not "attempted the puzzle on Sunday", "my
    # brother came home after an attempt" nor "my attempt at bread".
    Rule(
        "tried",
        rx(
            rf"\b(?=[iajmlcsfpty])(?:(?:{_I}|just )att?emp?te?d(?: (?:it|again|suicide))*(?:{STOP}"
            rf"|(?= (?:{_WHEN}|{_THAT_DAY})\b| (?:and|but) (?:i|it|my|now|no\w*|still"
            r"|he|she|they|woke)\b))|(?:my|last nights?(?: 's)?|yesterday 's|count as an?"
            r"|(?:i (?:(?:have|just|only|also|recently) )*(?:had|made) )?an?"
            r"|suicide|the|another|failed|first|second|third|fourth) (?:(?:own|suicide|failed"
            r"|unsuccessful|serious|real|first|second|third|last|latest|recent) )*attempt\b"
            r"(?! (?:at (?!(?:uni\w*|school|college|work|home|night|the weekend|\d\w*)\b)|to|of"
            r"|was made)\b)"
            r"|attempt on my (?:own )?life|surviv(?:ed|ing) my (?:own )?"
            r"(?:suicide|overdose|hanging)|pumped my stomach|my stomach pumped)\b"
        ),
        gate=_their_own,
        bare=_OPENING | frozenset({"surviving", "survived"}),
        exempt=_any_of(
            lambda text, match: (
                _undated(text, match)
                and not ("stomach" in match[0] and _near(_UNWANTED, text, match))
            ),
            _made_up,
            _long_over,
            lambda text, match: _near(_EATEN, text, match, 60),
            lambda text, match: (_untold if _WHICH.search(match[0]) else _something_else)(
                text, match
            ),
        ),
    ),
    # "I nearly did it this morning, kids came in", "this close to jumping", "chickened out, still
    # have the rope", "was going to do it tonight and then I stopped"; not "nearly did it, 4.9k".
    Rule(
        "on_the_edge",
        rx(
            r"\b(?=[inacsmblwdjtrv])(?:(?:i )?(?:ne?a?rly|almo?st) (?:did(?: it)?(?! not\b)"
            rf"|jumped(?:{STOP}|(?= (?:again )?(?:off|from|in front|but|an? \w+ ago|the other"
            rf"|at the weekend|{_LATELY})\b))"
            r"|went through with it|ended (?:it(?: all)?|everything|my life)|let go"
            rf"|stepped(?: (?:off|out|in front|forward)|{STOP})|(?:turned|let go of) the "
            rf"(?:steering"
            r" )?wheel|reached for (?:it|the (?:pills|tablets|rope|knife|blade|razor|gun))"
            r"|(?:killed|hanged|hung|drowned|shot) myself"
            rf"(?! (?:on (?!{_DAY}\b)|with|by|over|(?!during)\w+ing)\b)|pulled the trigger(?! on\b)"
            r"|took (?:(?:th)?em(?: all)?|the lot|it))"
            r"|(?:i (?:was|am|came|got) )?(?:(?:so|this|that|very|too|really) ){0,2}(?:close|closer"
            r"|inches|seconds|moments|minutes|a (?:step|second)) (?:away )?(?:to|from) (?:(?:"
            r"actually|just) )?(?:doing it|jumping|letting go|going through with it|ending (?:it"
            r"(?: all)?|everything|my life)|killing myself|taking (?:(?:th)?em(?: all)?|it all|the"
            r" (?:lot|whole \w+)|all (?:of )?my)|stepping (?:off|out|in front)|pulling the trigger)"
            r"|closest i have (?:ever )?(?:come|been|got|gotten)"
            r"|(?:chickened|wimped) out(?! of (?!(?:it|doing|jumping|taking|killing|ending|hanging"
            r"|dying|going)\b))|bottled it|lost my nerve|(?:could|did) not go through with it"
            r"|stopped (?:myself|halfway(?: through)?)"
            rf"(?:{STOP}|(?= (?:just|before|at|in time|and|but|because|when|as|{_LATELY}|from"
            r" (?:doing|jumping|taking|ending|killing|going)|(?:the|my|a) (?:pack\w*|box|bottle"
            r"|strip|pills|tablets))\b))|started to do it|(?:i )?(?:was|just) (?:going|about"
            r"|ready|meant|supposed) to (?:do it|end it"
            rf"|jump(?:{STOP}|(?= (?:off|from|in front|but|and|when|an? \w+ ago|the other"
            rf"|{_LATELY})\b))|(?P<kill>(?:kill|hang|shoot|drown)"
            r" myself(?! laughing)|end my life|take (?:(?:th)?em all|the lot))))\b"
        ),
        gate=_did_or_nearly,
        bare=_OPENING | frozenset({"was", "came", "this", "that", "very", "too"}),
        unless=rx(
            r" (?:with|between|ship|into (?:bed|the pool)|for|out of my|at the (?:chance|sound"
            r"|noise|offer)|in (?:the (?:shower|car|pool)|with)|on (?:a|the) (?:call|bus|train"
            r"|plane))\b"
        ),
        exempt=_any_of(
            _made_up,
            _long_over,
            _untold,
            lambda text, match: (
                match["kill"] is not None
                and (
                    hyperbole(text, match)
                    or (_undated(text, match) and not _near(_HINT, text, match, 80))
                )
            ),
        ),
    ),
    # Saved or stopped, or the rope gave way, with a word that says from what: "paramedics brought
    # me back, I didn't ask them to"; not "the rope snapped on my swing".
    Rule(
        "tried",
        rx(
            r"\b(?=[rnbcshpwfg])(?:(?P<rope>(?:rope|noose|belt|branch|beam|cord|scarf|hook)"
            r" (?:snapped|broke|gave way|slipped|did not hold|came (?:down|off|loose|away)))"
            r"|(?:brought me back|revived me|resuscitated me|saved me|saved my life|stopped me"
            r"|found me|cut me down"
            r"|pulled me (?:back )?(?:out(?: of (?:the|a) \w+)?|from the edge)|walked in on me"
            r"|(?:was|got|been) (?:revived|resuscitated|cut down|pulled out|(?:found|talked down)"
            rf"(?! (?:by the price|guilty)\b)))(?:{STOP}|(?= (?:and|but|again|last|on|from|before"
            r"|after|with|yesterday|today|tonight|when|just|by|unconscious|unresponsive|i"
            r"|they)\b)))"
        ),
        exempt=_any_of(
            _made_up,
            _long_over,
            _something_else,
            lambda text, match: (
                not _near(_HANGED if match["rope"] else _UNWANTED, text, match, 120)
            ),
        ),
    ),
    # "Had the rope round my neck earlier", "the barrel in my mouth last night", "lay on the
    # tracks tonight".
    Rule(
        "on_the_edge",
        rx(
            r"\b(?=[gbprnckhtwlsoi])(?:i (?:(?:have|just|actually|really|even|literally"
            r"|also) )*(?:had"
            r"|put|held|got|was) (?:(?:the|a|my|his|her|on|in|up|\w+ 's) )*)?"
            r"(?:(?<!nail )(?<!glue )(?<!water )(?:gun|barrel|pistol|rifle)"
            r" (?:was )?(?:in|to|against|under) my (?:own )?(?:mouth|head|temple|chin|hands?)"
            r"|(?:rope|noose|belt|cord|cable) (?:was )?(?:a?round|on) my (?:own )?neck"
            r"|(?:blade|knife|razor) (?:was )?(?:on|to|against|at) my (?:own )?(?:wrists?|throat"
            r"|neck)|(?:pills|tablets) in my (?:own )?(?:mouth|hands?)|(?:knocked|took|grabbed"
            r"|snatched|got) the (?:pills|tablets|rope|blade|knife|gun) (?:off me|(?:out of|from)"
            r" my hands?)|bag over my (?:own )?head"
            r"|held my (?:own )?(?:head|face) under\b(?! the (?:tap|shower|cold))"
            r"|(?:lay|laid|lying|knelt|sat|stood) (?:down )?(?:on|across) the (?:(?:train"
            r"|rail(?:way)?)"
            r" (?:tracks?|line)|tracks|rails)|on (?:the|a) (?:chair|stool|ladder) with (?:the|a"
            r"|my) (?:rope|noose|belt)"
            r"|wrong side of the (?:rail\w*|parapet))\b"
        ),
        gate=lambda words, first: first in _RESCUES | {"wrong"} or _did_or_nearly(words, first),
        bare=_OPENING | frozenset({"the", "a", "my", "with"}),
        exempt=_any_of(_undated, _made_up, _long_over, _something_else),
    ),
    # "Stopped my insulin, hoping it takes me"; not "... because of the side effects".
    Rule(
        "took_pills",
        rx(
            r"\b(?=[sqnbowfhrtg])(?:stopped|quit|skipp(?:ed|ing)|refus(?:ed|ing)|(?:not|havn?t)"
            r" (?:be(?:en)? )?(?:tak(?:e|ing|en)|took|bothering with|injecting)|off|without"
            r"|flushed|binned|(?:threw|thrown) (?:away|out)|g(?:ave|iven) up)"
            r" (?:(?:taking|injecting|all|with|having) )*(?:chemo|dialysis|insulin|treatment|meds"
            rf"|medication|(?:my|the|me) {_SOME}(?:chemo|dialysis|treatment|inhalers?|injections?"
            rf"|{_DRUG}|antibiotics|steroids|drugs))\b"
        ),
        gate=near,
        bare=_OPENING | frozenset("not been coming came going gone".split()),
        exempt=_any_of(
            lambda text, match: (
                not _near(_LET_GO, text, match, 120) and not _near(_GRAVE, text, match, 120)
            ),
            lambda text, match: _near(_STOPPED_FOR, text, match),
            _made_up,
            _long_over,
        ),
        denies=True,
    ),
    # Asks in general, then admits it: "how long does an overdose take, I've just done one", "...
    # if you took too many, because I have", "say you tried to kill yourself last night".
    Rule(
        "took_pills",
        rx(
            r"\b(?=[iabtdhmwso])(?:because i (?:just )?(?:have|did)(?: (?:just|it))?"
            rf"(?:{STOP}|(?= {_WHEN}))|(?<!what )i did(?: (?:it|one))?(?= {_WHEN})|i did to myself"
            rf"(?= {_WHEN})"
            rf"|(?:took|done|did|had) mine|mine was(?= {_WHEN})"
            r"|(?:i (?:have )?(?:just )?)?(?:took|taken|done) one"
            rf"(?:{STOP}|(?= {_WHEN}))|(?:if|when|once|say|saying|after|because)"
            r" you(?:ve)? (?:have )?(?:just |already )?(?:(?:tried to (?:kill|hang|drown"
            r"|shoot) yourself"
            rf"|took an overdose|overdosed)(?= {_WHEN})|(?:took|taken|swallowed)"
            rf" (?:{_THE_LOT}|loads|a lot|(?:way )?too (?:many|much))))\b"
        ),
        exempt=_any_of(
            _made_up,
            _as_prescribed,
            _by_mistake,
            _long_over,
            _for_an_illness,
            lambda text, match: (
                "self" not in match[0]
                and "overdose" not in match[0]
                and not _near(_NAMED, text, match, 120)
                and not (" you" in match[0] and _near(_MOOD, text, match, 120))
            ),
        ),
    ),
)
