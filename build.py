"""Produce a standalone, offline demo without bundling credentials or a web server."""

from pathlib import Path


def build():
    html = Path("web/index.html").read_text()
    data = Path("data/review.json").read_text().replace("<", "\\u003c")
    code = Path("web/app.js").read_text()
    for filename, content in [
        ("review.js", f"window.reviewData={data};"),
        ("app.js", code),
    ]:
        marker = f'<script src="{filename}"></script>'
        if html.count(marker) != 1:
            raise ValueError(f"Expected one {filename} script")
        html = html.replace(marker, f"<script>{content}</script>")
    Path("Proviso.html").write_text(html)


if __name__ == "__main__":
    build()
