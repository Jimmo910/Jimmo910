#!/usr/bin/env python3
"""Рисует картинки профиля. Только стандартная библиотека.

  python3 scripts/build.py           перерисовать SVG по data/stats.json
  python3 scripts/build.py --fetch   сначала обновить data/stats.json (нужен GITHUB_TOKEN)

Буквы рисуются контурами из scripts/font/glyphs.json (Golos Text, лицензия OFL),
поэтому картинки одинаковы на всех устройствах и не зависят от шрифтов читателя.
"""
import datetime
import json
import math
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "stats.json"
ASSETS = ROOT / "assets"
FONT = json.loads((ROOT / "scripts/font/glyphs.json").read_text("utf-8"))

LOGIN = "Jimmo910"
OWN = ["edt-sonarq-plugin", "naparnik-agent", "edt-plugin-pack", "edt-fast-button"]
CONTRIB = ["DitriXNew/EDT-MCP", "Xelgo/better-tools", "1c-neurofish/ibcmd-rs"]

THEMES = {
    "light": dict(ground="#FFD83D", ink="#1A190F", line="#1A190F",
                  card="#FFF9E0", edge="#E6D48A", text="#1A190F", muted="#5F5733",
                  accent="#E0A800"),
    "dark": dict(ground="#1C1B12", ink="#FFF6CF", line="#FFD83D",
                 card="#1C1B12", edge="#474226", text="#FFF6CF", muted="#BDB28A",
                 accent="#FFD83D"),
}


# --- данные -----------------------------------------------------------------

def graphql(query):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Нужна переменная GITHUB_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query}).encode(),
        {"Authorization": f"Bearer {token}", "User-Agent": "profile-figures"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(f"GitHub ответил ошибкой: {body['errors']}")
    return body["data"]


def fetch():
    merged = f"author:{LOGIN} is:pr is:merged is:public"

    def count(alias, extra):
        return f'{alias}: search(type: ISSUE, query: "{merged} {extra}") {{ issueCount }}'

    parts = [count("total", f"-user:{LOGIN}")]
    parts += [count(f"c{i}", f"repo:{r}") for i, r in enumerate(CONTRIB)]
    parts += [
        f'r{i}: repository(owner: "{LOGIN}", name: "{r}") {{ stargazerCount '
        "releases(first: 100, orderBy: {field: CREATED_AT, direction: DESC}) { totalCount "
        "nodes { tagName isDraft isPrerelease releaseAssets(first: 100) "
        "{ nodes { downloadCount } } } } }"
        for i, r in enumerate(OWN)
    ]
    d = graphql("{" + "\n".join(parts) + "}")

    own = {}
    for i, name in enumerate(OWN):
        repo = d[f"r{i}"]
        rel = repo["releases"]
        if rel["totalCount"] > 100:
            sys.exit(f"{name}: больше 100 релизов, нужна постраничная загрузка")
        nodes = [n for n in rel["nodes"] if not n["isDraft"]]
        own[name] = {
            "stars": repo["stargazerCount"],
            "releases": len(nodes),
            "version": next((n["tagName"] for n in nodes if not n["isPrerelease"]), ""),
            "downloads": sum(a["downloadCount"] for n in nodes
                             for a in n["releaseAssets"]["nodes"]),
        }
    return {
        "merged_total": d["total"]["issueCount"],
        "merged": {r: d[f"c{i}"]["issueCount"] for i, r in enumerate(CONTRIB)},
        "own": own,
    }


def refresh():
    old = json.loads(DATA.read_text("utf-8")) if DATA.exists() else {}
    new = fetch()
    # Поиск GitHub иногда отдаёт неполный результат: слитых PR резко меньше не становится.
    if new["merged_total"] < 0.95 * old.get("merged_total", 0) or not new["merged_total"]:
        sys.exit("Слитых PR стало заметно меньше, похоже на неполный ответ. Файлы не тронуты.")
    if {k: v for k, v in old.items() if k != "changed"} == new:
        return
    new["changed"] = datetime.date.today().isoformat()
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", "utf-8")


# --- рисование ----------------------------------------------------------------

def plural(n, one, few, many):
    if 11 <= n % 100 <= 14:
        return many
    return one if n % 10 == 1 else few if 2 <= n % 10 <= 4 else many


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.body, self.defs = [], {}

    def add(self, s):
        self.body.append(s)

    @staticmethod
    def width(s, size, weight=500):
        g = FONT["weights"][str(weight)]
        return sum(g[c][0] for c in s) * size / FONT["upm"]

    def text(self, x, y, s, size, fill, weight=500, anchor="start"):
        w = self.width(s, size, weight)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        if x < 0 or x + w > self.w:
            sys.exit(f"Строка не помещается: {s!r}")
        k, pen, out = size / FONT["upm"], 0, []
        for c in s:
            adv, d = FONT["weights"][str(weight)][c]
            if d:
                gid = f"g{weight}-{ord(c):x}"
                self.defs[gid] = d
                out.append(f'<use href="#{gid}" x="{pen}"/>')
            pen += adv
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) '
                 f'scale({k:.4f} {-k:.4f})">{"".join(out)}</g>')
        return x + w

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
                 f'fill="{fill}"{f" rx={chr(34)}{r}{chr(34)}" if r else ""}{extra}/>')

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in sorted(self.defs.items()))
        t = escape(self.title)
        (ASSETS / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{t}">'
            f'<title>{t}</title><defs>{defs}</defs>{"".join(self.body)}</svg>\n', "utf-8")


def hero(st, theme):
    c, n = THEMES[theme], st["merged_total"]
    s = Svg(900, 650, f"Артём Дёмин. Одна линия расходится к ИИ-агентам, сходится на приёмке "
                      f"и превращается в {n} квадратов: по одному на слитый pull request")
    s.rect(0, 0, 900, 650, c["ground"], 12)
    s.text(44, 132, "Артём Дёмин", 112, c["ink"], 900)
    s.text(48, 192, "Разрабатываю на 1С с командой ИИ-агентов", 35, c["ink"])

    # Поле: один квадрат на один PR; шаг подбирается так, чтобы поле всегда влезало.
    x0, y0, bw, bh = 508, 262, 344, 240
    pitch = 40.0
    while math.floor(bw / pitch) * math.floor(bh / pitch) < n:
        pitch -= 0.1
    rows = math.floor(bh / pitch)
    side = pitch * 0.74
    d = "".join(f"M{x0 + (i // rows) * pitch:.1f} {y0 + (i % rows) * pitch:.1f}"
                f"h{side:.1f}v{side:.1f}h-{side:.1f}z" for i in range(n))
    s.add(f'<path fill="{c["line"]}" d="{d}"/>')

    # Линия человека -> линии агентов -> приёмка -> поле.
    mid, a, b, gate = y0 + bh / 2, 130, 262, 408
    s.add(f'<g fill="none" stroke="{c["line"]}">')
    s.add(f'<path stroke-width="14" d="M0 {mid}H{a}"/>')
    lanes = 11
    for i in range(lanes):
        y = y0 + 6 + i * (bh - 12) / (lanes - 1)
        s.add(f'<path stroke-width="2.5" d="M{a - 4} {mid}C{a + 62} {mid} {a + 62} {y:.1f} '
              f'{b - 50} {y:.1f}H{b + 50}C{gate - 62} {y:.1f} {gate - 62} {mid} {gate + 4} {mid}"/>')
    s.add(f'<path stroke-width="14" d="M{gate} {mid}H{x0 - 16}"/></g>')
    for i in range(lanes):
        y = y0 + 6 + i * (bh - 12) / (lanes - 1)
        s.rect(b - 40 + (i * 37) % 74, y - side / 2, side, side, c["line"])
    s.rect(gate - 9, mid - 42, 18, 84, c["line"])

    s.text(48, 572, "задача", 32, c["ink"], 700)
    s.text(b - 20, 572, "агенты", 32, c["ink"], 700, "middle")
    s.text(gate - 8, 572, "приёмка", 32, c["ink"], 700, "middle")
    s.text(x0, 572, f"{n} {plural(n, 'слитый', 'слитых', 'слитых')} PR", 32, c["ink"], 700)
    s.text(x0, 610, "в чужих проектах", 32, c["ink"])
    s.save(f"hero-{theme}.svg")


CARDS = {
    "edt-sonarq-plugin": ("SonarQ in EDT", ["Замечания SonarQube к коду 1С —", "прямо в редакторе 1C:EDT"],
                          ["1111100", "0000000", "0111110", "0000000", "0222200", "0000000", "1111000"]),
    "naparnik-agent": ("Naparnik Agent", ["ИИ-агент в терминале, работает", "через API 1С:Напарник"],
                       ["1000000", "0100000", "0010000", "0100000", "1000000", "0000000", "0002222"]),
    "edt-plugin-pack": ("edt-plugin-pack", ["Набор плагинов для 1C:EDT:", "одна ссылка или офлайн-архив"],
                        ["1110111", "1110111", "1110111", "0000000", "1110222", "1110222", "1110222"]),
    "edt-fast-button": ("EDT Fast Button", ["Безопасные действия Git", "из меню проекта в 1C:EDT"],
                        ["0001000", "0001100", "1111110", "0001100", "0001000", "0000000", "2222222"]),
}


def card(st, repo, theme):
    c, o = THEMES[theme], st["own"][repo]
    title, lines, icon = CARDS[repo]
    facts = [(o["stars"], plural(o["stars"], "звезда", "звезды", "звёзд")),
             (o["releases"], plural(o["releases"], "релиз", "релиза", "релизов")),
             (o["downloads"], plural(o["downloads"], "скачивание", "скачивания", "скачиваний"))]
    s = Svg(410, 214,  # 8 px снизу - зазор между рядами
              f"{title}. {' '.join(lines)}. Версия {o['version']}, "
                      + ", ".join(f"{n} {w}" for n, w in facts))
    s.rect(.5, .5, 409, 205, c["card"], 6, f' stroke="{c["edge"]}"')
    for r, row in enumerate(icon):
        for q, v in enumerate(row):
            if v != "0":
                s.rect(330 + q * 8, 22 + r * 8, 6, 6, c["accent"] if v == "2" else c["text"])
    s.text(22, 44, title, 25, c["text"], 700)
    s.text(22, 66, o["version"], 15, c["muted"])
    for i, line in enumerate(lines):
        s.text(22, 100 + i * 23, line, 17, c["text"])
    x = 22
    for n, w in facts:
        s.text(x, 166, str(n), 25, c["text"], 700)
        x = max(s.text(x, 186, w, 15, c["muted"]), x + s.width(str(n), 25, 700)) + 30
    s.save(f"{repo}-{theme}.svg")


def contrib(st, theme):
    c = THEMES[theme]
    names = {"DitriXNew/EDT-MCP": "EDT-MCP", "Xelgo/better-tools": "Better Tools",
             "1c-neurofish/ibcmd-rs": "ibcmd-rs"}
    s = Svg(840, 170, "Слитые pull request: " + ", ".join(
        f"{names[r]} {st['merged'][r]}" for r in CONTRIB))
    s.rect(.5, .5, 839, 169, c["card"], 6, f' stroke="{c["edge"]}"')
    for x, r in zip((36, 330, 620), CONTRIB):
        s.text(x, 92, str(st["merged"][r]), 76, c["text"], 900)
        s.text(x + 2, 138, names[r], 32, c["muted"])
    s.save(f"contrib-{theme}.svg")


def main():
    if "--fetch" in sys.argv[1:]:
        refresh()
    st = json.loads(DATA.read_text("utf-8"))
    ASSETS.mkdir(exist_ok=True)
    for theme in THEMES:
        hero(st, theme)
        contrib(st, theme)
        for repo in OWN:
            card(st, repo, theme)


if __name__ == "__main__":
    main()
