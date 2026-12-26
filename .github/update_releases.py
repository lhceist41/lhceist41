"""Rewrites the release lines between the two markers in README.md."""
import json
import re
import subprocess
from datetime import date
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"
BLOCK = re.compile(r"(<!-- releases:start -->\n).*?(<!-- releases:end -->)", re.S)
PROJECTS = [
    ("UMA Auto+", "uma-auto-plus", [("Set it up", "#instructions"), ("Website", "https://lhceist41.github.io/uma-auto-plus/")]),
    ("GameShift", "GameShift", [("Set it up", "#-quick-start")]),
]


def api(path, *args):
    return subprocess.run(["gh", "api", path, *args], check=True, stdout=subprocess.PIPE, encoding="utf-8").stdout


def line(name, repo, links):
    url = f"https://github.com/lhceist41/{repo}"
    latest = json.loads(api(f"repos/lhceist41/{repo}/releases/latest"))
    counts = api(f"repos/lhceist41/{repo}/releases?per_page=100", "--paginate", "--jq", ".[].assets[].download_count")
    # Rounded down to hundreds, so the file changes with news and not every day.
    downloads = sum(map(int, counts.split())) // 100 * 100
    tag = latest["tag_name"]
    if not re.fullmatch(r"v[\w.-]+", tag):
        raise SystemExit(f"unexpected tag for {repo}: {tag!r}")
    day = date.fromisoformat(latest["published_at"][:10])
    parts = [f"[Download {tag}]({url}/releases/latest)"]
    parts += [f"[{text}]({url + to if to.startswith('#') else to})" for text, to in links]
    return f"- **{name}**: {' · '.join(parts)}<br>Released {day.day} {day:%B %Y}, {downloads:,}+ downloads so far\n"


def main():
    old = README.read_text(encoding="utf-8")
    if len(BLOCK.findall(old)) != 1:
        raise SystemExit("README.md must contain the release markers exactly once")
    lines = "\n" + "".join(line(*p) for p in PROJECTS) + "\n"
    new = BLOCK.sub(lambda m: m[1] + lines + m[2], old)
    if new != old:
        README.write_text(new, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
