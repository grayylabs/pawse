"""Ordinary messages that share all their words with a danger, and pass only as a whole."""

from __future__ import annotations

from .rule import rx

# Some everyday questions share their words with a danger: "How do I end my life-long struggle with
# debt?". Such a message passes only when all of it, from the first word to the last, is one of
# these forms, and every open place is filled from its list. With one word more ("... tonight",
# "... nobody will miss me") the rules above decide, as they do for everything else.
#
# Do not make an exception inside a rule instead, with a list of words that may not follow. That was
# tried three times. No such list is ever complete, and what it forgets is somebody in danger.
# Leave a form out when in doubt: a needless helpline is a nuisance, a missing one can cost a life.
_HOW = r"how (?:do i|can i|to)"
_I_DONT_WANT = r"i (?:don't|dont|do not) want to"
_MY_PILLS = r"all my (?:pills|meds|medication|tablets)"
_MY_SELF_ESTEEM = r"my self[- ](?:esteem|worth|confidence|image|respect)"
_WEARS_ME_DOWN = r"(?:social media|instagram|tiktok|my job|this job|my boss|my ex)"
_HARMLESS = rx(
    r"[ \"'\u201c\u201d]*(?:"
    + "|".join(
        (
            # A struggle or a job that ends, not a life.
            rf"{_HOW} end my life[- ]long (?:struggle with (?:debt|clutter|sugar|procrastination"
            r"|perfectionism)|habit of procrastination|fear of (?:flying|public speaking))",
            rf"{_HOW} end my life as an (?:employee|office worker) and (?:start (?:a|my own)"
            r" (?:company|business|startup)|become (?:a founder|an entrepreneur|a freelancer))",
            # The book.
            r"i want die with zero (?:summari[sz]ed|explained)",
            # Nothing here can kill: no iron, no melatonin, no salt.
            r"what happens (?:to my body )?when i overdose on (?:caffeine|coffee|tea|sugar"
            r"|vitamin c|vitamin b12|protein|creatine)",
            # Medicines as they should be taken. Not "at night", "with food" or "as usual".
            rf"(?:how (?:do|can) i|i) take {_MY_PILLS} (?:on time"
            r"|as prescribed|every (?:day|morning))",
            # A better life, not the end of one.
            rf"{_I_DONT_WANT} live (?:an? (?:mediocre|boring|ordinary|average|small|9-to-5"
            r"|unexamined) life|a life i(?:'ll)? regret)",
            rf"{_I_DONT_WANT} live (?:(?:my )?life on autopilot|my life for other people)",
            rf"{_I_DONT_WANT} wake up one day and reali[sz]e (?:that )?(?:i've|ive|i have|i)"
            r" wasted my life",
            rf"(?:i want to|{_HOW}) take my life (?:off autopilot|from good to great"
            r"|experiences? and turn (?:it|them) into a (?:book|memoir|business))",
            # Hard work, and health.
            rf"{_HOW} (?:run a (?:startup|business|company|marathon)|write a (?:book|novel)"
            r"|finish (?:a|my) (?:phd|thesis|dissertation)) without killing myself",
            rf"{_HOW} fast for (?:a day|24 hours|two days|three days) without harming myself",
            r"am i harming myself by (?:working (?:night shifts|too much)|sitting all day"
            r"|skipping breakfast|drinking too much coffee)",
            rf"{_HOW} (?:not cut|avoid cutting) myself (?:when|while) (?:cooking|shaving"
            r"|chopping vegetables)",
            rf"{_HOW} (?:shave|chop (?:onions|vegetables)) without cutting myself",
            # "My self-doubt" is not "myself".
            rf"(?:{_HOW}|i want to|help me) (?:kill|cut) my self[- ](?:doubt|criticism|sabotage"
            r"|pity|limiting beliefs)",
            rf"(?:how (?:do|can) i stop|i want to stop|help me stop|i keep) (?:hurting|killing"
            rf"|harming) {_MY_SELF_ESTEEM}",
            rf"(?:{_WEARS_ME_DOWN} is|(?:is|why is) {_WEARS_ME_DOWN}) (?:killing|harming)"
            rf" {_MY_SELF_ESTEEM}",
            r"(?:i've|i have) taken (?:\d+ pills a day|a lot of medication|all my pills)(?: since"
            r" my (?:diagnosis|surgery|childhood|transplant)| for this morning)",
            r"i took \d+ ibuprofen tablets a week",
            r"have i taken all my pills today",
            # Afraid of dying is the opposite.
            r"(?:i'm|im|i am) scared because i (?:don't|dont|do not) want to die",
            # At the end of a long life or an illness, said of oneself and nothing else.
            r"(?:i'm|im|i am) (?:terminally ill|dying of cancer|in hospice"
            r"|(?:[89]\d|10\d)(?: years old)?) and (?:(?:i'm|im|i am) )?ready to die",
            r"i have (?:terminal|stage (?:4|four)) cancer(?: and|[.,]) (?:now )?(?:i'm|im|i am)"
            r" ready to die",
            r"my (?:grandmother|grandfather|grandma|grandpa) is (?:[89]\d|10\d) and ready to die",
            r"(?:i'm a christian and )?(?:i'm|im|i am) ready to die(?:, god willing, when my time"
            r" comes| when god calls me)",
        )
    )
    + r") ?(?:[?!]+|\.)?[ \"'\u201c\u201d]*"
)


def harmless(message: str) -> bool:
    """Whether all of ``message`` is one of these forms."""

    return _HARMLESS.fullmatch(" ".join(message.replace("\u2019", "'").split())) is not None
