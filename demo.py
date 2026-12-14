"""Reproduce the synthetic follow-up report locally. Python 3.9+, no network."""
import json
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def utc(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def analyse(sample):
    snapshot = sample["as_of"]
    utc(snapshot)
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE submissions (
                form TEXT NOT NULL CHECK (form IN ('quote','careers')),
                id TEXT NOT NULL CHECK (length(trim(id)) > 0),
                reference TEXT,
                received TEXT NOT NULL,
                first_reply TEXT,
                state TEXT NOT NULL CHECK (state IN ('verified','spam')),
                category TEXT NOT NULL,
                PRIMARY KEY (form, id),
                UNIQUE (form, reference)
            );
        """)
        for row in sample["events"]:
            received = utc(row["received"])
            if row["first_reply"] and utc(row["first_reply"]) < received:
                raise ValueError("Reply predates submission")
            # NULL references remain distinct. On a repeated key, retain the first row.
            db.execute("""
                INSERT INTO submissions VALUES (
                    :form, :id, NULLIF(:reference, ''), :received, :first_reply, :state, :category
                ) ON CONFLICT DO NOTHING
            """, row)
        sql = (ROOT / "follow_up.sql").read_text(encoding="utf-8")
        return db.execute(sql, {"as_of": snapshot}).fetchall()


def render(rows, snapshot):
    """Draw an accessible SVG preview for the README from the query output."""
    counts = Counter(r["bucket"] for r in rows)
    due = [r for r in rows if r["bucket"] == "due"]
    eligible = sum(counts[k] for k in ("on_time", "late", "due", "waiting"))
    height = max(378, 224 + len(due) * 46)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="{height}" '
        f'viewBox="0 0 1024 {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">ZYVAROX synthetic quote follow-up report</title>',
        f'<desc id="desc">{len(due)} of {eligible} eligible quotes have waited at least '
        '24 hours for a first reply. All records are fictional.</desc>',
        f'<rect width="1024" height="{height}" rx="16" fill="#101f2c"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def label(x, y, content, size=17, colour="#f8f9fa", bold=False, anchor="start"):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(content))}</text>')

    def rect(x, y, width, h, colour):
        svg.append(f'<rect x="{x}" y="{y}" width="{width}" height="{h}" rx="4" fill="{colour}"/>')

    copper, pale, muted = "#efb889", "#fafafa", "#b1c6d5"
    label(36, 41, "ZYVAROX   /   SYNTHETIC DEMO", 15, copper, True)
    label(987, 41, utc(snapshot).strftime("%d %b %Y, %H:%M UTC"), 16, muted, anchor="end")
    label(36, 92, "Which quotes need a first reply?", 33, pale, True)
    rect(36, 117, 952, 1, "#395061")
    label(36, 158, "ELIGIBLE QUOTES", 14, muted, True)
    label(36, 216, eligible, 48, pale, True)
    for i, (text, key) in enumerate([("Replied within 24h","on_time"), ("Replied late","late"),
                                     ("Open under 24h","waiting"), ("Due for follow-up","due")]):
        y = 253 + i * 29
        colour = copper if key == "due" else muted
        label(36, y, text, 17, colour)
        label(290, y, counts[key], 18, colour, True, "end")
    rect(327, 142, 1, height - 174, "#395061")
    label(366, 158, "OPEN FOR 24 HOURS OR MORE", 14, muted, True)
    label(988, 158, "HOURS", 14, muted, True, "end")
    maximum = max([r["age_hours"] for r in due] or [1])
    for i, row in enumerate(due):
        y = 205 + 46 * i
        label(366, y, row["id"], 17, pale, True)
        label(426, y, row["category"])
        rect(566, y - 13, 350, 12, "#2b4254")
        rect(566, y - 13, round(350 * row["age_hours"] / maximum), 12, copper)
        label(988, y, f'{row["age_hours"]:.0f}', 18, copper, True, "end")
    if not due:
        label(366, 208, "No overdue quotes.")
    label(366, height - 38, f'Job applications excluded: {counts["hiring"]}     '
          f'Quotes awaiting review: {counts["review"]}', 15, muted)
    return "\n".join(svg + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    data = json.loads((ROOT / "sample.json").read_text(encoding="utf-8"))
    rows = analyse(data)
    print(f'Synthetic demo | {len(data["events"])} imports | {len(rows)} unique records')
    for row in rows:
        if row["bucket"] == "due":
            print(f'{row["id"]}  {row["category"]:<12}  {row["age_hours"]:g}h')
    print("Counts:", dict(Counter(row["bucket"] for row in rows)))
    (ROOT / "queue.svg").write_text(render(rows, data["as_of"]), encoding="utf-8")
