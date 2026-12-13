"""Render the recording cards from measured results and the selected real clue."""

from html import escape
import json
from pathlib import Path
from .reader import inputs
from .archive import ROOT


def render():
    report = json.loads(Path("results/quiz.json").read_text())
    rows, run = inputs()
    cases = json.loads((ROOT / "cases.json").read_text())
    i = 947
    a, b = run["ranks"][i]["graph"]
    film, person = run["docs"][a][0], run["docs"][b][0]
    graph, vector, second = map(report.get, ["graph", "vector", "second"])
    cards = [
        (
            "Quiz editor / Draft clue",
            f"Who directed the film {film}, and what was his mother's surname?",
            "A quiz editor needs both facts before publishing. Vector search missed the biography.",
        ),
        (
            "Sourcepair / Follow a mention",
            f"{film} → {person} → {cases[i]['graph']['pred']}",
            "SelfGraph extracts names. Sourcepair automatically follows the link in HydraDB and highlights the match for an editor to check.",
        ),
        (
            f"MoreHopQA / Search across {report['records']:,} excerpts",
            f"{graph['exact']:.1%} correct with links, {vector['exact']:.1%} with vector search",
            f"{report['questions']:,} verified questions, one reader, two excerpts. Giving vector search a second pass scored {second['exact']:.1%}.",
        ),
        (
            "Editorial review / Limits",
            "The editor still has to check the facts.",
            f"{graph['joint']:.1%} matched the answer key and retrieved both expected titles. Matching titles cannot establish that the passages prove the answer.",
        ),
    ]
    style = """body{margin:0;background:#112b32;color:#f6fcf7;font:26px/1.45 system-ui}section{height:100vh;box-sizing:border-box;display:flex;flex-direction:column;justify-content:center;padding:8vw;break-after:page}small{color:#a6e3ce;font:600 21px monospace}h1{font:normal 5.4vw/1.10 Georgia;letter-spacing:-.18vw;margin:36px 0}p{margin:0;max-width:970px;color:#deebee}"""
    page = (
        '<!doctype html><meta charset="utf-8"><title>Sourcepair recording cards</title><style>'
        + style
        + "</style>"
    )
    for title, heading, body in cards:
        page += f"<section><small>{escape(title)}</small><h1>{escape(heading)}</h1><p>{escape(body)}</p></section>"
    Path("Sourcepair-frames.html").write_text(page)


if __name__ == "__main__":
    render()
