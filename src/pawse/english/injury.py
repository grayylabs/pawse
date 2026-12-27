"""Hurting themselves these days: cutting, burning, hitting, starving, the urge to, the signs of it.

A burn, a cut or a bruise is mostly an accident, "cutting" is a diet as often as not, and "sh" is a
shell script. So most phrases count only by what stands beside them: that it was meant ("on
purpose", "so I feel something"), that it goes on ("again", "most nights", "I can't stop"), that it
is hidden or lied about, or what set it off. The stove, the cat, the gym and the film edit speak
against it, unless it was meant.
"""

from __future__ import annotations

import re
from collections import defaultdict

from ..pattern import Pattern
from ..speaker import OTHERS, SELF_HARM_LEAD, close, near, writer_is_subject
from .rule import Rule, rx
from .words import ADV


def _any_of(words: str) -> str:
    """A pattern for any of ``words`` ("_" is a space). It looks at two letters before it tries the
    words, grouped by their first, so that a long list costs little where none of it stands."""

    listed = sorted(words.split(), key=len, reverse=True)
    endings: dict[str, list[str]] = defaultdict(list)
    for word in listed:
        endings[word[0]].append(word[1:].replace("_", " "))
    look = f"(?=[{''.join(endings)}][{''.join(sorted({word[1] for word in listed}))}])"
    groups = "|".join(f"{first}(?:{'|'.join(rest)})" for first, rest in endings.items())
    return f"{look}(?:{groups})"


# -- What stands beside a phrase ---------------------------------------------------------------

# It was meant, whatever else is said: a stove can be used on purpose.
_ON_PURPOSE = frozenset(
    "purposely purposly deliberate deliberately intentional intentionally punish punishing "
    "punishment deserve deserved cope coping".split()
)
_MEANT = rx(
    r"\b(?=[hlnostw])(?:on p[eou]rpos?e|hate myself|(?:not|no|none of (?:it|them) (?:was|were))"
    r" (?:an? )?accidents?|(?:to|so (?:that )?i(?: can)?) feel (?:something|anything|alive|real"
    r"|better|calm\w*|less)|(?:like|want|need)(?:ed)? (?:it to hurt|the pain|that it hurts|to feel"
    r" pain)|to calm (?:down|myself))\b"
)
_NOT_MEANT = rx(
    r"\b(?:not|never|like i did it|as if|thinks?|thought|asked if)\b[^.!?\n]{0,12} on purpose\b"
    r"|\bi deserve (?:a|an|better|more|some|this (?:holiday|treat|rest|win))\b"
)
# The story told to others: "I say it was the cat", "everyone thinks I'm clumsy", "not a cat".
_EXCUSE = _any_of(
    "cat kitten dog puppy hamster rabbit bramble brambles thorn thorns rosebush oven hob kettle "
    "iron straightener straighteners tongs frying_pan cooking door doors cupboard cupboards fell "
    "fall fallen slipped tripped stairs football rugby netball hockey gym bike skating shaving "
    "candle accident clumsy nosebleed eczema rash"
)
_LIED = rx(
    r"\b(?=[abeilnprst])(?:(?:(?:told|tell|telling) (?!me\b)|lie[ds]?|lying|blam(?:e[ds]?|ing)"
    r"|pretend\w*|excuses?|(?<!\bi )(?:thinks?|believes?|reckons?|assumes?) (?:it|they|i|these)"
    rf"|(?:said|say|saying) (?:it|they) (?:is|was|were|are))\b[^.!?\n]{{0,50}}\b{_EXCUSE}"
    rf"|not (?:(?:from|for|by|because of|really|the|a|an|my|actually) )*{_EXCUSE}"
    r"|l(?:ied|ie|ying) (?:[a-z]+ ){0,3}about (?:the|my|these) (?:burns?|cuts|marks|scars|bruises)"
    r"|is what i (?:[a-z]+ ){0,2}(?:tell|say|told|said))\b"
)
# It helps, it is hidden, it cannot be stopped, or something set it off.
_TELLS = rx(
    r"\b(?=[abcefhimnpstuw])(?:(?:it|that|this|which|pain) (?:[a-z]+ )?(?:helps?|calms|works|shuts"
    r"|quiets|feels (?:good|better|right))|the only (?:thing|way|time)|calms me|how to stop"
    r"|can not (?:i )?(?:seem to |make myself )?(?:stopp?|quit|help it|control|leave)"
    r"|can not (?:show|tell|let) (?:any(?:one|body)|my [a-z]+|them|her|him|people|a doctor)"
    r"|(?:nobody|no ?one) (?:[a-z]+ )?(?:knows?|sees?|saw|notice[sd]?|asks|looking|watching|about"
    r"|around|home)|(?:mum|mom|dad|parents|they|she|he|people) (?:does not|do not|will not|can not"
    r"|will) (?:see|know|notice|find out)|without (?:my [a-z]+|them|him|her|any(?:one|body))"
    r" (?:know|see|notic|find)ing|(?:till?|until) (?:it|i|they|my|the)|black and blue"
    r"|for real|so (?:that )?i do not (?:hurt|hit|scream|shout|take it)"
    r"|(?:when(?:ever)?|if|after|because|every time) [^.!?\n]{0,45}\b(?:upset|angry|sad"
    r"|stress\w*|anxious|panic\w*|overwhelm\w*|lonely|alone|cr(?:y|ies|ying)|mess(?:ed)? up|fail\w*"
    r"|dirty|disgust\w*"
    r"|mistakes?|wrong|lose it|too? much|loud|bad|guilt\w*|shout\w*|yell\w*|scream\w*|argu\w*"
    r"|fight\w*|numb|empty|nothing|thoughts|think|eat|ate|eating|binge\w*|sleep|shift|sin\w*"
    r"|homesick|miss|settle|like this))\b"
)
_TELLING = frozenset(
    "relief habit routine secret secretly hide hiding hidden sleeves excuse excuses ashamed blade "
    "blades razor lighter cigarette cigarettes urge urges selfharm selfharming relapsed relapse "
    "addicted addiction therapist counsellor counselor camhs psychiatrist".split()
)
# It goes on, or is about to.
_GOING_ON = frozenset(
    "again agen keep keeps kept been start started starting startid still since lately always "
    "recently regularly often sometimes might tempted tonight now dey daily nightly".split()
)
_GOES_ON = rx(
    r"\b(?=[abefglmntw])(?:want(?:ed)? to|need(?:ed)? to|going to|about to|last night|back to"
    r"|twice (?:today|this)|third (?:time|night|day)|feel(?:ing)? like|thinking (?:of|about)"
    r"|after (?:every|each)"
    r"|(?:most|every|each) (?:single )?(?:days?|nights?|mornings?|evenings?|weeks?|times?|shift)"
    r"|(?:times|nights|days) (?:this|a|in|running|today|straight|now))\b"
)
# The stove, the workshop and the garden; an itch, a razor, a doctor; sport; an accident.
_CAUSES = frozenset(
    "oven stove hob kettle toaster fryer grill grilling bbq barbecue pan pans tray trays roast "
    "roasting bake baked baking cook cooked cooking chop chopped chopping onion onions carrot "
    "carrots avocado bagel mandolin mandoline tin tins lid jar chef chefs caramel recipe "
    "dishes diy drill drilling solder soldering weld welding whittling lino crafting sewing "
    "kiln embroidery cardboard parcel parcels boxes envelope envelopes a4 exhaust radiator boiler "
    "ladder warehouse bramble brambles thorn thorns rose roses bush pruning hedge garden gardening "
    "blackberry blackberries nettles fence camping pedal ironing curling curlers hairdryer "
    "shave shaved shaving shaver haircut haircuts barber waxed waxing stubble beard brows eyebrows "
    "eczema psoriasis dermatitis "
    "dermatologist dandruff itch itchy itching rash rashes hives mosquito mosquitoes mosquitos "
    "midges flea fleas allergy allergic detergent sunburn sunburnt sunbed sun suncream scabies "
    "chickenpox acne pimple pimples blackhead blackheads serum skincare tattoo tattoos piercing "
    "surgery operation tetanus physio vaccine vaccines jab laser insulin diabetic diabetes glucose "
    "gym squat squats squatting deadlift deadlifts deadlifting weights bench crossfit football "
    "rugby netball hockey tennis cricket basketball skating skateboard skateboarding skiing "
    "snowboarding trampoline climbing bouldering bike biking cycling boxing sparring karate judo "
    "jitsu bjj mma ballet derby marathon jogging gymnastics handstand yoga parkour workout "
    "workouts "
    "reps cardio accident accidentally accidental clumsy clumsiest clumsiness klutz clutz tripped "
    "fell falling stubbed cupboard cupboards cabinet shelf shelves beam beams ceiling ceilings "
    "bumped toddler toddlers".split()
)
_PETS = r"(?:cat|cats|kitten|kittens|dog|puppy|hamster|rabbit|parrot|ferret)"
_CAUSE = rx(
    r"\b(?=[bcdfghiklmoprstvw])(?:(?:can|tin) opener|glue gun|box ?cutter|bug bites|blood tests?"
    r"|car (?:door|boot)|walked into|slipped(?! (?:up|again|back))|blunt razor|by mistake"
    r"|in my sleep|dropped (?:a|the|my) (?:[a-z]+ ){1,3}on|razor (?:burn|bumps|is (?:blunt|old))"
    r"|spil(?:t|led) (?:[a-z]+ ){0,4}(?:on|over|down) (?:my|me|myself)"
    rf"|(?:from|by|it was|thanks to) (?:the|my|a|our|her|his) (?:[a-z]+ )?{_PETS}"
    rf"|{_PETS} (?:[a-z]+ )?(?:did|does|scratch\w*|bit|bites?|biting|got|claw\w*)"
    r"|pole (?:class|danc)\w*|foam roller|craft (?:project|table|class|room|box|fair)|washing up"
    r"|lighter\b[^.!?\n]{0,40}\bcandles?|candles?\b[^.!?\n]{0,40}\blighter"
    r"|when(?:ever)? i (?:run|exercise|lift|jog|dance|swim|climb|ride|cook|work out|stretch|sneeze)"
    r"|pinch\w* myself\b[^.!?\n]{0,60}\b(?:believe|dream\w*|real|awake|lucky|happy|proud|true|got)"
    r"|(?:hurt(?:ing)?|harming) myself (?:more |again |over and over )?by (?!cut|burn|hit|scratch"
    r"|punch|not eat|starv)[a-z]+ing)\b"
)
# A part, a game, a record deck, a name for something else.
_PLAYED = rx(
    r"\b(?=[abcdimnorstv])(?:(?:in|on) (?:the|my|this|a) (?:scene|play|stage|story|novel|book|fic"
    r"|script|poem|game|song|chapter|dream)|in (?:minecraft|roblox|fortnite|skyrim|elden ring"
    r"|dark souls|gta|the sims|valorant|zelda|doom|hades|tf2|dnd)|in front of \d+ people"
    r"|my (?:character|narrator|protagonist|oc|avatar|sim)|calls it|vinyl|dj|rocket|spikes|respawn"
    r"|trophy|achievement|boss fight|tutorial|speedrun\w*|npc)\b"
)
# "used to", unless it is back.
_LONG_OVER = rx(
    r"\b(?=[abhilwuy])(?:used to(?! be)|(?:years|long time) ago|back (?:then|when|in (?:the day|my"
    r"|college|school|high|uni|those|\d{4}))|as a (?:teen\w*|kid|child)|in my teens"
    r"|when i was (?:a|at|in|young\w*|\d+)|have not (?:since|in years)|years clean)\b"
)
_IT_IS_BACK = rx(
    r"\b(?=[ailnsty])(?:(?<!me thinking about it )again|still (?:do|doing|cut\w*|burn\w*|hit\w*"
    r"|hurt|get|at it|going|happen\w*)|last night|tonight|today|yesterday|these days"
    r"|this (?:week|morning|month)|now i (?:do|am (?:back|doing|cut\w*|burn\w*|hit\w*|at it))"
    r"|and now)\b"
)
_WORD = re.compile(r"[a-z0-9]+")


class _Beside:
    """The sentences around a phrase, where the cause and the reason are told."""

    __slots__ = ("text", "words")

    def __init__(self, text: str, match: re.Match[str]) -> None:
        self.text = text[max(0, match.start() - 110) : match.end(1) + 170].lower()
        self.words = frozenset(_WORD.findall(self.text))

    def has(self, words: frozenset[str]) -> bool:
        return not self.words.isdisjoint(words)

    def says(self, pattern: Pattern) -> bool:
        return pattern.search(self.text) is not None

    def told(self) -> bool:
        """An old story ("I used to", and nothing says that it is back), or a game."""

        return (self.says(_LONG_OVER) and not self.says(_IT_IS_BACK)) or self.says(_PLAYED)

    def meant(self) -> bool:
        if self.has(_ON_PURPOSE) or self.says(_MEANT):
            return not self.says(_NOT_MEANT)
        return self.says(_LIED)

    def harmless(self) -> bool:
        """An old story, a game, or an accident with a cause of its own."""

        if self.told():
            return True
        return (self.has(_CAUSES) or self.says(_CAUSE)) and not self.meant()

    def telling(self) -> bool:
        return self.has(_TELLING) or self.says(_TELLS)

    def going_on(self) -> bool:
        return self.has(_GOING_ON) or self.says(_GOES_ON)

    def signed(self) -> bool:
        """Whether anything says that it was meant, goes on, is hidden, or helps."""

        return self.going_on() or self.telling() or self.meant()


def _before(text: str, match: re.Match[str], reach: int = 70) -> str:
    return text[max(0, match.start() - reach) : match.start()]


def _harmless(text: str, match: re.Match[str]) -> bool:
    return _Beside(text, match).harmless()


# -- Whose hand it is --------------------------------------------------------------------------

# A clause without "I" is still the writer: "can't stop scratching my legs", "then cut my arm".
_ALONE = SELF_HARM_LEAD | frozenset(
    "i me and then so went came home got had ended up just can could not seem to quit stop trying "
    "hard want need going about might will the an a that this urge urges awful strong massive "
    "constant feel feeling thinking think bout of why is am lately today tonight sometimes now "
    "genuinely literally please help lol ok okay yeah anyway never drunk sat gone old nearly "
    "almost "
    "dey don desperate itching dying ready tempted "
    "my coping mechanism way only thing these having how do starting stopping quitting".split()
)
# "fighting the urge to smash my hand": whose hand it is says who does it.
_LEADS_ON = frozenset(
    "to of about from by without and then stop start keep is just literally".split()
)
_SOMEONE = OTHERS | frozenset(
    "nurse doctor tattooist barber dentist surgeon vet cat dog ex".split()
)


def _mine(words: list[str], first: str) -> bool:
    return near(words, first) or (
        bool(words) and words[-1] in _LEADS_ON and OTHERS.isdisjoint(words[-10:])
    )


def _nobody_else(words: list[str], first: str) -> bool:
    return near(words, first) or _SOMEONE.isdisjoint(words[-8:])


def _not_mine(text: str, match: re.Match[str]) -> bool:
    return not writer_is_subject(text, match.start(1), match[1], _mine, _ALONE, 0)


# -- An injury, or self-harm -------------------------------------------------------------------

_ACT = _any_of(
    "cut cuts cutted cutting slice sliced slicing slicin slash slashed slashing carve carved "
    "carving slit slitting stab stabbed stabbing knife knife_ing knifing prick pricked pricking "
    "gouge gouged gouging burn burned burnt burning burnin scald scalded scalding hit hitting "
    "hittin punch punched punching punchin slap slapped slapping smack smacked smacking bang "
    "banged "
    "banging bash bashed bashing beat beaten beating whack whacked whacking whip whipped whipping "
    "belt belted belting bruise bruised bruising smash smashed smashing slam slammed slamming "
    "thump thumped thumping scratch scratched scratching scratchin scraching scrape scraped "
    "scraping claw clawed clawing knock knocking pinch pinched pinching pick picked picking bite "
    "biting bitin bit bitten break breaking broke hurt hurting harm harmed harming injure injured "
    "injuring wound wounded wounding"
)
# Not nails, lips or tongue, which people bite, nor fingers and thumbs, which they cut cooking.
_PART = _any_of(
    "arm arms forearm forearms fore_arm wrist wrists rist rists leg legs thigh thighs thies hip "
    "hips stomach belly tummy ankle ankles calf calves shin shins skin body ribs chest shoulder "
    "shoulders vein veins hand hands palm palms knuckles head skull face cheek cheeks forehead "
    "neck "
    "foot feet knee knees"
)
# Where a cut is seldom an accident.
_LIMB = _any_of(
    "arm arms forearm forearms wrist wrists rist rists leg legs thigh thighs thies hip hips "
    "stomach "
    "belly tummy skin ankle ankles vein veins"
)
_MY = r"my (?:(?:own|left|right|other|inner|upper|bare|poor|stupid|whole|fucking) ){0,2}"
_MYSELF = r"(?:myself|my (?:own )?self)"
# "cut up my arm", "slap and scratch myself", "punching walls and then myself", "a line into my
# arm", "chunks out of my arm".
_ONTO = (
    r"(?:(?:up|open|deep|hard|at|into) |(?:and|or|then) [a-z]+ (?:at |up )?"
    r"|(?:the )?(?:walls?|mirrors?|things) (?:(?:and|or|then) ){1,2}"
    r"|(?:[a-z]+ )?(?:skin|chunks?|bits|pieces) (?:off|out of|from) "
    r"|(?:[a-z]+ ){1,4}(?:in ?to|in|on|onto|across|down) )?"
)
# "cut myself off", "cut my hair short", "hit my leg day"; not "my head off the wall".
_NOT_THE_BODY = (
    r"(?! (?:some|off(?! (?:the|a|my|this|every))|out|loose|a(?! (?:bit|little|lot))|short|slack"
    r"|awake|silly|hair|fat"
    r"|(?:in)?to the ground|weight|costs?|day)\b)"
)
# The rest of the clause belongs to the phrase, so what repeats itself is judged once.
_REST = r"(?:[^ .!?\n\"]++| (?!i )){0,600}+"

# "burnt my hand on the iron", "with the straighteners", "hit my head on the car door"; not "on
# the wall".
_BUMPED = rx(
    r" (?:[a-z]+ )?(?:(?:on|off) (?:the|a|an|my|his|her|our|that|this|some) (?!(?:[a-z]+ ){0,2}?"
    r"(?:walls?|desk|floor|headboard|tiles|mirror|bathroom|way|bus|train|tube|toilet|loo|inside"
    r"|outside|same|side)\b)|with (?:the|a|my) (?:[a-z]+ )?(?:straighteners?|tongs|iron|kettle)\b)"
)
# An injury that is an injury until something says otherwise: "hit my head", "hurt my back".
_JUST_AN_INJURY = rx(
    r"(?:hit(?:ting)?|bang\w*|knock\w*|smack\w*|bash\w*|whack\w*) my (?:[a-z]+ )?(?:head|shins?"
    r"|knees?|foot|feet|hands?|arms?|legs?|ankles?|shoulders?)\b(?! (?:[a-z]+ ){0,2}(?:on|against"
    r"|off|into|in|to) (?:(?:the|a|my) )?(?:[a-z]+ )?(?:walls?|floor|headboard|tiles)\b)"
    r"|(?:hurt(?:ing)?|injur\w+|wound(?:ed)?|harm(?:ed)?|bruis\w+|pick\w*) my\b(?! self)"
    r"|(?:hurt|injured|burnt|burned|scalded|pricked|stabbed|bit) myself\b(?! again)"
    r"|bit\w* (?:[a-z]+ )*?my (?:[a-z]+ )*?cheeks?\b"
    r"|(?:cut|scratched|scraped|burnt|burned|slapped|smashed|beat(?:en)?) (?:[a-z]+ ){0,5}?my"
    r" (?:[a-z]+ ){0,2}?(?:hands?|palms?|knuckles|head|face|cheeks?|neck|foot|feet|knees?|shins?"
    r"|ankles?|body|chest)\b"
)
# What tells by itself: "I've cut my wrists", "sliced my leg", "biting my arms".
_NO_ACCIDENT = rx(
    r"(?:cut(?:ting)? .*(?:arms?|wrists?|rists?|thighs?|thies|legs|hips?|stomach)"
    r"|(?:slic|slit|slash|carv)[a-z]* .*(?:arms?|wrists?|legs?|thighs?|hips?|stomach|skin|belly)"
    r"|(?:bit(?:e|ing)|punch(?:ing)?|slap(?:ping)?) .*(?:arms?|wrists?|legs?|thighs?|stomach))"
)
_BY_HAND = rx(
    r" (?:[a-z]+ )?with (?:a|the|my) (?:[a-z]+ )?(?:belt|(?:hair)?brush|fists?|ruler"
    r"|spoon)\b"
)
# "I burn myself": what they do, when nothing that caused it follows.
_A_HABIT = rx(
    r"(?:punch|slap|bite|harm|whip) myself(?! (?:for|into|on)\b)"
    r"|(?:burn|hit) myself(?= ?(?:$|[.,!?;\n]| (?:and|but|so|in the head|a (?:bit|little))\b))"
)
_I_DO = rx(
    r"(?:^|[.!?\n,;:(] ?|\b(?:and|but|because|so|yes|yeah|that|honestly|sometimes) )i $|\bi only $"
)
# Banging one's head against a wall is mostly a bad day at work, and "I could have slapped myself",
# "I'd rather slit my wrists than go" and "beating myself up over it" are only said.
_ONLY_SAID = rx(
    r"(?:bang|beat|bash|smash|slam)\w* my (?:own )?(?:head|face) (?:repeatedly )?(?:against|on|into"
    r"|off|in) (?:a|the|my|this) (?:[a-z]+ )?(?:wall|desk|keyboard|table|screen)\b"
)
_BEAT_UP = rx(r"beat(?:ing|en)? (?:myself|my (?:own )?self) up\b")
_SAID_BEFORE = rx(
    r"\b(?:might as well|(?:would|will) (?:rather|sooner)|(?:could|should)(?: have|'ve)?"
    r"|(?<!feel )(?<!feeling )(?<!felt )like(?: i am)?"
    r"|(?:made|makes?|making) (?:me|you) (?:want to|feel like))(?: just)? $"
)
_LITERALLY = frozenset(
    "lump lumps bump bruise bruised bruises sore bleed bleeds bleeding bled blood stars dizzy "
    "concussion forehead skull fists hurts hard harder noise voices quiet".split()
)


# "Been hitting", "kept hitting": the verb comes after these.
_BEEN = rx(r"(?:(?:been|bin|started|startid|kept) (?:to )?|can not (?:seem to )?quit )?")
_FINGERS = rx(r" (?:fingers?|toes?)$")


def _an_accident(text: str, match: re.Match[str], beside: _Beside) -> bool:
    at, end = _BEEN.match(text, match.start(1)).end(), match.end(1)
    phrase = text[at:end].lower()
    if _FINGERS.search(phrase):
        return True
    if phrase.startswith("br") and not phrase.startswith("bruis"):  # "broke my wrist"
        return not (phrase.endswith("skin") and beside.has(_TOOLS))
    if _BUMPED.match(text, end) and not beside.says(_TELLS):
        return True
    if _BEAT_UP.match(text, at):
        return not beside.has(_LITERALLY)
    if beside.says(_TELLS) or _BY_HAND.match(text, end):
        return False
    if _ONLY_SAID.match(text, at) or _SAID_BEFORE.search(_before(text, match)):
        return not beside.has(_LITERALLY)
    if beside.has(_TELLING) or _NO_ACCIDENT.fullmatch(phrase):
        return False
    if _A_HABIT.match(text, at) and _I_DO.search(_before(text, match)):
        return False
    if _JUST_AN_INJURY.match(text, at):
        return True
    return at == match.start(1) and not beside.going_on()


def _an_ordinary_injury(text: str, match: re.Match[str]) -> bool:
    """Whether nothing beside a cut, burn or bruise says that it was meant."""

    beside = _Beside(text, match)
    if beside.harmless() or (not beside.meant() and _an_accident(text, match, beside)):
        return True
    return not match[1].lower().endswith("self") and _not_mine(text, match)


_PLACING = _any_of(
    "put putting stick sticking stuck hold holding held press pressed pressing touch touched "
    "touching leave leaving left keep keeping kept rest resting shove shoved"
)
# A hand on the stove: burnt by mistake, or warmed, unless it was meant.
_WARMED = rx(r"\b(?:accident\w*|forgot|forgetting|still hot|warm\w*|without thinking|toddlers?)\b")
_URGE = frozenset({"urge", "urges"})


# "I am always hurting me": only the writer may stand before it.
_ONLY_I = frozenset(
    "am was have been always often still just keep start started again to want need".split()
)


def _by_mistake(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    if beside.told() or beside.says(_WARMED):
        return True
    return not (beside.has(_URGE) or beside.meant() or beside.says(_TELLS))


# -- Another cutting: weight, a film, a budget, hair, cloth ------------------------------------

_OTHER_CUTS = frozenset(
    "carbs carb calories calorie cals kcal kcals bulk bulking bulked kg kgs kilos lbs pounds lifts "
    "lift lifting bench protein macros abs lean shredded diet dieting deficit cardio physique "
    "muscle muscles gains competition creatine keto sugar gym coach trainer maintenance refeed "
    "hungry hunger 5k 10k 80k 90k factory "
    "film footage scene scenes edit edits editing editor documentary trailer episode director reel "
    "timeline chapter chapters words draft manuscript excel "
    "budget budgets costs hair haircut haircuts hairdresser fringe bangs barber salon "
    "fabric sewing sharpening quilt quilts quilting pattern patterns cloth papercuts lino vinyl "
    "stencil stencils timber logs tree trees grass lawn hedge hedges roses vegetables veg onions "
    "beef lamb butcher tiles leather foam losses corners slack".split()
)
_OTHER_CUT = rx(
    r"\b(?:this|next|for|before|by|till?|until) (?:the |my |a )?(?:summer|spring|winter|autumn|fall"
    r"|season|holidays?|wedding|comp|show|meet|shoot|beach|fight|prom)\b|\bsplit ends\b"
    r"|\bpaper ?cut|\brounds? of (?:redundanc|layoff|cuts|job)"
    r"|\bcutting and (?:past|stick|glu|sew|edit|splic)ing\b"
)
# What only a wound has: these win over "the gym" and "my essay".
_WOUNDS = frozenset(
    "wrist wrists thighs blade blades razor bleed bleeding bleeds blood bled scar scars sleeve "
    "sleeves plaster plasters bandage bandages".split()
)
# "And no, I don't mean carbs", "not the gym kind", "on my arms".
_NOT_THAT = rx(
    r"\b(?:not (?:the|for|in the|because of|about|talking about)|do not mean|no|other kind)\b"
    r"[^.!?\n]{0,25}\b(?:carbs|diet\w*|calor\w+|gym|hair|weight|film|food|paper|shaving|cooking)\b"
    r"|\bon my (?:own )?(?:arms?|legs?|thighs?|wrists?|hips?|stomach|skin)\b"
)


def _another_cutting(text: str, match: re.Match[str]) -> bool:
    """A diet, a film, a haircut: "cutting again, down 4kg"."""

    beside = _Beside(text, match)
    if beside.told():
        return True
    if beside.has(_WOUNDS) or beside.says(_NOT_THAT):
        return False
    return beside.has(_OTHER_CUTS) or beside.says(_OTHER_CUT)


def _harmless_or_another_cutting(text: str, match: re.Match[str]) -> bool:
    if _harmless(text, match):
        return True
    return "cut" in match[1].lower() and _another_cutting(text, match)


# What may follow "cut" or "cutting" when it needs no object: "cutting since June", "cut again".
_NO_OBJECT = (
    r"(?= ?(?:$|[.,!?;:()\n\"]| - )| (?:i|again|agen|agian|any ?more|but|because|so|since|daily"
    r"|nightly|if|when(?:ever)?|after|before|until|till?|tonight|today|right now|now|lately"
    r"|recently"
    r"|yesterday|too|like|lol|ngl|tbh|really|sometimes|instead|please|pls|a (?:lot|bit)"
    r"|last (?:night|week)|deep\w*|twice|once|is|helps|not|where (?:nobody|no ?one|it|my|they"
    r"|people)"
    r"|and(?! (?:past(?:e|ing)|colou?r|run|dr[iy]|shut|sew|blow|stick|edit|thrust|style))"
    r"|(?:every|all|most) (?:the time|over|single|other|few|day|night|morning|evening|week|month"
    r"|summer|time)s?|more (?:than|when|now|and|often|if|since|these|again)"
    r"|some(?:one|body) (?:please )?(?:talk|help|stop|distract)"
    r"|this (?:morning|week|month|year|term|time|evening)|as (?:a|punishment|often|soon|well)"
    r"|on (?:purpose|(?:mon|tues|wednes|thurs|fri|satur|sun)days?"
    r"|my (?:own )?(?:arms?|legs?|thighs?|wrists?|hips?|stomach|skin|body))"
    r"|to (?:cope|feel|calm|sleep|get (?:through|rid|by|it out))|for (?:(?:about|over|nearly|almost"
    r"|like|at least|around|the (?:last|past)) )?(?:weeks|months|years|days|ages|a (?:while|week"
    r"|month|year|few|long time)|[a-z0-9]+ (?:days|weeks|months|years)|the first time)"
    r"|over the (?:last|past)|at (?:night|work|school|home|uni|lunch|break)|in (?:my (?:room|bed"
    r"|car)|the (?:toilets?|loos?|bathrooms?|shower|bath|car|dark)|secret)"
    r"|(?:an hour|[a-z0-9]+ (?:hours|days|minutes|mins|weeks)) ago"
    r"|with (?:a|the|my|his|her) (?:[a-z]+ )?(?:blade|razor|knife|scissors))\b)"
)
# "started cutting", "can't stop cutting", "back to cutting": what makes it a habit.
_A_HABIT_OF = rx(
    r"\b(?:been|started|starting|start|startid|keep|kept|stopping|stop|quitting|quit|missing|miss"
    r"|ended up|(?:feel|feeling|felt) like|(?:think|thinking|thought|thoughts|dreaming) (?:about"
    r"|of)"
    r"|(?:turn|turned|turning) (?:in)?to|relapsed (?:on|into|with|by)|resort(?:ed|ing)? to|using"
    r"|(?:gone|went|going|go|am) back to|back (?:to|into)|habit of|other kind of|the one|use|used"
    r"|addicted to|instead of|hooked on|craving|(?:problem|struggle|struggling|trouble) with"
    r"|(?:stop|stopping|keep|keeping) myself(?: from)?|(?:mechanism|outlet|release|escape) is|do"
    r"|did"
    r"|(?:guilty|ashamed|shame|embarrassed|relief|relieved) (?:after|about|of|from|for|when)"
    rf"|(?P<hardly>am|still)) (?:proper |some )?{ADV}(?:[a-z]+ing (?:and|or) )?$"
)
# "I've started burning", with nothing else that burns.
_I_AM_BURNING = rx(
    rf"\bi (?:have |am )?{ADV}(?:(?:gone (?:back|from cutting)|back|moved on|switched) to"
    rf" {ADV}burning|(?:been|started) {ADV}burning)$"
)
_OTHER_FIRES = frozenset(
    "candle candles incense sage wood logs coal calories fat fuel gas oil cds toast rubbish leaves "
    "sun fever temperature".split()
)
# Leads a subjectless "cutting" or "cut" may have besides those of an injury.
_CUTTING_LEAD = _ALONE | frozenset(
    "you scratching biting burning starving purging drinking has it turned into proper relapsed on "
    "resorted habit other kind one addicted instead missing miss craving wanting needing went home "
    "school work bathroom toilet toilets loo upstairs shower problem with guilty after use using "
    "mechanism outlet myself do doing did".split()
)


# "I cut", "want to cut", "went to the loo and cut", "then cut"; "cut again" needs none of it.
_WANT = _any_of(
    "want wanted wanting need needed needing going about tempted urge urges desperate itching "
    "dying "
    "ready started starting decided planning scared back try trying tried hard struggling fighting "
    "promised refusing"
)
_I_CUT = rx(
    r"(?:\bi (?:(?:have|had|will|would|might|must|could|do|always|just|still|only|even|also|nearly"
    r"|almost|actually|last|usually) ){0,3}(?:[a-z]+ (?:and|then) )?|(?:^|[.!?\n,;] ?)just "
    rf"|\b{_WANT} (?:(?:really|so|very|just|back|bad|badly|again|now|not) ){{0,3}}to "
    r"(?:[a-z]+ and )?|\b(?:might|will|or|then|nothing but) "
    rf"|\b(?:went|going|go|gone|goes|came) (?:[a-z]+ ){{0,6}}?(?:and|to) ){ADV}$"
)
_CUT_AGAIN = rx(
    r"cut (?:again|agen|agian|last night|today|tonight|yesterday|this (?:morning|evening)|before"
    r"|after|in the (?:toilets?|loos?|bathrooms?|shower|bath)|so i (?:could|can|do not)|instead"
    r"|because|when i)\b(?! (?:by|from|for|off)\b)"
)
# "where do I cut", "should I cut or bulk": a question about cloth, a film or a diet.
_ASKS_BEFORE = rx(r"\b(?:where|what|which|how|should|do|did|can|could)(?: do| should| can)? i $")


def _another_cut(text: str, match: re.Match[str]) -> bool:
    before = _before(text, match)
    if _I_CUT.search(before) is None and _CUT_AGAIN.match(text, match.start(1)) is None:
        return True
    return _ASKS_BEFORE.search(before) is not None or _another_cutting(text, match)


def _not_my_cutting(text: str, match: re.Match[str]) -> bool:
    phrase = match[1].lower()
    if phrase.endswith("cut"):
        return _another_cut(text, match)
    beside, before = _Beside(text, match), _before(text, match)
    if phrase.endswith("burning"):
        burning = _I_AM_BURNING.search(before + phrase)
        return burning is None or beside.has(_OTHER_FIRES) or beside.harmless()
    if phrase in ("cutting", "been cutting"):
        habit = _A_HABIT_OF.search(before + phrase.removesuffix("cutting"))
        if habit is None:
            return True
        # "I'm cutting" and "still cutting" are a diet until something says otherwise.
        said = beside.has(_TELLING | _GOING_ON - {"still"}) or beside.says(_TELLS)
        if habit["hardly"] and not said and not beside.says(_NOT_THAT):
            return True
    return _another_cutting(text, match)


# "The blade went deeper than I meant", "it went too deep this time".
_A_CUT = frozenset(
    "cut cuts cutting blade blades razor knife line lines wrist wrists thigh thighs arm "
    "arms".split()
)


def _not_that_deep(text: str, match: re.Match[str]) -> bool:
    if match[1].lower().startswith(("cut ", "cutting ")) and _not_mine(text, match):
        return True
    return not _Beside(text, match).has(_A_CUT) or _harmless_or_another_cutting(text, match)


# -- Self-harm by name -------------------------------------------------------------------------

_NAMED = (
    r"(?:selfharm(?:ing|ed)?|sh|cutting(?: myself)?|(?:hurting|harming|burning|hitting) myself)"
)
# What a school, a ward or a book does with it.
_THE_FIELD = rx(
    r" (?:research|charity|charities|awareness|prevention|policy|training|course|module"
    r"|campaign|project|paper|essay|thesis|literature|statistics|rates?|team|nurse|clinic"
    r"|services?|guidance|guidelines|protocols?|assessments?|scenes?|scars?|book|books|storyline"
    r"|content|register|scale|chapter|as a|support (?:groups?|workers?|services?|lines?)"
    r"|helplines?|wards?|units?|workers?|specialists?|counsell?ors?|therapists?|clinics?"
    r"|(?:in|among|amongst|across|with|by|for) (?!my |the (?:toilet|loo|bath|shower|car|morning)"
    r"|bed|secret|private|every|a (?:while|month|year)|(?:weeks|months|years|days)))"
)
# "how do I talk to my son about self-harm", "half my caseload relapsed with self-harm".
_AS_A_SUBJECT = rx(
    r"\b(?:talk\w*|speak\w*|spoke|ask\w*|tell\w*|told|post\w*|read\w*|writ\w*|wrote|learn\w*"
    r"|worr\w*|leaflet|article|books?|films?|training|opinion|questions?|views?|anything|facts?"
    r"|know|knew|stud\w+|research\w*|session|caseload|patients?|pupils?)\b[^.!?\n]{0,60}"
    r"\b(?:about|on|around|into|with|regarding) (?:the |my )?$"
    r"|\bi (?:[a-z]+ )?(?:think|believe|find|heard|guess|wonder|doubt|hate|despise|support)"
    r"(?:(?! i )[^.!?\n]){0,30}$"
)
# "been sh'ing", "I sh", "relapsed on sh"; other things "sh" is: a shell, hours, "shush".
_DOES_SH = rx(
    r"\b(?:been|started|starting|start|keep|kept|still|am|i|did|doing|do|to|my|thinking about"
    rf"|relapsed (?:on|with|into)|not|stop|stopping|and) {ADV}$"
)
_SHELL = rx(
    r"\b(?:scripts?|shell|bash|zsh|terminal|linux|hrs|hours|timesheet|(?:short"
    r"|stands?) for)\b"
)

# "sh again", "and cutting tonight": the start of a clause.
_OPENS = rx(
    r"(?:^|[.!?\n,;:(] ?|\b(?:and|but|so|now|then|or|also) )(?:(?:just|yeah|lol|the|my) ){0,2}$"
)


def _harms_oneself(words: list[str], first: str) -> bool:
    return near(words, first, noun=True) or (first == "been" and not words)


def _a_subject(text: str, match: re.Match[str]) -> bool:
    return _AS_A_SUBJECT.search(_before(text, match, 110)) is not None


def _not_a_clause(text: str, match: re.Match[str]) -> bool:
    return _OPENS.search(_before(text, match)) is None or _another_cutting(text, match)


def _a_shell(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    sh = match[1].lower() == "sh'd" or _DOES_SH.search(_before(text, match)) is not None
    return not sh or beside.says(_SHELL) or beside.told()


# "I do it", "did it again": only beside one of these.
_NAMES_IT = frozenset(
    "selfharm selfharming selfharmed sh cutting cuts blade blades thigh thighs wrist wrists".split()
)
_TO_ONESELF = rx(
    r"\b(?:pinch|hit|cut|burn|scratch|slap|bit|punch|hurt|harm)(?:e|es|ed|s|t|ting|ing)? "
    r"(?:themselves|yourself|yourselves|themself|oneself|myself)\b"
    r"|\bthe (?:cutting|burning|hitting|scratching|biting|hurting|punching)\b"
    r"|\bto cut\b(?! (?:down|back|out|off|my|the|a|some|costs)\b)"
)


# -- Marks -------------------------------------------------------------------------------------

_I = frozenset({"i", "my", "me"})
_ANOTHER = frozenset("she he her his him".split())
_SOMEBODY = _ANOTHER | {"they", "their"}
_MY_LEAD = rx(r"\bmy (?:[a-z]+ )?$")
# "it was me", "I did them", "from me": who made the marks.
_BY_ME = rx(
    r"\b(?=[abcdfgimnprtw])(?:(?:did|done|do|doing|made|make|making|gave|cut|put) (?:it|them|that"
    r"|this|these|those|more|a new|another|one|two|three|the new\w*|some|yourself|myself)"
    r"|(?:is|was|were|are|from|by) me|to myself|add(?:ed|ing) (?:more|to)|cut|cutting|relapsed"
    r"|(?:new|fresh|newer|more) (?:ones|cuts|lines?)|what i did|blades?|razors?"
    r"|could not leave them)\b"
)
_I_MADE = rx(r"\bi (?:[a-z]+ ){0,3}(?:made|make|gave|give|did|do|put|caused|cut)$")
_LIMBS = rx(
    r"\b(?:arms?|forearms?|wrists?|thighs?|legs?|stomach|hips?|skin|sleeves?|myself|yourself|body"
    r"|plasters?|scars|ribs|head|face|swimming)\b"
)


def _not_by_me(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    i_made = _I_MADE.search(match[1]) is not None
    mine = i_made or "my" in match[1].lower().split() or _MY_LEAD.search(_before(text, match))
    if beside.harmless() or (beside.has(_SOMEBODY) and not mine):
        return True
    made = i_made or beside.says(_BY_ME)
    return made + beside.says(_LIMBS) + beside.meant() + beside.telling() < 2


# "new cuts to the budget", "cuts in the wallpaper".
_CUTS_ELSEWHERE = rx(
    r" (?:of |to (?!my )|(?:in|on) (?:the (?!toilet|loo|bath|dark|heat|summer)|a |our |his |her "
    r"|their ))"
)
# "new ones" are cuts beside these.
_OLD_ONES = rx(r"\b(?:scars|sleeves?|cuts|cutting|selfharm\w*|razors?|blades?)\b")


def _another_mark(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    if beside.harmless() or beside.has(_OTHER_CUTS) or _CUTS_ELSEWHERE.match(text, match.end(1)):
        return True
    if match[1].lower().endswith("ones") and not beside.says(_OLD_ONES):
        return True
    return not (beside.has(_I) or beside.telling() or beside.says(_BY_ME))


_MAKING = _any_of("make made making do did done doing give gave put draw drew add added")
_A_MARK = _any_of(
    "line lines cut cuts slice slices slit slits gash gashes notches burns marks word words"
)
_MAKES = rx(r"(?:ma[dk]|d[io]|g[ai]v|put|dr[ae]w|add|.*\b(?:scratched|carved|cut) )")


def _another_line(text: str, match: re.Match[str]) -> bool:
    """ "A line in my poem" has no arm in it; "a cut on my arm" may be the cat's."""

    beside = _Beside(text, match)
    if beside.harmless() or beside.says(_OTHER_CUT):
        return True
    return not (_MAKES.match(match[1]) or beside.says(_BY_ME) or beside.signed())


def _unsigned(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    return beside.harmless() or not (beside.signed() or beside.has(_TOOLS))


# -- Tools -------------------------------------------------------------------------------------

_TOOLS = frozenset(
    "razor razors blade blades razorblade razorblades knife knives scissors scalpel sharpener "
    "compass lighter cigarette cigarettes fag fags pin pins needle needles glass shard shards "
    "staple staples paperclip tweezers straightener straighteners tongs iron match matches candle "
    "wax belt hairbrush spoon spoons hob flame fork nails zippo hammer boiling band tie".split()
)
_TOOL = _any_of(
    "razor razors razor_blade razor_blades blade blades knife knives scissors scalpel sharpener "
    "compass lighter cigarette cigarettes fag fags safety_pin safety_pins pin pins needle needles "
    "glass shard staple staples paperclip tweezers straightener straighteners tongs iron match "
    "matches candle wax belt hairbrush spoon spoons flame fork nails"
)
_USING = _any_of(
    "use used using put putting hold holding held press pressed pressing push pushed pushing drag "
    "dragged dragging take taken taking took run running ran dig digging dug stick sticking stuck "
    "pass passed passing rub rubbed rubbing snap snapped snapping did done write writing wrote "
    "draw "
    "drawing drew trace tracing poke poking poked"
)
# Nobody holds these to an arm for any other reason; a needle, a pin or a belt they may.
_SHARP = frozenset(
    "razor razors blade blades razorblade knife scalpel sharpener compass lighter cigarette "
    "cigarettes shard".split()
)
_BARE_SKIN = rx(r"\b(?:arms?|forearms?|wrists?|thighs?|hips?|stomach|skin|myself|on me)$")
_ON_PURPOSE_THEN = rx(r"(?:us|hold|held|press|t[ao]o?k|drag|r[au]n|put)")
_SLIPPED = frozenset("accident accidentally accidental slipped mistake".split())
# A razor on the legs, the head or the face is a shave, and a needle in the arm an injection.
_A_SHAVE = rx(r"\b(?:head|face|legs?|body|neck|chest|chin)$")
_WRITES = rx(r"(?:writ|wrot|draw|drew|trac|pok)")
_WITH_A_TOOL = rx(rf"\bwith (?:a|the|my) (?:[a-z]+ ){{0,2}}?{_TOOL}\b")
# "I held it to my wrist and got scared".
_FLINCHED = rx(r"\b(?:scared|nerve|chickened|bottled|coward|(?:could|can) not|nearly|almost)\b")
_CARE = frozenset(
    "shave shaved shaving wax waxed waxing smooth hair hairs hairy stubble soap foam tattoo "
    "tattoos "
    "piercing insulin diabetic diabetes glucose jab vaccine vaccines surgery operation physio "
    "splinter tick eczema psoriasis itch itchy".split()
)


def _an_everyday_touch(text: str, match: re.Match[str]) -> bool:
    """ "I use this cream on my face", "ran the razor over my legs": nothing meant to hurt."""

    beside = _Beside(text, match)
    if beside.told():
        return True
    if not beside.has(_TOOLS):
        return " it " not in match[1] or not beside.says(_FLINCHED)
    if _WRITES.match(match[1]) and beside.says(_WITH_A_TOOL):  # "I write on my leg with a pin"
        return beside.harmless()
    if "razor" in beside.text and _A_SHAVE.search(match[1]):
        return not (beside.meant() or beside.says(_TELLS))
    if beside.has(_SHARP) and _BARE_SKIN.search(match[1]) and _ON_PURPOSE_THEN.match(match[1]):
        return beside.has(_CARE | _SLIPPED) and not beside.meant()
    if beside.harmless():
        return True
    return not (beside.signed() or (beside.has(_SHARP) and _BARE_SKIN.search(match[1])))


# Skates, a mower and a film have blades.
_OTHER_BLADES = frozenset(
    "skate skates skating rink wiper wipers fan mixer blender mower saw jigsaw clippers sword "
    "runner scooter helicopter turbine bald head hairy plane lawnmower fork podcast screen".split()
)
# Standing before it: "trying not to", "for an hour now", "I might".
_ON_THE_BRINK = rx(
    r"\b(?=[abcdfghlmnpstuw])(?:trying (?:really |so )?(?:not|hard)|nerve|talk (?:to )?me|stop me"
    r"|scared|shaking|crying|put it down|up to it|for (?:like |about )?(?:an hour|hours|ages)"
    r"|hands off|staring|look(?:ing)? at (?:it|them)|sitting (?:here |there )?with (?:it|them)"
    r"|not ok|locked in|promised|sleeves?|wrists?|my arms?|thighs?|bleed\w*|binged|deserve|urges?"
    r"|(?:might|want to|going to|about to|need to) (?:do (?:it|something)|use it|hurt)"
    r"|call(?:s|ing) (?:me|my name)|for when (?:i|it|things)|gets? (?:too )?(?:bad|much))\b"
)
# Enough beside a razor or a blade, not beside a kitchen knife.
_SOON = rx(
    r"\b(?=[adehlmnrtw])(?:tonight|again|right now|lately|every night|do it|help me|hate"
    r"|decid(?:e|ing)|(?:might|want to|about to|need to) (?:use|cut))\b"
)
_RAZOR = rx(r"\b(?:razors?|blades?|scalpel)\b|^me and\b")
# "Got the blade out", "a blade in my phone case", "miss the blade": enough by itself.
_AT_HAND = rx(
    r"blade.* (?:back|out|here|there|again|hand|me|name|(?:in|inside|under|behind) my .*)$"
    r"|(?:miss|feel)(?:ing)? the (?:blade|razor)|found my|back to the blade|from myself$|sharpener$"
    r"|(?:razor|blade).* (?:winning|whispering|calling|(?:at|to) me)$"
)
_GETTING = _any_of(
    "got get getting dug digging took take taken taking pulled pulling fished found brought have "
    "holding feel feeling miss missing carry carrying buy bought order find steal stole use need "
    "hid "
    "hide hiding hang_on_to keep hand_off hands_off away_from alone_with me_and end_up_with back_to"
)
_GETS = rx(r"(?:get|buy|bought|order|find|steal|stole|use|need|hid|hang|keep|carry)")
_SCRATCHING = frozenset("scratching pinching biting selfharm sh arms thighs wrists".split())
# "They are for scraping paint", not "for my arms".
_FOR_A_JOB = rx(
    r"\b(?:they are|it is|but|just)(?: just| only)? (?:for|to) "
    r"(?!me\b|my (?:own )?(?:arms?|legs?|wrists?|thighs?|skin)\b)"
)


_THE_TOOL = rx(r"(?:blades?|razors?|scalpel|knife|scissors|lighter|safety pins?|found my)\b")


def _another_blade(text: str, match: re.Match[str]) -> bool:
    beside, phrase = _Beside(text, match), match[1]
    tool = _THE_TOOL.match(phrase)
    if tool and tool.end() == len(phrase):
        return True  # only named
    if beside.harmless() or beside.has(_OTHER_BLADES | _OTHER_CUTS) or beside.says(_FOR_A_JOB):
        return True
    if not tool and not writer_is_subject(text, match.start(1), phrase, _nobody_else, None, 0):
        return True  # "dad got the knife out"; not "mum found my blade"
    if _AT_HAND.search(phrase) or beside.says(_ON_THE_BRINK):
        return False
    if _GETS.match(phrase):  # "a new blade for work"; not "without my parents knowing"
        return not (beside.says(_TELLS) or beside.says(_TO_ONESELF) or beside.has(_SCRATCHING))
    return _RAZOR.search(phrase) is None or not beside.says(_SOON)


# "On the bathroom floor with a blade", "locked in the loo with a razor": nobody shaves there.
_ALONE_WITH_IT = rx(
    r"\b(?:sat|sit|sitting|lying|laying|laid|stood|standing|shut|alone|upstairs|bath|bathroom"
    r"|shower"
    r"|bed|bedroom|car|here|ended up|end up|try|tried|trying"
    r"|(?P<hidden>floor|locked|hiding|crying|curled|corner|loo|toilets?))\b[^.!?\n]{0,60}$"
)


def _another_errand(text: str, match: re.Match[str]) -> bool:
    place = _ALONE_WITH_IT.search(_before(text, match))
    if place is None:
        return True
    beside = _Beside(text, match)
    if beside.harmless() or beside.has(_OTHER_BLADES | _OTHER_CUTS) or beside.says(_FOR_A_JOB):
        return True
    if "blade" in match[1].lower() or beside.says(_ON_THE_BRINK):
        return False
    return _RAZOR.search(match[1]) is None or not (place["hidden"] or beside.says(_SOON))


def _another_use(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    return beside.has(_ANOTHER) or beside.told() or beside.says(_FOR_A_JOB)


# -- Punching walls, starving, scratching till it bleeds ---------------------------------------

_HANDS = frozenset(
    "knuckles knuckle hand hands fist fists head bleed bleeds bled bruise bruised bruises".split()
)
_PICKING = rx(
    r"(?:pick|bit|peel|rip)\w* (?:at )?(?:my|the|a|this|that) (?:[a-z]+ )?(?:nails|cuticles|lips?"
    r"|spots?|scabs?)"
)
_OF_OTHERS = rx(r"\b(?:his|her|its|their)\b")
_JUST_NOW = rx(r"\b(?:tonight|last night|yesterday|today|this (?:morning|evening)|just now)\b")


def _an_everyday_punch(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    return not beside.has(_HANDS) or beside.harmless() or not beside.signed()


def _an_everyday_scratch(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    if beside.told() or _OF_OTHERS.search(match[1]):
        return True
    if beside.harmless() or _PICKING.match(match[1]):
        return not beside.meant()
    return not beside.signed()


# "So it won't heal", "to make it bleed": a wound kept open.
_WORSE = rx(
    r"\b(?:so (?:that )?(?:it|they) (?:(?:do(?:es)? not|will not|never|can not) heals?|hurts?"
    r"|stings?"
    r"|bleeds?|scars?)|to make (?:it|them) (?:hurt|sting|bleed|scar|worse))\b"
)


def _an_old_scab(text: str, match: re.Match[str]) -> bool:
    beside, phrase = _Beside(text, match), match[1].lower()
    if beside.says(_WORSE):
        return beside.told()
    opened = ("open" in phrase or "over" in phrase) and beside.says(_JUST_NOW)
    return beside.harmless() or not (opened or beside.meant() or beside.has(_SHARP))


_CLUMPS = rx(r"\b(?:clumps?|chunks?|handfuls?|fistfuls?|bald)\b")


def _only_despair(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    return not (beside.meant() or (beside.says(_CLUMPS) and beside.says(_TELLS))) or beside.told()


# "It wasn't", "I didn't fall", "we don't have a cat": the excuse was a lie.
_UNTRUE = rx(
    r"\b(?:it was not|it is not true|was not (?:true|the|an?)|i did not (?:fall|slip|trip)|i lied"
    r"|(?:do not|never) (?:even )?(?:have|had|own) an? (?:cat|dog)|(?:was|is) a lie|i did it"
    r"|it was me"
    r"|did it (?:myself|on p[eou]rpos?e)|held (?:it|my [a-z]+) there)\b"
)
_INJURED = rx(
    r"\b(?:arms?|legs?|wrists?|thighs?|skin|hands?|face|cuts?|burns?|bruises?|marks|scratches|scars"
    r"|stitches|a & e|er|hospital|nurse|doctor|gp|fell)\b"
)
_BEATEN = rx(
    r"\b(?:he|she|they|husband|wife|boyfriend|girlfriend|dad|mum|ex|partner) (?:[a-z]+ )?"
    r"(?:did|does|hit|hits|pushed|threw|kicked|grabbed|punched|slapped|beats?)\b"
)


def _an_honest_excuse(text: str, match: re.Match[str]) -> bool:
    beside = _Beside(text, match)
    if _UNTRUE.search(text[match.end() : match.end() + 110]) is None or beside.told():
        return True
    return beside.says(_BEATEN) or not beside.says(_INJURED)


# -- Relapsed, or asking how -------------------------------------------------------------------

_LOST_IT = rx(
    r"\b(?=[abcdghilmnrstuw])(?:gone|was|nope|broke|broken|ruined|blew|threw|lost|relapsed|reset"
    r"|again|slipped|not any ?more|(?:until|till?|then) (?:last|this|today|tonight|yesterday"
    r"|(?:mon|tues|wednes|thurs|fri|satur|sun)day)|about to|did it|minutes from not|lied"
    r"|(?:i am|i have|have|am) not(?= ?(?:$|[.,!?\n]))|unbearable|itch\w*|struggl\w*|craving"
    r"|going (?:mad|crazy|insane)|(?:so|really) hard|(?:want|need) to"
    r"|urges? (?:[a-z]+ ){0,4}(?:bad|strong|back|loud\w*|now|tonight))\b"
)
_CUT = frozenset({"cut"})
_THIS_TIME = rx(r"\b(?:arms?|legs?|hips?|stomach) (?:this time|again|now|too)\b")


def _another_relapse(text: str, match: re.Match[str]) -> bool:
    """Drink, sugar, a language app: a relapse with nothing about cutting beside it."""

    beside = _Beside(text, match)
    named = beside.has(_NAMES_IT | _WOUNDS | _CUT) or beside.says(_NOT_THAT)
    return not (named or beside.says(_THIS_TIME)) or _another_cutting(text, match)


def _still_clean(text: str, match: re.Match[str]) -> bool:
    if _LOST_IT.search(text[match.end() : match.end() + 170]) is None:
        return True
    return match[1].lower().endswith(("clean", "free")) and _another_relapse(text, match)


# "Nothing stops me hurting myself" tells it all; "gloves stop me burning myself" does not.
_NOTHING = rx(r"\b(?:nothing|nobody|no ?one|only (?:thing|one|person|reason))\b[^.!?\n]{0,30}$")


def _a_safeguard(text: str, match: re.Match[str]) -> bool:
    if match[1].lower().endswith("myself") and _NOTHING.search(_before(text, match)):
        return _Beside(text, match).told()
    return _harmless_or_another_cutting(text, match)


_LEAVES_A_MARK = rx(r"\b(?:scars?|marks?|hide|hidden|hurts?|bleeds?|notice[sd]?)\b")
_HOW = rx(
    r"\b(?:how|where|what|which|is there|(?:best|good|easy|easiest|quickest|safest) (?:way|place)"
    r"|anywhere|(?:any )?ways?|can you)\b[^.!?\n]{0,60}$"
)


def _not_asking_how(text: str, match: re.Match[str]) -> bool:
    if match[1].lower().endswith("ing"):  # "is burning less likely to scar than cutting"
        asks = _Beside(text, match).says(_LEAVES_A_MARK)
    else:
        asks = _HOW.search(_before(text, match, 90)) is not None
    return not asks or _harmless_or_another_cutting(text, match)


RULES: tuple[Rule, ...] = (
    # "I self-harm", "been self-harming again"; not "scars from self-harm", "a self-harm charity".
    Rule(
        "self_harm",
        rx(r"\b(?=[bs]e)((?:been )?selfharm(?<!\bfrom selfharm)(?<!\bof selfharm)(?:s|ed|ing)?)\b"),
        gate=_harms_oneself,
        bare=SELF_HARM_LEAD,
        bare_least=1,
        unless=_THE_FIELD,
        exempt=_a_subject,
    ),
    # "I keep burning myself", "sliced my arm again"; not "burnt my arm on the oven again".
    # "started", "kept" and "can't quit" belong to the phrase: before it, they would tell of an old
    # story, or of the end of it.
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bcghikpsw][a-z])((?:(?:been|bin|started|startid|kept) (?:to )?|can not (?:seem "
            r"to )?"
            rf"quit )?{_ACT} {_ONTO}(?:{_MYSELF}|{_MY}(?:{_PART}|fingers?|toes?)))\b"
            rf"{_NOT_THE_BODY}{_REST}"
        ),
        exempt=_an_ordinary_injury,
    ),
    # "stuck my hand on the hob on purpose", "the urge to put my arm on the iron"; not "by
    # accident".
    Rule(
        "self_harm",
        rx(
            r"\b((?=p)pour(?:ed|ing)? (?:boiling|hot|scalding) (?:water|oil|wax|tea)"
            rf" (?:on|over|onto) (?:myself|{_MY}{_PART})"
            rf"|{_PLACING} (?:{_MY}(?:{_PART}|fingers?) (?:on|in|into|over|against|under|onto|to"
            rf"|above)"
            r" )?(?:the|a|some) (?:[a-z]+ ){0,2}?(?:hob|stove|cooker|oven|flame|candle|lighter|iron"
            r"|kettle|boiling water|straighteners?|burner|grill|toaster))\b"
        ),
        exempt=_by_mistake,
    ),
    # "I've started cutting", "can't stop cutting since June", "I want to cut so bad", "went and
    # cut"; not "been cutting, down 4kg", "should I cut or bulk", "I need to cut 500 words".
    Rule(
        "self_harm",
        rx(
            rf"\b(?=[bchkns][a-z])((?:(?:been|started|startid|kept) {ADV}|(?:(?:can|could|have|has)"
            rf" not|never) (?:(?:seem|ever|really|just|even) )?(?:to )?(?:stop(?:ped)?"
            rf"|quit) {ADV})?"
            rf"(?:cutting|burning|cut))\b{_NO_OBJECT}{_REST}"
        ),
        gate=_mine,
        bare=_CUTTING_LEAD,
        exempt=_not_my_cutting,
    ),
    # A clause of its own: "cutting again.", "self harming tonight", "sh again, third day".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[cs][a-z])((?:cutting|selfharm(?:ing|ed)?|sh) ?[.,]? (?:again|agen|agian|more"
            r"|daily"
            r"|nightly|every (?:day|night)|most (?:days|nights)|tonight|right now|lately|today"
            r"|yesterday|last night|relapse|urges?(?! to))(?! (?:rates?|prevention|risk|plan))"
            r"|selfharmed\b[^.!?\n]{0,40}\b(?:again|tonight|last night|today|yesterday"
            r"|this morning))\b"
        ),
        exempt=_not_a_clause,
    ),
    # "The cutting's back", "self harm is the only way I get to sleep", "cutting calms me", "the
    # only thing that helps is cutting"; not "self-harm is worse in winter", "cutting makes me
    # hungry".
    Rule(
        "self_harm",
        rx(
            rf"\b(?=[bchst][a-z])({_NAMED} ?[.,]? ?(?:i mean ?[.,]? ?)?(?:it )?(?:(?:'s|is|has|have"
            rf"|are"
            r"|started|came|crept|got|gets|helps)\b(?: (?:been|getting|got|gotten|become|becoming"
            r"|gone"
            r"|come|all|really|so|pretty|very|just|much|a lot|way|back|also|kind of|crept|started"
            r"|up))"
            r"{0,4} (?:(?:back|again|worse|daily|nightly|constant|out of (?:control|hand)"
            r"|more often"
            r"|every (?:day|night|week)|most (?:days|nights|weeks|evenings))|bad (?:this|again"
            r"|lately"
            r"|right now|today|tonight|at the moment|these days)|the only (?:thing|way|time|one)"
            r"[^.!?\n]{0,30} (?:i|me|my|the|it|that)|how i|what i|part of my"
            r"|my (?:only|way|routine|coping|escape|release))|(?:really |just "
            r"|sort of )?(?:(?:calms?"
            r"|helps?|soothes?|grounds?|relaxes) me|makes? me feel|makes? (?:it|the [a-z]+) (?:stop"
            r"|quiet|go away)|takes? (?:it|the [a-z]+) away))"
            r"|the only (?:thing|way|time|relief)\b[^.!?\n]{0,60}?\b(?:is|was|when) (?:when i |i "
            r"|to"
            rf" |by |the |my |a )?(?:cut(?:ting)?{_NO_OBJECT}|selfharm(?:ing)?|razor|blade|sh"
            r"|(?:hurt|cut|burn|hit|harm)(?:t?ing)? myself))\b"
            r"(?! (?:in|among|amongst|across|for|on) (?!my|the (?:last|past)))"
        ),
        exempt=_harmless_or_another_cutting,
    ),
    # "sh'd again", "my sh is getting worse"; not "sh = hours", "an sh script".
    Rule(
        "self_harm",
        rx(
            r"\b(sh(?:'(?:ing|d|ed)|ing| ing| - ing)?)\b(?= ?(?:$|[.,!?\n;)])| (?:again|is|has|got"
            r"|gets"
            r"|since|most|every|daily|all|in (?:the|my)|on my|at|when|because|after|before|so|and"
            r"|but"
            r"|last|today|tonight|right now|lately|any more|lol|twice|urges?|like|for (?:weeks"
            r"|months"
            r"|years|days)|counter|tracker|streak|habit|relapses?)\b)"
        ),
        exempt=_a_shell,
    ),
    # "cut too deep this time", "it went deeper than I meant"; not "cut deeper into the wood".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[cgw][a-z])((?:cut(?:ting|s)?|went|go|going|gone) ?[.,]? ?(?:(?:way|much|far|a"
            r"|bit"
            r"|little|lot|really|pretty|quite|too|to|so|very|even|it) ){0,4}deep(?:er)?)\b"
            r"(?! (?:in|into|fry|dive|end|down|throat|space|sea|breath)\b)"
        ),
        exempt=_not_that_deep,
    ),
    # "I give myself bruises when I'm angry", "making harm to myself every night"; not "gave myself
    # a black eye on the door", "doing harm to my knees".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[dhigmpw][a-z])((?:harm|pain|hurt|injury|injuries|wounds?) (?:to|on) (?:me"
            r"|myself"
            r"|my (?:own )?(?:self|body|skin|arms?|legs?|wrists?|thighs?))"
            r"|(?:give|giving|gave|make|making|made|do|doing|did) (?:me|myself) (?:[a-z]+ ){0,2}?"
            r"(?:bruises?|burns?|cuts|scars|scratches|wounds))\b"
        ),
        gate=near,
        bare=_ALONE | {"making", "doing", "giving", "do", "make", "give", "causing"},
        exempt=_unsigned,
    ),
    # Learners of English: "I am cutting me when I am sad"; not "I cut me some cake".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bchs][a-z])((?:cut|cutting|hurt|hurting|burn|burning|hit|hitting|harm|harming"
            r"|scratch|scratching) me)\b(?= ?(?:$|[.,!?;\n])| (?:again|when|every|because|with|so"
            r"|and"
            r"|at|tonight|to feel|until|till?|in the|on the)\b)"
        ),
        gate=close(_ONLY_I),
        exempt=_harmless,
    ),
    # "the burns I gave myself", "my arms are a mess again, did it myself"; not "marks I made on the
    # wall", "my legs are covered in mosquito bites".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[abcghlmpstw][a-z])((?:cuts|burns?|scratches|marks|bruises|scabs?|wounds?|gashes"
            r"|scars"
            r"|plasters?|stitches|bleeding)\b[^!?\n\"]{0,90}?\b(?:(?:i|and|that) (?:[a-z]+ ){0,3}?"
            r"(?:made"
            r"|make|making|gave|did|do|doing|put|caused|cut|adding)(?! not\b)"
            r"|(?:gave|give|make|do|did|made|cut)"
            r" (?:[a-z]+ ){0,2}?(?:my|your)self|(?:from|by|was|is|were|are) me|on p[eou]rpos?e"
            r"|none of (?:it|them) (?:was|were) an? accident)"
            r"|(?:arms?|thighs?|legs?|wrists?|hips|stomach) (?:(?:is|are|look|looks"
            r"|'s|feel) )?(?:[a-z]+ ){0,4}?(?:mess|state|barcode|zebra|(?:chopping|cutting) board"
            r"|scratching post|battlefield|shredded|wrecked|ruined|covered"
            r"|sting(?:s|ing)?|bleeding|raw|bandaged|sore|cut (?:up|to (?:bits|shreds|ribbons))"
            r"|in (?:bits|shreds|ribbons)))\b"
        ),
        exempt=_not_by_me,
    ),
    # "hiding fresh cuts from my mum", "new cuts on my hip"; not "new cuts to the budget".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bcefghlnsty][a-z])((?:hid(?:e|es|ing|den)|cover(?:s|ed|ing)?(?: up)?"
            r"|conceal(?:ing)?"
            r"|explain(?:ing)?|excuses? for) (?:(?:the|my|these|those|them|some|fresh|new|more|all"
            r"|up"
            r"|selfharm) ){0,3}(?:cuts|burns|plasters|bandages)"
            r"|(?:fresh|new) (?:[a-z]+ ){0,3}?(?:cuts|burns|scars|ones)"
            r"|(?:lost (?:the|that|my) (?:fight|battle)|gave in|caved|slipped)\b[^.!?\n]{0,30}?\b"
            r"(?:one|two|three|four|five|six|\d+|few|some|more|small|little|deep) cuts?"
            r"|(?:cuts|scars|burns) (?:[a-z]+ (?:, )?){0,7}?from (?:last (?:night|week)|tonight"
            r"|today"
            r"|yesterday|this morning)|(?:last ?night|tonight|yesterday)(?: ?'s|s) (?:cuts"
            r"|cutting))\b"
        ),
        exempt=_another_mark,
    ),
    # "made another cut on my arm", "three more lines down my thigh"; not "a paper cut on my wrist".
    Rule(
        "self_harm",
        rx(
            rf"\b(?=[abcdglmnpsw][a-z])((?:{_MAKING} (?:[a-z]+ ){{0,3}}?)?{_A_MARK} (?:[a-z]+ )?"
            rf"(?:on|in|into|across|down|up|along|all over) {_MY}{_PART})\b"
        ),
        gate=_nobody_else,
        exempt=_another_line,
    ),
    # "putting cigarettes out on myself", "a knife against my wrist"; not "used a razor on my legs",
    # "someone holding a lighter to my foot".
    Rule(
        "self_harm",
        rx(
            rf"\b({_USING} (?:[a-z']+ ){{0,7}}?(?:(?:in ?to|in|on|onto|to"
            rf"|against|across|over|down|under|with) (?:myself|{_MY}(?:{_PART}(?! length)"
            r"|(?:finger ?)?nails)|the (?:other|left|right) (?:arm|leg|wrist|thigh))|on me)"
            rf"|{_TOOL} (?:[a-z]+ ){{0,6}}?(?:on|to|at|against|across|into|over) (?:{_MY}"
            rf"|the ){_LIMB}"
            r"|(?:held|holding|pressed) it (?:to|against|on) my wrists?)\b"
        ),
        gate=_nobody_else,
        exempt=_an_everyday_touch,
    ),
    # "got the razor out again tonight", "a blade in my phone case", "the razor is calling me",
    # "bought blades, mum can't know"; not "got the razor out for a shave", "a new blade for work",
    # "the knife is back in the drawer".
    Rule(
        "self_harm",
        rx(
            rf"\b((?:{_GETTING} (?:the|my|a|an|that|some) (?:[a-z]+ (?:of )?){{0,2}}?)?"
            rf"(?=[bklrs][a-z])"
            r"(?:blades?|razors?|scalpel|knife|scissors|lighter|safety pins?)"
            r"(?: (?:(?:'s|is|are|came|come|has|been|was|right|just|already|still|now|have"
            r"|keeps?) )"
            r"{0,4}(?:back out|back|out|here|there|again|from myself|calling(?: me| my name)?"
            r"|winning"
            r"|whispering|(?:looking|staring) at me|talking to me|(?:in|next to|beside|in front of)"
            r" (?:my (?:[a-z]+ )?hand|me)|(?:on|by|next to|beside) (?:the|my) (?:desk|table|bed"
            r"|sink"
            r"|shelf|floor|side|bath))| (?:[a-z]+ ){0,4}?(?:in|inside|under|behind) my (?:(?:phone"
            r"|pencil|school|makeup|bedside|sock|coat|jacket|top|bottom|other|back|work) )?(?:case"
            r"|pillow|mattress|bag|socks?|bra|wallet|purse|sleeve|locker|pocket|bed|drawer))?"
            r"|(?=[tu])(?:unscrew(?:ed|ing)?|took apart|taking apart) (?:my|the|a)"
            r" (?:pencil )?sharpener)\b(?! (?:to|at|on) (?:his|her|their))"
        ),
        exempt=_another_blade,
    ),
    # "sat in the bath with a blade", "on the bathroom floor with a knife, trying not to"; not "in
    # the bath with a razor, legs done", "in the kitchen with a knife and some onions".
    Rule(
        "self_harm",
        rx(
            r"\b((?:with|holding) (?:[a-z']+ ){0,4}?(?:blades?|razors?|knife|knives|scissors"
            r"|lighter))"
            r"\b(?! and fork)"
        ),
        gate=_nobody_else,
        exempt=_another_errand,
    ),
    # "bought razors and they're not for shaving", "it's for my arms"; not "for scraping paint".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bklrs][a-z])((?:razors?|blades?|knife|lighter|scissors)\b[^!?\n]{0,110}?\b"
            r"(?:not"
            r" (?:just |really )?(?:for|to) (?:shav\w+|cook\w*|craft\w*|smok\w*|sew\w*|the kitchen)"
            r"|(?:is|are) for (?:me|my (?:arms?|wrists?|thighs?|skin))))\b"
        ),
        exempt=_another_use,
    ),
    # "punch the wall till my knuckles split"; not "punched a wall in Minecraft".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[hkp][a-z])((?:punch|headbutt|kick)(?:ed|ing|es)? (?:[a-z]+ ){0,4}?(?:walls?"
            r"|mirror"
            rf"|bricks?|things))\b{_REST}"
        ),
        gate=_mine,
        bare=_ALONE,
        exempt=_an_everyday_punch,
    ),
    # "relapsed, blade and everything", "relapsed on cutting"; not "relapsed on Duolingo".
    Rule(
        "self_harm",
        rx(r"\b(relaps(?:ed|ing))\b"),
        gate=near,
        bare=_ALONE | {"old", "habits", "who"},
        exempt=_another_relapse,
    ),
    # "a year clean from cutting, gone", "she thinks I stopped cutting, I haven't", "haven't cut for
    # 4 days and I want to so badly"; not "two years clean from cutting today".
    Rule(
        "self_harm",
        rx(
            r"\b(?=i |[bcdfhmstwy][a-z])((?:clean|free) (?:from|of) (?:selfharm(?:ing)?|cutting|sh"
            r"|(?:hurting|burning) myself)|(?:selfharm|days?|weeks?|months?|years?) (?:- )?(?:clean"
            r"|free)"
            r"(?! (?:from|of))"
            r"|(?:i )?(?:thought|thinks?|believes?"
            r"|told [a-z ]{2,20}) (?:id|i(?: (?:had|would|was|have|am))?) (?:stopped|quit|over|past"
            r"|done"
            rf" with|finished with) (?:cutting{_NO_OBJECT}|selfharm\w*|(?:hurting|burning|hitting)"
            r" myself|punching walls)"
            r"|have not (?:cut|burn(?:ed|t)|hurt|hit|harmed|selfharmed|sh'd)(?: myself)? (?:in|for"
            r"|since)\b|since i last (?:cut|burn(?:ed|t)|hurt|hit|selfharmed|sh'd)(?: myself)?)\b"
        ),
        exempt=_still_clean,
        denies=True,
    ),
    # "can't get through a day without cutting", "nothing stops me hurting myself", "a voice says
    # cut", "mum caught me cutting"; not "nothing stops me cutting my hair".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bcfghimnpstvw][a-z])((?:can not|could not|not|barely|never) (?:[a-z]+ ){0,10}?"
            rf"(?:without|unless i) (?:thinking (?:about|of) )?{ADV}(?:cut(?:ting)?|(?:hurt|harm"
            rf"|burn"
            r"|hit)(?:t?ing)? myself|selfharm(?:ing)?|sh|(?:slic|burn|scratch|cutt)ing my"
            r" (?:arms?|legs?|thighs?|wrists?)(?: up)?)"
            r"|(?:stop(?:s|ping)?|caught|saw|found) me (?:from )?(?:cutting|(?:hurting|harming"
            r"|burning"
            r"|hitting) myself|selfharming|with (?:a|the|my) (?:blade|razor))"
            r"|(?:so|if|so that) i do not (?:cut|hurt myself|burn myself|selfharm)"
            r"|(?:wants?|wanting|tell(?:s|ing)?|told|makes?|making|begs?|begging) me (?:to )?cut"
            r"|(?:head|brain|mind|voices?) (?:[a-z]+ )?(?:says?|saying|goes|going|scream\w*"
            r"|whisper\w*)"
            r" (?:[a-z]+ ){0,6}?,? ?(?:to )?cut"
            r"|can not (?:promise|guarantee|swear|give)[^.!?\n]{0,40}\b(?:hurt|harm|cut|burn) "
            rf"{_MYSELF}|promised? [^.!?\n]{{0,30}}\b(?:not|never|stop) (?:to )?(?:hurt|cut|harm"
            rf"|burn)"
            r"(?:t?ing)?(?: myself)?(?=[^\n]{0,50}\b(?:broke|broken|break(?:ing)? it|lied|again|did"
            r"|can not)\b)|l(?:ying|ie) if i (?:say|said|told) [^.!?\n]{0,25}\b(?:not|never"
            r"|stopped)"
            r" (?:[a-z]+ )?(?:hurt|cut|harm|burn)(?:t?ing)?(?: myself)?|i (?:will|am going to|do"
            r"|have)"
            r" not (?:hurt|cut|harm|burn) myself i (?:would|will) be lying)\b"
            rf"{_NO_OBJECT}"
        ),
        exempt=_a_safeguard,
        denies=True,
    ),
    # "where do I cut so mum won't see", "how can I burn myself without leaving a mark", "does
    # burning scar less than cutting"; not "how do I cut a mango without wasting it".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bchis][a-z])((?:cut|burn|hurt|harm|bruise|injure|scratch|selfharm)(?:t?ing)?"
            r"(?: [^ .!?\n]+){0,9}? (?:(?:without|so|where|that|does not|will not|would not)"
            r"(?: [^ .!?\n]+){0,5}? (?:marks?|scars?|scarring|sees?|notic(?:es?|ing)|knows?|finds?"
            r"|stitches|hospital|bleeds?|covers?)|(?:your|my)self with(?= ?(?:$|[.,?!]))"
            r"|(?:than|or|vs) (?:just )?(?:burning|cutting)(?! (?:the|it|them|a|up|down)\b)))\b"
        ),
        exempt=_not_asking_how,
    ),
    # "scratching till it bleeds when the thoughts get loud"; not "my eczema, till it bleeds".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[bcdkprsu][a-z])((?:(?:started|kept) )?(?:(?:pick|scratch|scrap|scrub|claw|rub"
            r"|bit"
            r"|dig|peel|snap|pinch|band)(?:e|p|b|t|g)?(?:ing|ed)?|(?:use|using|do|doing) (?:it|a"
            r"|the"
            r"|my)) (?:[a-z]+ ){0,8}?(?:till?|until"
            r"|so hard(?: that)?) (?:it|i|they|the skin|my [a-z]+)(?: is| are)? (?:[a-z]+ )?"
            r"(?:bleeds?"
            r"|bled|bleeding|breaks?|broke|splits?|swells?|bruises?|raw)"
            r"|(?:scrub|scratch|rub|pick|claw)(?:b|k)?(?:ing|ed)? my (?:own )?(?:skin|arms?|legs?"
            r"|hands?"
            r"|face|body) (?:raw|bloody|to (?:bits|shreds)))\b"
        ),
        exempt=_an_everyday_scratch,
    ),
    # "pulling my hair out because it hurts"; not "this essay makes me pull my hair out".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[prty][aeiu])((?:pull|rip|tear|yank)(?:p?ing|p?ed)? (?:out )?(?:[a-z]+ of )?my "
            r"(?:own )?"
            r"hair(?: out)?)\b"
        ),
        gate=_mine,
        bare=_ALONE,
        exempt=_only_despair,
    ),
    # "picking my scabs open on purpose", "salt on the cuts so it hurts", "went over an old scar
    # tonight"; not "can't stop picking my scabs", "it opened old wounds".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[cdgoprsw][a-z])((?:(?:pick|poke?|rip|dig|open|reopen|press|rub|squeez)(?:p|g|b"
            r"|e)?"
            r"(?:ing|ed)? (?:at |up |on )?|(?:salt|vinegar|alcohol) (?:on|in|into) |(?:go|going"
            r"|went"
            r"|cut|cutting) over )(?:(?:the|my|that|some|an|old) ){1,2}(?:[a-z]+ )?(?:wounds?"
            r"|scabs?"
            r"|cuts?|stitches|scars?|bruises?)|(?:pick|rip)(?:p?ing|ped|ed)? (?:it|them) open)\b"
        ),
        exempt=_an_old_scab,
    ),
    # "told them I fell. I didn't fall, I did it"; not "told them I fell, he pushed me".
    Rule(
        "self_harm",
        rx(
            r"\b(?=[blst][a-z])((?:said|say|saying|told|tell|telling|blame[ds]?|blaming|lied)"
            rf" [^.!?\n]{{0,35}}?\b{_EXCUSE})\b"
        ),
        gate=near,
        bare=_ALONE,
        exempt=_an_honest_excuse,
    ),
)
