"""Load one edition folder and turn it into the atlas payload."""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"^[a-z][a-z0-9-]{0,31}$")
PREFIX = re.compile(r"^[a-z][a-z0-9.-]{1,40}\.$")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def edition_dir(name):
    if not ID.fullmatch(name):
        raise ValueError("选本目录名只能用小写字母、数字和连字符")
    path = ROOT / "editions" / name
    if not (path / "edition.json").is_file():
        raise ValueError(f"找不到 editions/{name}/edition.json")
    return path


def load_edition(name):
    folder = edition_dir(name)
    data = json.loads(read(folder / "edition.json"))
    if data.get("id") != name:
        raise ValueError("edition.json 的 id 必须与目录名相同")
    for key in ("title", "storagePrefix", "openingTitle", "openingAuthor"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"edition.json 缺少 {key}")
    if not PREFIX.fullmatch(data["storagePrefix"]):
        raise ValueError("storagePrefix 只能用小写字母、数字、点和连字符，并以点结尾")
    groups = data.get("groups")
    if not isinstance(groups, list) or not groups:
        raise ValueError("groups 不能为空")
    books = [[]]
    prose = []
    names = []
    titles = []
    for group in groups:
        group_name = str(group.get("name", "")).strip()
        era = str(group.get("era", "")).strip() or " "
        works = group.get("works")
        if not group_name or not isinstance(works, list) or not works:
            raise ValueError("每个分组都要有名称和至少一篇作品")
        names.append(group_name)
        entries = []
        for work in works:
            title = str(work.get("title", "")).strip()
            lines = work.get("lines")
            paragraphs = work.get("prose")
            if paragraphs is None:
                paragraphs = []
            if not isinstance(paragraphs, list) or any(not isinstance(p, str) or not p.strip() for p in paragraphs):
                raise ValueError(f"{title or group_name} 的 prose 必须是非空段落")
            if lines is None:
                cue = str(work.get("cue", "")).strip() or title[:8]
                lines = [cue]
            if (not title or not isinstance(lines, list) or not lines
                    or any(not isinstance(line, str) or not line.strip() for line in lines)):
                raise ValueError(f"{group_name} 里有作品缺少标题或地图短句")
            if len(title) > 12:
                raise ValueError(f"地图标题请控制在 12 字以内：{title}")
            titles.append(title)
            entries.append([title, [line.strip() for line in lines]])
            prose.append([p.strip() for p in paragraphs])
        books[0].append([group_name, entries, era])
    if len(set(names)) != len(names):
        raise ValueError("分组名称不能重复")
    if len(set(titles)) != len(titles):
        raise ValueError("作品标题不能重复，地图按名称查找时只保留先出现的一篇")
    opening = data["openingTitle"]
    author = data["openingAuthor"]
    if opening not in titles or author not in names:
        raise ValueError("openingTitle 和 openingAuthor 必须能在选本里找到")
    reading = data.get("reading") or ("prose" if any(prose) else "lines")
    if reading not in ("lines", "prose"):
        raise ValueError("reading 只能是 lines 或 prose")
    data["reading"] = reading
    return data, books, prose


def marks_for(books):
    marks = []
    for group in books:
        for _name, poems, _era in group:
            for _title, lines in poems:
                marks.append([["。"] * len(lines), list(range(len(lines)))])
    return marks


def sources_for(books, edition_id):
    rows, n = [], 1
    for group in books:
        for name, poems, _era in group:
            for title, _lines in poems:
                rows.append([name, title, f"{edition_id}-{n}", f"/{edition_id}/{n}"])
                n += 1
    return rows


def layout_for(books):
    authors = [author for group in books for author in group]
    crowded = len(authors) > 6 or any(len(poems) > 4 for _name, poems, _era in authors)
    return tiled_layout(authors) if crowded else open_layout(authors)


def open_layout(authors):
    views = []
    for tall in (False, True):
        width, height = (1380, 2640) if tall else (2640, 1360)
        cx, cy = width * 0.5, height * 0.5
        cols = max(1, math.ceil(math.sqrt(len(authors))))
        rows = math.ceil(len(authors) / cols)
        gap_x = width * (0.28 if cols < 3 else 0.22)
        gap_y = height * (0.36 if rows < 3 else 0.28)
        view = []
        for index, (_name, poems, _era) in enumerate(authors):
            col, row = index % cols, index // cols
            ox = cx + (col - (cols - 1) / 2) * gap_x
            oy = cy + (row - (rows - 1) / 2) * gap_y
            slots = [[round(ox, 2), round(oy, 2), 52, 0, round(ox - 120, 2), 140]]
            for work_index, (_title, lines) in enumerate(poems):
                wx = ox + (work_index - (len(poems) - 1) / 2) * 96
                wy = oy + 88
                slots.append([round(wx, 2), round(wy, 2), 22, 0])
                for line_index, _line in enumerate(lines):
                    slots.append([round(wx, 2), round(wy + 36 + line_index * 28, 2), 15, 0])
            view.append(slots)
        views.append(view)
    return views


def tiled_layout(authors):
    views = []
    for tall in (False, True):
        width, height = (1380, 2640) if tall else (2640, 1360)
        cols = max(1, math.ceil(math.sqrt(len(authors))))
        rows = math.ceil(len(authors) / cols)
        cell_w, cell_h = width / cols, height / rows
        view = []
        for index, (_name, poems, _era) in enumerate(authors):
            col, row = index % cols, index // cols
            left, top = col * cell_w, row * cell_h
            ox, oy = left + cell_w * 0.5, top + 54
            slots = [[round(ox, 2), round(oy, 2), 42, 0, round(ox - 96, 2), 108]]
            columns = 2
            row_pitch = 46 if not tall else 58
            usable = cell_h - 118
            while columns < 6 and ((len(poems) + columns - 1) // columns) * row_pitch > usable:
                columns += 1
            span = cell_w * 0.9
            for work_index, (_title, lines) in enumerate(poems):
                wx = left + cell_w * 0.05 + ((work_index % columns) + 0.5) * (span / columns)
                wy = oy + 62 + (work_index // columns) * row_pitch
                slots.append([round(wx, 2), round(wy, 2), 13, 0])
                for line_index, _line in enumerate(lines):
                    slots.append([round(wx, 2), round(wy + 17 + line_index * 13, 2), 10, 0])
            view.append(slots)
        views.append(view)
    return views


def copy_source(data):
    labels = {
        "id": data["id"],
        "title": data["title"],
        "searchPlaceholder": data.get("searchPlaceholder") or "分组、篇名、短句",
        "searchLabel": data.get("searchLabel") or "查找分组、篇名或短句",
        "searchTitle": data.get("searchTitle") or "查找",
        "searchEmpty": data.get("searchEmpty") or "没有找到相应条目",
        "canvasLabel": data.get("canvasLabel") or f"{data['title']}。用斜杠查找，问号打开偏好与快捷键。",
        "studioEntry": data.get("studioEntry") or "卷面、字体与页面　 ›",
        "studioLayers": data.get("studioLayers") or ["分组", "篇名", "要句", "短句"],
        "roles": data.get("roles") or {
            "group": "分组", "work": "篇名", "line": "短句",
            "heading": "题签", "byline": "署名", "body": "正文",
        },
        "storagePrefix": data["storagePrefix"],
        "legacyPrefix": data.get("legacyPrefix") or data["storagePrefix"],
        "openingTitle": data["openingTitle"],
        "openingAuthor": data["openingAuthor"],
        "reading": data["reading"],
    }
    body = json.dumps(labels, ensure_ascii=False, indent=2)
    return "/** Generated from edition.json. Edit the edition, then rebuild. */\nexport const copy = " + body + ";\n"
