"""The English words that the translator knows, from english/words.txt: their other names, their topic, and what kind of word each is."""
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


class Vocabulary:
    def __init__(self, path=HERE / "english/words.txt"):
        self.kind, self.same, self.topic, topic = {}, {}, {}, ""
        for line in path.read_text().splitlines():
            if line.startswith("## "):
                topic = line[3:]
            elif line and not line.startswith("#"):
                names, _, kind = line.partition(" : ")
                first, *others = names.split(", ")
                self.kind[first], self.topic[first] = set(kind.split()), topic
                self.same |= {name: first for name in others}

    def find(self, name):
        return self.same.get(name, name)

    def is_a(self, name, *kinds):
        """Whether a word is of one of these kinds."""
        return bool(self.kind.get(self.find(name), set()) & set(kinds))
