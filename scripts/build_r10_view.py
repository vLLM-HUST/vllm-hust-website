"""Build a mobile reading copy from the frozen, hash-verified submission."""

import argparse
from pathlib import Path

import site_rules as policy

# Preserve the report's text, tables, figures, expandable evidence and anchors.
# A non-HTML download avoids delivery-time analytics in the saved original.
PRESENTATION = """<style>
body{overflow-wrap:anywhere;line-height:1.65}
nav{font-size:.95rem;display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center;
    border-bottom:1px solid #cbd5e1;padding-bottom:12px}
nav a{padding:6px 0;text-underline-offset:.2em}
nav strong{margin-right:auto;color:#334155}
h1,h2{line-height:1.3;text-wrap:balance}
@media(max-width:640px){
  body{margin:16px auto;padding:0 14px}
  h1{font-size:1.55rem}
  h2{font-size:1.25rem}
  th,td{padding:10px 7px;vertical-align:top}
  table:first-of-type td{white-space:nowrap}
  table:first-of-type th{text-wrap:balance}
  table:nth-of-type(2) th:first-child{width:35%}
  details{padding:12px}
  nav{gap:2px 16px}
}
@media(max-width:365px){
  nav strong{flex-basis:100%}
  th,td{font-size:.9375rem;padding:9px 5px}
}
</style><nav aria-label="历史报告">
<strong>R10 · 历史报告</strong>
<a href="../b0-b1.html?release=r10">版本对照</a>
<a href="./r10-original.bin" download="report.html">下载原始 HTML</a>
</nav>"""


def render(source):
    if policy.report_digest(source, live=False) != policy.R10_HASH:
        raise ValueError("frozen R10 report digest mismatch")
    directory = ".." + policy.R10_PATH.rsplit("/", 1)[0]
    return (
        source.decode("utf8")
        .replace("</style>", "</style>" + PRESENTATION, 1)
        .replace('src="fixed-five.svg"', f'src="{directory}/fixed-five.svg"')
        .replace('href="summary.json"', f'href="{directory}/summary.json"')
        .encode("utf8")
    )


def build(root):
    source = (root / policy.R10_PATH[1:]).read_bytes()
    result = render(source)
    view = root / policy.R10_VIEW[1:]
    view.parent.mkdir(parents=True, exist_ok=True)
    view.write_bytes(result)
    (root / policy.R10_DOWNLOAD[1:]).write_bytes(source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    build(parser.parse_args().root)
