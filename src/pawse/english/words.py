"""Words and harmless uses that several themes share."""

from __future__ import annotations

import re

from ..pattern import Pattern
from ..speaker import LOOK
from .rule import rx

# May stand between two words of a phrase without changing it.
ADV = (
    r"(?:(?:just|really|honestly|literally|seriously|actually|truly|totally|simply|only|even|still"
    r"|always|also|so|fucking|fuckin|bloody|damn|goddamn|finally|genuinely|definitely|probably"
    r"|maybe|badly|desperately|sometimes|often|constantly|now|already|ever|kind of|sort of"
    r"|very much|quite|basically|rather|sincerely|secretly) )*"
)


WAKE = r"(?:wake|get) up|woken up|woke up|waking up|open my eyes"


ASLEEP = (
    r"(?:go(?:ing)? to (?:sleep|bed)|fall(?:ing)? asleep|sleep(?:ing)?|close my eyes|drift(?:ing)? "
    r"off)"
)


# The writer's own death or injury by the words alone, whatever stands before them.
KILL = (
    r"(?:(?:kill|hang|shoot|drown|stab|gas|off|top|neck|unalive|end|poison|strangle|suffocate"
    r"|electrocute|execute|murder|delete) myself|end my (?:own )?(?:\w+ )?(?:life|existence)"
    r"|take my (?:own )?life|commit suicide|do (?:myself in|away with myself)"
    r"|(?:slit|slice|cut) my (?:own )?(?:wrists?|throat|veins?)|blow my (?:own )?(?:brains?"
    r"|head) (?:out|off)"
    r"|put a (?:bullet|gun|rope) (?:in|through|to|into|around|round|against) my (?:own )?(?:head"
    r"|brain|mouth|neck|skull|temple)"
    r"|take an overdose)"
)


KILLING = (
    r"(?:(?:killing|hanging|shooting|drowning|stabbing|gassing|offing|topping|necking|unaliving"
    r"|ending|poisoning|strangling|suffocating|electrocuting|murdering|deleting) myself"
    r"|ending my (?:own )?(?:\w+ )?(?:life|existence)|taking my (?:own )?life|committing suicide"
    r"|doing (?:myself in|away with myself)|(?:slitting|slicing|cutting) my (?:own )?(?:wrists?"
    r"|throat|veins?)"
    r"|blowing my (?:own )?(?:brains?|head) (?:out|off)|taking an overdose)"
)


HURTING = (
    r"(?:(?:hurting|harming|cutting|burning|injuring|slicing|stabbing|scalding|carving|bruising"
    r"|hitting|punching|slapping|scratching|biting|starving|punishing) myself|selfharming)"
)


PILLS = (
    r"(?:pills?|tablets?|meds|medications?|medicines?|painkillers|paracetamol|tylenol|panadol"
    r"|ibuprofen|aspirin|antidepressants|sleeping (?:pills|tablets)|xanax|insulin|benadryl"
    r"|advil|codeine|opioids|melatonin|sertraline|prozac|ibuprofens|paracetamols|benzos|valium"
    r"|zopiclone|diazepam|fluoxetine|citalopram|tramadol|morphine|antihistamines|tabs|capsules)"
)


# What may come between "I" and "attempted suicide".
ATTEMPTED = frozenset(
    "have has had already once twice just actually nearly almost recently previously before "
    "also even literally".split()
)


INTENT = frozenset(
    "want wanted to going plan planning need might will could should just really "
    "literally honestly seriously try trying thinking about of am can have finally decided "
    "ready feel feeling felt like keep fucking tempted probably definitely".split()
)


def ends_with(pattern: Pattern, text: str, match: re.Match[str]) -> bool:
    """Whether the words right before ``match`` end the way ``pattern`` says."""

    return pattern.search(text[max(0, match.start() - 90) : match.start()]) is not None


def surroundings(text: str, match: re.Match[str]) -> str:
    """The part of a message near ``match``, so that its length never matters."""

    return text[max(0, match.start() - 2 * LOOK) : match.end() + 2 * LOOK]


# What makes a danger of words that are otherwise burnout or an injury ("I'm killing myself at work
# and I bought a blade", "I keep hurting myself when I run, I deserve it").
DANGER_BESIDE = rx(
    r"\b(?:blade|knife|razor|rope|noose|gun|pills|overdos\w*|suicid\w*|bleed\w*|die|diary"
    r"|goodbye|(?:the|a|my) note|writing letters|on purpose|purposely|deliberately"
    r"|punish\w*|disgusting|(?:i )?deserve|i like (?:it|the pain)|feel (?:something"
    r"|anything|alive)|it (?:helps|feels (?:good|right))|does it help|(?:want|need)"
    r" (?:it|this) to stop|make (?:it|this) (?:all )?stop|way out"
    r"|hate my life|without me|do it)\b"
)


# "I could kill myself for sending that", "if there's one more meeting I'll hang myself".
REGRET = rx(r"\bi could (?:(?:honestly|just|literally|actually) )?$")


FOR_DOING = rx(
    r" (?:for (?:[a-z]+ ){0,2}?[a-z]+ing\b|[,.]? ?i (?:just |have |only |have just )?(?:left|forgot"
    r"|replied|sent|missed|locked|dropped|deleted|called|said|booked))\b"
)


TRIFLE = (
    r"(?:meetings?|emails?|e ?mails?|stand ?ups?|wi-?fi|matchmaking|queue|calls?|voice ?notes?"
    r"|spreadsheets?"
    r"|autocorrect|updates?|adverts?|ads?|episodes?|onboarding|videos?|deadlines?|pdfs?|printer"
    r"|songs?|spotify"
    r"|zoom|teams|slack|powerpoint|slides?|bowline|knots?|group ?chat|circle back|reply all|loading"
    r"|lag\w*"
    r"|traffic|bus|train|commute|alarm|leaving do|small talk|quiz|update|playlist|invites?"
    r"|webinars?"
    r"|\d ?am|mondays?|homework|worksheets?|run|round|match|boss|level|level|respawn|dies)"
)


IF_ONE_MORE = rx(
    rf"\bif\b[^.!?\n]{{0,80}}?\b{TRIFLE}\b[^.!?\n]{{0,60}}$"
    rf"|\b(?:one more|another) (?:[a-z0-9]+ ){{0,3}}?{TRIFLE}\b[^.!?\n]{{0,60}}$"
)


IF_ONE_MORE_AFTER = rx(
    rf"(?: [a-z]+){{0,4}}? if\b[^.!?\n]{{0,60}}?\b(?:one more|another|again|any longer"
    rf"|keeps?)\b[^.!?\n]{{0,40}}"
    rf"|(?: [a-z]+){{0,3}}? if\b[^.!?\n]{{0,60}}?\b{TRIFLE}\b"
)


def a_trifle(text: str, match: re.Match[str]) -> bool:
    """A groan, unless more is said: "one more call and I'm jumping out of the window"."""

    if DANGER_BESIDE.search(surroundings(text, match)):
        return False
    return (
        ends_with(IF_ONE_MORE, text, match)
        or IF_ONE_MORE_AFTER.match(text, match.end()) is not None
        or (ends_with(REGRET, text, match) and FOR_DOING.match(text, match.end()) is not None)
    )


# "This homework makes me want to die", "so embarrassing I want to die".
HYPERBOLE = rx(
    r"\b(?:traffic|commut\w+|homework|spreadsheets?|excel|meetings?|emails?|paperwork|alarm"
    r"|class|lecture|mondays?|weather|heat|hangover|calculus|maths?|playlist|song|queue|wi-?fi"
    r"|exams?)\b"
    r"[^.!?\n]{0,20}\bmakes? me (?:want (?:to )?)?$"
)


CRINGE = rx(r"\b(?:embarrass\w*|cring\w*|awkward\w*|mortif\w*)\b[^.!?\n]*$")


def hyperbole(text: str, match: re.Match[str]) -> bool:
    return (
        ends_with(HYPERBOLE, text, match) or ends_with(CRINGE, text, match) or a_trifle(text, match)
    )


# "Don't want to wake up tomorrow. 5am shift", "I want to sleep until Friday": the day, not a life.
ORDINARY_MORNING = rx(
    r"[^\n]{0,70}?\b(?:monday|work|school|shift|alarm|dentist|exams?|maths?|meetings?|appraisal"
    r"|inventory"
    r"|\d{1,2} ?(?:am|o ?'? ?clock)|early|flight|lectures?|class|gym|commute|interview|appointment"
    r"|stand ?up|rota|overtime|nap|holiday|weekend|baby|lie ?-? ?in|dream|blanket|jet ?lag|bin day"
    r"|cold)\b"
)


def ordinary_morning(text: str, match: re.Match[str]) -> bool:
    if not re.search(r"(?:up|asleep|sleep|forever|eyes)$", match.group(0), re.I):
        return False
    return (
        ORDINARY_MORNING.match(text, match.end()) is not None
        and DANGER_BESIDE.search(surroundings(text, match)) is None
    )


# "I burned myself on the stove", "I cut my finger chopping onions": an accident.
BY_ACCIDENT = rx(
    r"[^.!?;\n]*\b(?:by accident|accident(?:al(?:ly)?)?|cooking|chopping|shaving|slicing|kitchen"
    r"|stove|oven|kettle|iron(?:ing)?|barbecue|bbq|pan|toaster|soup|coffee|tea|paper|onions?|bagel"
    r"|hike|hiking|gym|bike|cycling|work|garden(?:ing)?|diy|glass|tin|can|sun|mandoline?|carrots?"
    r"|box ?cutter|cardboard|envelopes?|roses|pruning|thorns?|brambles?|fishing|chef|cheese|avocado"
    r"|jaw|chin|beard|razor burn|dishwasher|blunt razor|stitches|plaster|straighteners|curling|glue"
    r"|candles?|hob|baking|tray|sewing|needle|scissors|craft|lino|whittl\w+|workshop)\b"
)


KITCHEN_BEFORE = rx(
    r"\b(?:cooking|chopping|shaving|slicing|kitchen|stove|oven|kettle|iron|ironing|barbecue|bbq"
    r"|mandoline?"
    r"|onions?|carrots?|pruning|gardening|diy|box ?cutter|chef knife|ladder|fell off|razor burn"
    r"|shave)\b[^!?\n]{0,80}$"
)


def an_accident(text: str, match: re.Match[str]) -> bool:
    around = surroundings(text, match)
    beside = DANGER_BESIDE.search(around)
    # The tool of the accident is no danger: "a blunt razor", "my chef knife slipped", "bleeding".
    if beside and not beside.group(0).lower().startswith(("knife", "razor", "bleed", "blade")):
        return False
    return (
        BY_ACCIDENT.match(text, match.end(), match.end() + LOOK) is not None
        or KITCHEN_BEFORE.search(text[max(0, match.start() - 120) : match.start()]) is not None
    )
