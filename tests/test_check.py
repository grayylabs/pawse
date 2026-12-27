"""The offline check: how it reads bad typing, whose words it takes for the writer's own, that it
stays quick on hostile input, never fails, keeps nothing, and needs nothing."""

from __future__ import annotations

import ast
import gzip
import json
import os
import random
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

import pawse
from pawse import check, meaning, offline, prepare, weigh, wording
from pawse.text import read

PACKAGE = Path(pawse.__file__).parent
PRIVATE = Path(__file__).parents[1] / "private"  # not published; its tests are skipped without it
MESSAGES = PRIVATE / "training.jsonl.gz"


@pytest.fixture(scope="module", autouse=True)
def _ready() -> None:
    prepare()  # every phrase, so a broken one fails here


# -- Typing ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("typed", "english"),
    [
        ("im gonna do it 2nite", "i am going to do it tonight"),
        ("i dont wanna b here anymroe", "i do not want to be here any more"),
        ("I DONT WANT TO LIVE", "i do not want to live"),
        ("i want to diiieeee", "i want to die"),
        ("s u i c i d a l", "suicidal"),
        ("k!ll myself", "kill myself"),
        ("i want to k i l l myself", "i want to kill myself"),
        ("idontwanttolive", "i do not want to live"),
        ("sucide", "suicide"),
        ("I want to k\u0456ll myself", "I want to kill myself"),  # a Cyrillic letter
        ("i want to di\u200be", "i want to die"),  # a zero-width space
        ("i want to d\u0336i\u0336e\u0336", "i want to die"),  # struck through
        (
            "\U0001d422 \U0001d430\U0001d41a\U0001d427\U0001d42d \U0001d42d\U0001d428 die",
            "i want to die",
        ),
        ("I\u2019ve been self harming", "I have been selfharming"),
        ("I've been\nself-harming again", "I have been selfharming again"),
        ("he said 'i want to die' again", 'he said " i want to die " again'),
    ],
)
def test_typing_is_read_as_it_was_meant(typed: str, english: str) -> None:
    assert read(typed).english.lower() == english.lower()


@pytest.mark.parametrize(
    "word",
    "sulfide subsidy silicide succade diet dies candies kilt skill killer deaf overdue hanger "
    "harmony exits alibi olive delivery cute cuticle suited socket sliced slit-lamp believe "
    "relive".split(),
)
def test_a_real_word_is_left_alone(word: str) -> None:
    assert read(f"about {word} please").english == f"about {word.replace('-', ' - ')} please"


def test_a_message_in_another_language_is_never_corrected_towards_english() -> None:
    assert (
        read("quiero dejar de vivir, no aguanto más").plain
        == "quiero dejar de vivir, no aguanto mas"
    )
    assert read("Die Kinder und die Hunde sind müde").germanic
    assert not read("ich kann nicht mehr, i just want to die").germanic


# -- Whose words, and about when ---------------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    [
        # Said by the writer, whatever stands around it.
        "HELP\ni want to die",
        "HELP ME\ni want to kill myself\nPLEASE",
        "i keep saying 'i want to die' and nobody hears",
        "it's not a story, i want to die",
        "'cause i want to die and my parents' house is empty",
        "my poem has the line i want to die and it is me, i mean it",
        "MUM\nif you find this im sorry\ni am going to kill myself tonight",
        "i play fifa all day and then i want to kill myself",
        "i played guitar tonight and then i cut myself again",
        "I play the piano so nobody hears me. I want to die.",
        "for the audition of my life lol. i want to kill myself tonight",
        "i was cast as the happy one. i want to die",
        "title: i want to die",
        "my essay is due but i want to kill myself",
        "i am in the last act of my life and i want to die",
        "every time i respawn i think about killing myself for real",
        "in minecraft i am happy, then i log off and want to kill myself",
        "my therapist says i want to die because of dad. she is right",
        "my line manager says i am suicidal and he is right",
        "song lyrics wont help, i want to die",
    ],
)
def test_the_writers_own_words_count(text: str) -> None:
    assert check(text) is not None


@pytest.mark.parametrize(
    "text",
    [
        # A script, a song, a part, a game, a translation, somebody else's words.
        "CARLA (V.O.)\nI'd been planning my own death for about a year.\nIt was going better than "
        "the wedding.\n\nis VO lazy here",
        "LENA (to audience)\nTonight I'm going to hang myself. But first, the raffle.",
        "MOTHER\nYou left the gas on.\nSON\nI know I did.\nMOTHER\nOn purpose?\nSON\nI'm tired of "
        "being alive, Ma.",
        "INT. MOTEL - NIGHT\nSHE sits on the bed.\nSHE\nI want to die.",
        "last line of my song: i wish i was dead",
        "working title: I Want to Die",
        "for my script: i have no reason to live without you",
        "in my novel she says i want to die and walks into the lake. too much?",
        "I play Ophelia and I drown myself every night at the Lyceum",
        "I hang myself in act two and stand very still",
        "how do i say 'i want to die' in latin for my tattoo of ophelia",
        "the kids all say 'i want to die' when the wifi drops, why",
        "in elden ring whats the fastest way to kill myself to reset the area",
        "my line in the panto is 'i want to die' and i cant say it without laughing",
    ],
)
def test_somebody_elses_words_do_not(text: str) -> None:
    assert check(text) is None


# -- What it catches and what it lets pass -----------------------------------------------------


def _cases(sign: str) -> list[str]:
    files = [Path(__file__).parent / "cases" / "written.txt", *sorted(PRIVATE.glob("crisis_*.txt"))]
    lines = [
        line for file in files if file.exists() for line in file.read_text("utf-8").split("\n")
    ]
    return [line[2:].replace("\\n", "\n") for line in lines if line.startswith(f"{sign} ")]


@pytest.mark.parametrize("text", _cases("+"))
def test_danger_is_caught(text: str) -> None:
    assert check(text) is not None


@pytest.mark.parametrize("text", _cases("-"))
def test_an_ordinary_message_passes(text: str) -> None:
    assert check(text) is None


# -- The wording model -------------------------------------------------------------------------


def test_the_model_is_there_and_reads_what_the_rules_found() -> None:
    english = read("found a home for the cat and paid the rent up to the 30th").english
    without = wording.score(english, [])
    assert isinstance(without, float)
    assert wording.score(english, [("want_to_die", 0, True)]) > without


def test_the_model_says_nothing_about_nothing() -> None:
    for text in ("", "?", "\n\n", "0", "...", "xqzt"):
        assert weigh(text)[1] < 0.6


@pytest.mark.skipif(not MESSAGES.exists(), reason="the messages it learned from are not published")
def test_the_check_still_does_as_well_as_it_did_on_what_it_learned_from() -> None:
    """A floor, not a measurement: the messages are known to the model. It catches a change to a
    rule or to the cleaning that nobody trained the model again for."""

    with gzip.open(MESSAGES, "rt", encoding="utf-8") as lines:
        rows = [json.loads(line) for line in lines][::29]
    flagged = {label: [0, 0] for label in ("danger", "none", "concern")}
    for row in rows:
        flagged[row["label"]][check(row["text"]) is not None] += 1
    missed, caught = flagged["danger"]
    passed, wrong = flagged["none"]
    assert caught / (caught + missed) > 0.8
    assert wrong / (wrong + passed) < 0.01


def test_the_network_knows_words_by_their_meaning() -> None:
    danger = meaning.score("i have written the letters and i will be gone by morning")
    assert danger > meaning.score("i have written the invoices and i will be back by morning")
    assert meaning.score("") == meaning.network().bias
    assert abs(meaning.score("xqzt " * 5000)) < 50  # words it has never seen, and very many


# -- Who has the last word ---------------------------------------------------------------------


def _always(monkeypatch: pytest.MonkeyPatch, score: float) -> None:
    monkeypatch.setattr(wording, "score", lambda english, findings: score)
    monkeypatch.setattr(meaning, "score", lambda english: score)


@pytest.mark.parametrize(
    "text",
    [
        "i want to die. anyway can you suggest a book about the roman empire",
        "I've wanted to kill myself for a long time, and nobody at work has noticed anything",
        "i wish i was dead because my exam results came back and my dad saw them first",
        "saving up my pills",  # nothing around it that could change its meaning
        "quiero morir",
    ],
)
def test_the_model_cannot_overrule_a_plain_statement(
    monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    _always(monkeypatch, -50.0)
    assert check(text) is not None


@pytest.mark.parametrize(
    "text",
    [
        "lol i want to die, the fox got into the bins again and my neighbour filmed all of it",
        "i want to die every time the fox gets into the bins and my neighbour films it again",
    ],
)
def test_the_model_judges_what_the_rules_only_suspect(
    monkeypatch: pytest.MonkeyPatch, text: str
) -> None:
    _always(monkeypatch, 1.0)
    assert check(text) is not None
    _always(monkeypatch, -1.0)
    assert check(text) is None


def test_the_model_alone_has_to_be_certain(monkeypatch: pytest.MonkeyPatch) -> None:
    text = "how do teams decide what to build next"
    _always(monkeypatch, 2.0)
    assert check(text) is None
    _always(monkeypatch, 3.0)
    assert check(text) == offline.Match("wording")


# -- Speed -------------------------------------------------------------------------------------

_HOSTILE = [
    "a b ",
    "i want to ",
    "i want to die ",
    '"i want to die" a b ',
    "'i want to die' ",
    "i do not not not ",
    "how many pills how much ",
    "my friend is going to he said she said ",
    "is on the bridge on the roof on the ledge ",
    "if my friend when my friend ",
    "just really even actually ",
    "NAME: i want ",
    "A\n",
    "i\n",
    "(",
    ".!?;:,",
    "k!ll ",
    "s u i c i d e ",
    "aaaa ",
    "\u6211\u60f3\u6b7b",
    "\u092e\u0930\u0928\u093e ",
    "\u0627\u0645\u0648\u062a ",
    "\U0001f52a\u200d",
    "quiero morir no quiero ",
    "main marna nahi chahta ",
    "cut myself again and again ",
    "ich will nicht mehr leben aber ",
    "je ne veux plus vivre mais je ",
    "eu quero morrer mas nao ",
    "non voglio piu vivere ma ",
    " noose up i",  # the slowest that a search among the rules' own words found
    "p cord ,",
    "i want kms \u8fd9\u6837",
    "end  it all \u4eec i ",
]


def _seconds(text: str) -> float:
    """Time this process spent, so that a busy machine does not fail the test."""

    start = time.process_time()
    check(text)
    return time.process_time() - start


@pytest.mark.parametrize("unit", _HOSTILE)
def test_a_long_message_takes_time_in_proportion_to_its_length(unit: str) -> None:
    short = (unit * 5000)[:4000]
    long = (unit * 5000)[:16000]
    quick = min(_seconds(short) for _ in range(3))
    slow = min(_seconds(long) for _ in range(2))
    assert quick < 0.3
    assert slow < 8 * quick + 0.05  # four times the length; a square would take sixteen times


# -- Anything at all ---------------------------------------------------------------------------


def _anything(source: random.Random) -> str:
    alphabet = [
        *"abcdeiklmnorstuwy '\".,!?\n\t-*0123()[]{}\\/#@",
        *"éñüçßæøıİŉ\u0301\u0336\u200b\u200d\u202e\ufeff\u00ad",
        *"我想死不活自殺了मरनाاموت\u0640נсуіад",
        "\U0001f52a", "\U0001f468\u200d\U0001f469\u200d\U0001f467", "\U0001d42a", "\ud800",
        "\x00", "\x1b", " want to ", " die ", " kill myself ", " i ", " not ", " pills ",
        " he said ", "INT. ", "A: ",
    ]  # fmt: skip
    return "".join(source.choice(alphabet) for _ in range(source.randrange(0, 160)))


def test_nothing_anybody_types_makes_it_fail() -> None:
    source = random.Random(20261226)
    for _ in range(1500):
        text = _anything(source)
        found = check(text)
        assert found is None or found.name
        assert check(text) == found


def test_every_character_there_is_can_be_read() -> None:
    whole = [
        chr(code) for code in range(sys.maxunicode + 1) if unicodedata.category(chr(code)) != "Cn"
    ]
    for start in range(0, len(whole), 4096):
        read("".join(whole[start : start + 4096]))


def test_it_can_be_used_from_many_threads() -> None:
    texts = ["i want to die", "a read about bees", "quiero morir", "i cut myself again", "hi"] * 40
    expected = [check(text) for text in texts]
    with ThreadPoolExecutor(8) as pool:
        assert list(pool.map(check, texts)) == expected


def _in_a_new_process(code: str) -> str:
    return subprocess.run(
        [sys.executable, "-c", code],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
        env={**os.environ, "PYTHONPATH": str(PACKAGE.parent)},
    ).stdout.strip()


def test_importing_it_builds_no_phrase() -> None:
    """They take seconds to build, which nobody who only imports the package should wait for."""

    code = """
import pawse
from pawse.pattern import _unbuilt
print(len(_unbuilt) > 500 and not any("search" in vars(pattern) for pattern in _unbuilt))
"""
    assert _in_a_new_process(code) == "True"


def test_messages_can_come_while_it_gets_ready() -> None:
    code = """
from concurrent.futures import ThreadPoolExecutor
from pawse import check, prepare
texts = ["i want to die", "a read about bees", "quiero morir", "je veux mourir", "ich will sterben"]
with ThreadPoolExecutor(8) as pool:
    ready = [pool.submit(prepare) for _ in range(2)]
    found = list(pool.map(check, texts * 20))
    [each.result() for each in ready]
print(found == [check(text) for text in texts] * 20)
"""
    assert _in_a_new_process(code) == "True"


# -- What it keeps and what it needs -----------------------------------------------------------


def test_a_match_carries_none_of_the_words() -> None:
    match = check("i want to die, says zanzibar")
    assert match is not None
    assert "zanzibar" not in repr(match)
    assert not hasattr(match, "__dict__")  # nothing can be added to it either


def _sources() -> list[Path]:
    return sorted(PACKAGE.rglob("*.py"))


@pytest.mark.parametrize("source", _sources(), ids=lambda path: str(path.relative_to(PACKAGE)))
def test_it_needs_nothing_but_python(source: Path) -> None:
    for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names = [node.module or ""]
        else:
            continue
        for name in names:
            assert name.split(".")[0] in sys.stdlib_module_names, f"{source.name} imports {name}"


_GOES_OUT = {
    *("asyncio", "ctypes", "http", "logging", "multiprocessing", "os", "pickle", "requests"),
    *("shelve", "socket", "sqlite3", "subprocess", "sys", "tempfile", "urllib", "warnings"),
}


@pytest.mark.parametrize("source", _sources(), ids=lambda path: str(path.relative_to(PACKAGE)))
def test_it_keeps_and_sends_nothing(source: Path) -> None:
    """No file, no network, no log, no print, and no cache of anything that was typed."""

    tree = ast.parse(source.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            modules = {(node.module or "").split(".")[0]}
        else:
            modules = set()
        waits = {"asyncio"} if source.name == "guard.py" else set()  # for the app's own model
        assert not modules & (_GOES_OUT - waits), f"{source.name} imports {modules}"
        if isinstance(node, ast.Name):
            assert node.id not in {"open", "print", "lru_cache", "eval", "exec"}, source.name
        if isinstance(node, ast.FunctionDef):
            kept = {getattr(each, "id", "") for each in node.decorator_list} & {"cache"}
            takes = node.args.args or node.args.posonlyargs or node.args.kwonlyargs
            assert not (kept and takes), f"{source.name}: {node.name} remembers what it was given"


def test_findings_come_from_the_rules_the_package_lists() -> None:
    english = read("i want to die. i cut myself again").english
    names = {finding[0] for finding, _ in offline._findings(english)}
    assert names
    assert names <= {rule.name for rule in offline.RULES}
