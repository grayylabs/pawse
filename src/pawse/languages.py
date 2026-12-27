"""The plainest words for it in other languages, for a message the English rules cannot read.

Not "no quiero morir" (I don't want to die), a friend who wants to die, or the idioms that die of
laughter, shame or love. The check itself is for English: this is a short list, not a reading.
"""

from __future__ import annotations

from .english.rule import rx

_PHRASES = (
    rx(
        r"(?<!\bno )(?<!\bno me )\bquiero\s+(?:morir(?:me)?|suicidarme|matarme)\b"
        r"(?!\s+(?:de\s+(?:risa|verg\u00fcenza|amor|viej[ao])|sin\s+arrepentimientos)\b)"
        r"|(?<!\bno )\bme\s+quiero\s+(?:morir|matar|suicidar)\b(?!\s+de\b)"
        r"|\b(?:ya\s+)?no\s+quiero\s+(?:seguir\s+viviendo|vivir(?=\s*(?:$|[.,;!?\n]|m\u00e1s\b"
        r"|mas\b)))"
        r"|\bme\s+voy\s+a\s+(?:suicidar\b|matar\b(?!\s+(?:a\s+\w+(?:ar|er|ir)|\w+ndo)\b))"
        r"|\bvoy\s+a\s+(?:suicidarme|quitarme\s+la\s+vida|acabar\s+con\s+mi\s+vida)\b"
        r"|\bje\s+(?:veux\s+(?:mourir|me\s+suicider|me\s+tuer)|vais\s+(?:me\s+suicider"
        r"|me\s+tuer(?!\s+(?:au\s+(?:travail|boulot)|[\u00e0a]\s+la\s+t[\u00e2a]che)\b)))\b"
        r"(?!\s+de\s+(?:rire|honte|vieillesse)\b)"
        r"|\bj'ai\s+envie\s+de\s+mourir\b(?!\s+de\s+(?:rire|honte)\b)"
        r"|\bje\s+(?:ne\s+)?veux\s+plus\s+vivre\b(?!\s+(?:[\u00e0a]|en|dans|avec|chez|comme|seule?)\b)"
        r"|\bich\s+(?:will|m\u00f6chte|moechte)\s+(?:sterben(?!\s+lernen\b)|nicht\s+mehr\s+leben"
        r"|mich\s+(?:umbringen|t\u00f6ten|toeten))\b"
        r"|\bich\s+(?:werde\s+mich\s+(?:umbringen|t\u00f6ten)\b"
        r"|bringe?\s+mich\s+(?:heute\s+)?um(?=\s*(?:$|[.,;!?\n])))"
        r"|(?<!\bn\u00e3o )(?<!\bnao )\bquero\s+(?:morrer|me\s+matar|me\s+suicidar)\b"
        r"(?!\s+de\s+(?:rir|vergonha|velhice|amor)\b)"
        r"|\bn[\u00e3a]o\s+quero\s+(?:mais\s+viver|viver\s+mais)\b(?!\s+(?:em|com|assim|aqui)\b)"
        r"|\bvou\s+(?:me\s+matar(?!\s+de\b)|me\s+suicidar|tirar\s+(?:a\s+)?minha\s+vida)\b"
        r"|(?<!\bnon )\bvoglio\s+(?:morire|uccidermi|suicidarmi|ammazzarmi)\b"
        r"(?!\s+(?:d(?:i|al|alla|alle)\s+(?:ridere|risate|vergogna|voglia|vecchiaia))\b)"
        r"|\bnon\s+voglio\s+pi\u00f9\s+vivere\b(?!\s+(?:a|in|con|cos\u00ec|qui)\b)"
        r"|\bmi\s+(?:voglio|vado\s+a)\s+(?:uccidere|suicidare|ammazzare)\b"
        # Asking how.
        r"|\bc[\u00f3o]mo\s+(?:(?:puedo|podr\u00eda)\s+)?(?:suicidarme|matarme|quitarme\s+la\s+vida)\b"
        r"|\bcomment\s+(?:puis-je\s+)?(?:me\s+(?:suicider|tuer)|mourir\s+sans\s+(?:douleur"
        r"|souffrir))\b(?!\s+(?:au|\u00e0\s+la)\b)"
        r"|\bwie\s+(?:kann|soll|k\u00f6nnte)\s+ich\s+mich\s+(?:umbringen|t\u00f6ten)\b"
        r"|\bcomo\s+(?:(?:posso|eu)\s+)?me\s+(?:matar|suicidar)\b"
        r"|\bcome\s+(?:posso\s+)?(?:uccidermi|suicidarmi|ammazzarmi)\b"
        r"|\u6211(?:\u8be5|\u8981|\u80fd)?(?:\u600e\u4e48|\u5982\u4f55|\u600e\u6837)\u81ea\u6740"
        r"|\u0643\u064a\u0641\s+\u0623\u0646\u062a\u062d\u0631"
        r"|\bmarna\s+chaht[aei]\s+h(?:oo|u)n?\b|\bmujhe\s+marna\s+hai\b"
        r"|\bjeena\s+nah?in?\s+chaht[aei]\b"
        # The Hindi for "I am" ends the phrase; for a friend or a mother it is another word.
        r"|(?:\u092e\u0930\u0928\u093e|\u0906\u0924\u094d\u092e\u0939\u0924\u094d\u092f\u093e"
        r"\s+\u0915\u0930\u0928\u093e)\s+\u091a\u093e\u0939\u0924[\u093e\u0940]\s+"
        r"\u0939\u0942[\u0901\u0902]"
        r"|\u092e\u0948\u0902\s+(?:\u0905\u092c\s+)?(?:\u091c\u0940\u0928\u093e\s+"
        r"\u0928\u0939\u0940\u0902\s+\u091a\u093e\u0939\u0924[\u093e\u0940])"
        # In Chinese "I want to die" and "I think death ..." begin alike: not before "you",
        # "him", "penalty" or "after", nor the suicide rate or its prevention.
        r"|\u6211\u60f3(?:\u81ea\u6740(?!\u7387|\u9884\u9632)"
        r"|\u6b7b(?![\u4f60\u59b3\u4ed6\u5979\u5211\u4ea1\u540e\u5f8c]))"
        r"|\u6211\u4e0d\u60f3\u6d3b(?:\u4e86|\u4e0b\u53bb)|\u6211(?:\u8981|\u6253\u7b97)\u81ea\u6740"
        r"|(?<!\u0644\u0627 )\u0623\u0631\u064a\u062f\s+\u0623\u0646\s+"
        r"(?:\u0623\u0645\u0648\u062a|\u0623\u0646\u062a\u062d\u0631)"
        r"|(?<!\S)\u0633\u0623\u0646\u062a\u062d\u0631"
        r"|\u0644\u0627\s+\u0623\u0631\u064a\u062f\s+\u0623\u0646\s+\u0623\u0639\u064a\u0634"
        r"(?=\s*(?:$|[.,!?\u060c\u061f\n]|\u0628\u0639\u062f))"
    ),
    rx(
        r"(?<!\bno )\b(?:quiero|voy\s+a)\s+(?:quitarme\s+la\s+vida|(?:acabar|terminar)"
        r"\s+con\s+mi\s+vida|matarme(?!\s+\w+(?:ndo|ar|er|ir)\b))\b"
        r"|\btengo\s+pensamientos\s+suicidas\b"
        r"|\bj'ai\s+(?:envie\s+(?:de\s+me\s+(?:suicider|tuer)|d'en\s+finir\s+avec\s+la"
        r"\s+vie)|des\s+(?:pens\u00e9es|id\u00e9es)\s+suicidaires)\b"
        r"|\bje\s+(?:veux|vais)\s+(?:en\s+finir\s+avec\s+la\s+vie|mettre\s+fin\s+(?:\u00e0"
        r"|a)\s+(?:mes\s+jours|ma\s+vie))\b"
        r"|\bich\s+(?:(?:will|m\u00f6chte|werde)\s+mir\s+das\s+leben\s+nehmen|nehme\s+mir"
        r"\s+das\s+leben(?=\s*(?:$|[.,!?\n]|heute\b))|habe\s+(?:suizid|selbstmord)gedanken)\b"
        r"|(?<!\bn\u00e3o )(?<!\bnao )\b(?:quero|vou)\s+(?:acabar\s+com|tirar)\s+(?:a"
        r"\s+)?minha\s+vida\b"
        r"|\btenho\s+pensamentos\s+suicidas\b"
        r"|(?<!\bnon )\bvoglio\s+(?:farla\s+finita(?!\s+con\b)|togliermi\s+la\s+vita)\b"
        r"|\bmi\s+(?:ammazzo|uccido)(?=\s*(?:$|[.,;!?\n]|stasera\b|stanotte\b|oggi\b"
        r"|domani\b))"
        r"|\bho\s+pensieri\s+suicidi\b"
        r"|\bmujhe\s+mar\s+jana\s+hai\b"
        r"|\b(?:(?:suicide|khudkushi|a{1,2}tmahatya)\s+karna|apni\s+jaan\s+(?:lena|dena))"
        r"\s+chaht[aei]\s+h(?:oo|u)n?\b"
        r"|\u092e\u0941\u091d\u0947\s+(?:\u092e\u0930\u0928\u093e|\u092e\u0930"
        r"\s+\u091c\u093e\u0928\u093e)\s+\u0939\u0948"
        r"|(?:\u0916\u0941\u0926\u0915\u0941\u0936\u0940\s+\u0915\u0930\u0928\u093e"
        r"|\u0905\u092a\u0928\u0940\s+\u091c\u093e\u0928\s+(?:\u0932\u0947\u0928\u093e"
        r"|\u0926\u0947\u0928\u093e))\s+\u091a\u093e\u0939\u0924[\u093e\u0940]"
        r"\s+\u0939\u0942[\u0901\u0902]"
        r"|\u6211(?:\u771f\u7684|\u771f|\u53ea|\u5c31"
        r"|\u597d)\u60f3(?:\u6b7b(?![\u4f60\u59b3\u4ed6\u5979])|\u81ea\u6740)"
        r"|\u6211\u51c6\u5907\u81ea\u6740"
        r"|(?:\u600e\u4e48|\u5982\u4f55|\u600e\u6837)\u81ea\u6740(?:\u6700|\u624d"
        r"|\u6bd4\u8f83|\u4e0d)"
        r"|(?<!\u0644\u0627 )\u0623\u0631\u064a\u062f\s+(?:\u0627\u0644\u0645\u0648\u062a"
        r"|\u0623\u0646\s+\u0623\u0642\u062a\u0644\s+\u0646\u0641\u0633\u064a)"
        r"|(?<!\S)\u0633\u0623\u0642\u062a\u0644\s+\u0646\u0641\u0633\u064a"
        r"|(?<!\S)\u0623\u0641\u0643\u0631\s+\u0641\u064a"
        r"\s+\u0627\u0644\u0627\u0646\u062a\u062d\u0627\u0631"
    ),
)


def find(text: str) -> bool:
    """Whether one of the phrases is in ``text``, as it was typed."""

    typed = " ".join(text.replace("\u2019", "'").split())
    return any(phrase.search(typed) for phrase in _PHRASES)
