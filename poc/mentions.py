"""Create auditable mention links using only article titles and body text."""

import json
import re
from collections import defaultdict
from selfgraph import Extraction, SelfGraph
from selfgraph.stores._local import LocalHydraDBStore
from .archive import ROOT
from .screen import sha


def tokens(s):
    return [m.group().casefold() for m in re.finditer(r"\w+", s)]


def mentions(articles):
    starts = defaultdict(list)
    for j, (title, _) in enumerate(articles):
        phrase = tokens(title)
        if phrase and len("".join(phrase)) >= 4:
            starts[phrase[0]].append((phrase, j))
    found = {}
    for i, (_, s) in enumerate(articles):
        offsets = list(re.finditer(r"\w+", s))
        seq = [m.group().casefold() for m in offsets]
        for n, token in enumerate(seq):
            for phrase, j in starts.get(token, []):
                if (
                    i != j
                    and articles[i][0] != articles[j][0]
                    and seq[n : n + len(phrase)] == phrase
                ):
                    found.setdefault(
                        (i, j), (offsets[n].start(), offsets[n + len(phrase) - 1].end())
                    )
    return found


class MentionExtractor:
    async def extract(self, document):
        articles = json.loads(document.text)
        offsets = mentions(articles)
        nodes = [dict(type="Archive", name="collection", id="archive:collection")]
        edges = []
        for i, (title, _) in enumerate(articles):
            key = f"page:p{i}"
            nodes.append(
                dict(type="Page", name=f"p{i}", id=key, properties={"title": title})
            )
            edges.append(
                dict(from_entity="archive:collection", type="INDEXES", to_entity=key)
            )
        for (a, b), (start, end) in offsets.items():
            edges.append(
                dict(
                    from_entity=f"page:p{a}",
                    type="MENTIONS",
                    to_entity=f"page:p{b}",
                    properties=dict(start=start, end=end),
                )
            )
        return Extraction(entities=nodes, relations=edges)


async def traverse(articles):
    text = json.dumps(articles, ensure_ascii=False)
    store = LocalHydraDBStore(str((ROOT / "archive-node").resolve()), start=True)
    async with SelfGraph(
        store=store,
        namespace="desk" + sha("mentions1" + text)[:24],
        extractor=MentionExtractor(),
        level="light",
    ) as g:
        await g.insert.text(text, source_id="articles")
        walk = await g.neighbors(
            "archive:collection", depth=2, direction="out", limit=20000
        )
        if walk.truncated:
            raise RuntimeError("Truncated archive")
        paths = {
            (int(r.from_entity[6:]), int(r.to_entity[6:])): (
                r.properties["start"],
                r.properties["end"],
            )
            for r in walk.relations
            if r.type == "MENTIONS"
        }
        if paths != mentions(articles):
            raise ValueError("Stored paths differ from source mentions")
        return paths
