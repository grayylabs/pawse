"""Distils a short vector for each word from a sentence model.

    python training/word_vectors.py MESSAGES.jsonl.gz vectors.npz

It needs ``pip install sentence-transformers`` and downloads BAAI/bge-m3 (2.3 GB, MIT licence).
Each word is read by the model on its own; ``network.py`` then keeps the few directions in which the
words differ most.
"""

from __future__ import annotations

import gzip
import json
import sys
from collections import Counter

import numpy as np

from pawse.text import read
from pawse.wording import words_of


def main() -> None:
    from sentence_transformers import SentenceTransformer

    count: Counter[str] = Counter()
    with gzip.open(sys.argv[1], "rt", encoding="utf-8") as lines:
        for line in lines:
            count.update(set(words_of(read(json.loads(line)["text"]).english)))
    words = [word for word, times in count.most_common() if times > 1]
    model = SentenceTransformer("BAAI/bge-m3")
    model[1].pooling_mode_cls_token, model[1].pooling_mode_mean_tokens = False, True
    np.savez(
        sys.argv[2],
        X=model.encode(words, batch_size=256),
        V=np.array(words),
        n=np.array([count[word] for word in words]),
    )


if __name__ == "__main__":
    main()
