#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查一个文档包，并把它生成成一个网页。

用法：
    python build.py <文档包文件夹> [-o 输出文件夹] [--force] [--images auto|embed|folder]

文档包的写法见 ../references/package.md。
这个脚本不做任何判断：同一个文档包，每次生成的页面都一样。
检查不过时打印「错误」并以 1 退出，不生成页面。
"""
import argparse
import base64
import html
import json
import os
import re
import shutil
import sys
import unicodedata
from urllib.parse import unquote

if sys.version_info < (3, 10):
    print("错误：需要 Python 3.10 以上，现在是 " + sys.version.split()[0])
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor"))
if sys.version_info < (3, 11):
    # Python 3.10 上 mistune 要从 typing_extensions 里取 Self；没装时给一个替身，只用于类型标注
    try:
        import typing_extensions  # noqa: F401
    except ImportError:
        import types
        import typing

        _shim = types.ModuleType("typing_extensions")
        _shim.Self = typing.Any
        sys.modules["typing_extensions"] = _shim

import mistune  # noqa: E402
import latex2mathml.commands as tex_commands  # noqa: E402
from latex2mathml.converter import convert as tex_to_mathml  # noqa: E402
from latex2mathml.symbols_parser import convert_symbol  # noqa: E402

SHELL = os.path.join(HERE, "..", "assets", "shell.html")
LANGS = ("zh-CN", "ja", "en")
NAV_MAX = 14          # 短标题和后来起的标题最多这么宽（汉字算 1，英文字母算半个）：目录默认的宽度下一行放得下
NAV_LONG = 24         # 标题超过这么宽才算长、才可以写短标题：目录拉到最宽，一行也放不下
KEY_MIN = 2           # 关键词至少两个字符
LINK_MIN = 8          # 一个标题最多收到多少个小节的跳转：有正文的小节数的十分之一，
LINK_SHARE = 10       # 但不低于 8 个
EMBED_MAX = 15 * 1024 * 1024   # 图片加起来不超过这么多时放进网页文件里，超过就放在旁边的 images 文件夹
IMAGE_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
    ".webp": "image/webp", ".svg": "image/svg+xml", ".bmp": "image/bmp", ".avif": "image/avif",
}
TEXT_SOURCES = (".md", ".markdown", ".txt")


class Problems:
    """收集错误。错误有一条就不生成页面。"""

    def __init__(self):
        self.errors = []

    def error(self, where, text):
        self.errors.append((where + "：" if where else "") + text)


def esc(text, quote=True):
    return html.escape(text, quote=quote)


def width(text):
    """目录里占多宽：汉字、假名、全角符号算 1，其余算半个。"""
    return sum(1 if unicodedata.east_asian_width(c) in "WF" else 0.5 for c in text)


def squash(text):
    return re.sub(r"\s+", " ", text).strip()


def pieces(text):
    """把标题拆成不能再拆的小块：汉字、假名、标点各算一块，英文单词和一串数字整个算一块。空白不算。"""
    out, word = [], ""
    for c in text:
        if c.isalnum() and unicodedata.east_asian_width(c) not in "WF":
            word += c
            continue
        if word:
            out.append(word)
            word = ""
        if not c.isspace():
            out.append(c)
    if word:
        out.append(word)
    return out


def cut_from(short, full):
    """short 是不是从 full 里只删不换得来的：它的每一小块都在 full 里，先后也一样。"""
    rest = iter(pieces(full))
    return all(p in rest for p in pieces(short))


# 标题开头的编号：2.3、2.3.1、5.、3、、(1)、①、第 2 章。单独一个数字后面跟空格的（如「3 种功能」）不算。
NUMBER_RE = re.compile(r"(?:\d+(?:\.\d+)+\.?|\d+[.．、)）]|[（(]\d+[)）]|[①-⑳]|第\s*[0-9一二三四五六七八九十百]+\s*[章节篇部讲课])")


def number_of(title):
    m = NUMBER_RE.match(title.strip())
    return m.group(0) if m else ""


def brief(text, n=24):
    text = squash(text)
    return text if len(text) <= n else text[:n] + "…"


# ---------- 标题行末尾的标注 ----------
# 写法：## 标题 {key="词1|词2" nav="短标题" made}
ITEM = r'(?:(?:key|nav)="[^"]*"|made)'
ATTR_RE = re.compile(r"[ \t]*\{[ \t]*(" + ITEM + r"(?:[ \t]+" + ITEM + r")*)[ \t]*\}[ \t]*$")
ATX_RE = re.compile(r"^( {0,3})(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def split_marks(text):
    """从一份文档的文字里取出每个标题行的标注。返回去掉标注后的文字，和按先后排的标题清单。"""
    lines, heads, fence = text.split("\n"), [], None
    for i, line in enumerate(lines):
        if fence:
            m = FENCE_RE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line[m.end():].strip():
                fence = None
            continue
        m = FENCE_RE.match(line)
        if m:
            fence = m.group(1)
            continue
        m = ATX_RE.match(line)
        if not m:
            continue
        title = re.sub(r"[ \t]+#+$", "", m.group(3) or "")
        marks = {"key": [], "nav": None, "made": False}
        a = ATTR_RE.search(title)
        if a:
            title = title[:a.start()]
            for item in re.findall(ITEM, a.group(1)):
                if item == "made":
                    marks["made"] = True
                elif item.startswith("key="):
                    marks["key"] += [k.strip() for k in item[5:-1].split("|") if k.strip()]
                else:
                    marks["nav"] = item[5:-1].strip()
            lines[i] = m.group(1) + m.group(2) + " " + title
        heads.append({"line": i + 1, "level": len(m.group(2)), "title": title, **marks})
    return "\n".join(lines), heads


# ---------- 认公式的规则 ----------
# 单独一行的：上下各一行 $$。行内的：$…$，而且开头的 $ 后面不能是空白，结尾的 $ 前面不能是空白、后面不能是数字。
# 这样「从 $0.10 降到 $0.029」这种价钱不会被当成公式。
MATH_BLOCK = r"^ {0,3}\$\$[ \t]*\n(?P<math_text>[\s\S]+?)\n\$\$[ \t]*$"
MATH_INLINE = r"\$(?!\s)(?P<math_text>(?:\\.|[^$\\\n])+?)(?<!\s)\$(?!\d)"


def math_plugin(md):
    def block(parser, m, state):
        state.append_token({"type": "block_math", "raw": m.group("math_text")})
        return m.end() + 1

    def inline(parser, m, state):
        state.append_token({"type": "inline_math", "raw": m.group("math_text")})
        return m.end()

    md.block.register("block_math", MATH_BLOCK, block, before="list")
    md.inline.register("inline_math", MATH_INLINE, inline, before="link")


# ---------- 公式 ----------
BLOCKED = {r"\def", r"\newcommand", r"\newenvironment", r"\DeclareMathOperator", r"\href", r"\class",
           r"\style", r"\unicode", r"\verb"}
KNOWN = set()
for _name in dir(tex_commands):
    _value = getattr(tex_commands, _name)
    if not _name.isupper():
        continue
    for _item in ([_value] if isinstance(_value, str) else _value if isinstance(_value, (tuple, list, set, frozenset, dict)) else []):
        if isinstance(_item, str) and _item.startswith("\\"):
            KNOWN.add(_item)
KNOWN -= BLOCKED
ENVS = {m.lstrip("\\") for m in tex_commands.MATRICES}


def known(cmd):
    if cmd in BLOCKED:
        return False
    if cmd in KNOWN or convert_symbol(cmd) is not None:
        return True
    return cmd.endswith("*") and known(cmd[:-1])


def render_tex(source, block):
    """把一个公式转成浏览器能直接显示的 MathML。转不了时返回 (None, 原因)。

    只有同时满足这几条才转，否则页面上保留原来的公式代码：
    用到的命令和环境全都认得；没有自定义命令；程序没有报错；转出来的东西里没有漏出来的反斜杠。
    """
    for name in re.findall(r"\\(?:begin|end)\s*\{([^}]*)\}", source):
        if name not in ENVS:
            return None, "用了不认识的环境 " + name
    for cmd in re.findall(r"\\(?:[A-Za-z]+\*?|.)", source):
        if not known(cmd):
            return None, "用了不认识的命令 " + cmd
    if "&" in source.replace(r"\&", "") and not re.search(r"\\begin\s*\{", source):
        return None, "有对齐用的 & 却没有环境"
    depth = 0
    for ch in re.sub(r"\\.", "", source):      # 先去掉 \{ \} 这类写法，再数花括号
        depth += 1 if ch == "{" else -1 if ch == "}" else 0
        if depth < 0:
            break
    if depth != 0:
        return None, "花括号不成对"
    try:
        out = tex_to_mathml(source, display="block" if block else "inline")
    except Exception as e:   # 转换程序自己报的错
        return None, "转换程序报错 " + type(e).__name__
    if "\\" in out or "<mi>&</mi>" in out or "&amp;" in out:
        return None, "转出来的结果里漏出了没处理的东西"
    return out, None


# ---------- 把一份文档变成网页代码 ----------
class Doc:
    def __init__(self, pkg, index, file, source):
        self.pkg, self.index, self.file, self.source = pkg, index, file, source
        self.id = "d%d" % index
        self.heads = []        # 顶层的标题，按先后
        self.html = ""
        self.raw = ""


class Renderer:
    """照着解析出来的结构逐块写网页代码。认不出的东西原样当文字留着。"""

    def __init__(self, pkg, doc, problems):
        self.pkg, self.doc, self.problems = pkg, doc, problems
        self.open = []         # 现在所在的各级标题，用来把正文算到它们名下
        self.mute = 0          # 大于 0 时不加跳转：正在写标题、表头，或者已经在一个链接里面

    def where(self):
        return self.doc.file

    def here(self):
        """现在写到哪一节了：最里面那一级标题的文字。"""
        return self.open[-1]["title"] if self.open else ""

    # ---- 关键词跳转 ----
    # 只跳到标题。正文里出现某个标题的关键词时，变成跳到那个标题的链接。规则写死在这里，不靠人逐处加：
    # - 长的词先认；英文和数字要是完整的词，夹在更长的词里（如 SKILL.md 里的 skill）不算
    # - 标题、代码、表头、已有的链接里的字不动
    # - 目标是当前这一节、它的上级或者这份文档自己时不加；同一个目标，一个小节里只加第一次
    def words(self, raw):
        pkg = self.pkg
        if pkg.key_re is None or self.mute:
            return esc(raw, quote=False)
        sec = self.open[-1]["id"] if self.open else self.doc.id
        if raw.strip():
            pkg.sections.add(sec)
        mine = {h["id"] for h in self.open} | {self.doc.id}
        out, pos, at = [], 0, 0
        while True:
            m = pkg.key_re.search(raw, at)
            if not m:
                break
            a, b = m.span()
            if not whole_word(raw, a, b):
                at = a + 1
                continue
            at = b
            to = pkg.keys.get(m.group(0).lower())
            if to is None or to["id"] in mine or (sec, to["id"]) in pkg.linked:
                continue
            pkg.linked.add((sec, to["id"]))
            pkg.links.append({"to": to, "key": m.group(0).lower(), "sec": sec})
            out.append(esc(raw[pos:a], quote=False))
            out.append('<a href="#%s">%s</a>' % (to["id"], esc(m.group(0), quote=False)))
            pos = b
        out.append(esc(raw[pos:], quote=False))
        return "".join(out)

    # ---- 取纯文字 ----
    def plain(self, tokens):
        out = []
        for t in tokens or []:
            kind = t["type"]
            if kind == "inline_html" and re.fullmatch(r"(?i)<br\s*/?>", t.get("raw", "").strip()):
                out.append(" ")
            elif kind in ("text", "codespan", "inline_html", "block_code", "block_html"):
                out.append(t.get("raw", ""))
            elif kind in ("inline_math", "block_math"):
                out.append("$" + t.get("raw", "") + "$")
            elif kind in ("linebreak", "softbreak"):
                out.append(" ")
            else:
                out.append(self.plain(t.get("children")))
                if kind in ("paragraph", "block_text", "list_item", "table_cell", "heading"):
                    out.append(" ")
        return "".join(out)

    # ---- 行内 ----
    def inline(self, tokens):
        out, tokens, i = [], tokens or [], 0
        while i < len(tokens):
            t = tokens[i]
            kind = t["type"]
            i += 1
            if kind == "text":
                raw = t["raw"]
                while i < len(tokens) and tokens[i]["type"] == "text":     # 挨着的几段字接起来，再认关键词
                    raw += tokens[i]["raw"]
                    i += 1
                out.append(self.words(raw))
            elif kind == "codespan":
                out.append("<code>" + esc(t["raw"], quote=False) + "</code>")
            elif kind == "emphasis":
                out.append("<em>" + self.inline(t["children"]) + "</em>")
            elif kind == "strong":
                out.append("<strong>" + self.inline(t["children"]) + "</strong>")
            elif kind == "strikethrough":
                out.append("<del>" + self.inline(t["children"]) + "</del>")
            elif kind == "linebreak":
                out.append("<br>")
            elif kind == "softbreak":
                out.append("\n")
            elif kind == "inline_math":
                out.append(self.math(t["raw"], False))
            elif kind == "link":
                out.append(self.link(t))
            elif kind == "image":
                out.append(self.image(t))
            elif kind == "inline_html":      # 只认换行和图片这两种标签，别的原样当文字
                raw = t["raw"].strip()
                before = tokens[i - 2] if i >= 2 else None       # 包在 <a> 里的图片不动：链接没法照样留下，就整个当文字
                linked = before is not None and before["type"] == "inline_html" and before.get("raw", "").strip().lower().startswith("<a")
                tag = None if linked else IMG_TAG_RE.fullmatch(raw)
                shown = self.html_image(tag.group(1)) if tag else None
                if re.fullmatch(r"(?i)<br\s*/?>", raw):
                    out.append("<br>")
                elif shown is not None:
                    out.append(shown)
                else:
                    out.append(esc(t["raw"], quote=False))
            else:   # 以后解析程序多出来的种类：把里面的字留下
                out.append(self.inline(t.get("children")) if "children" in t else esc(t.get("raw", ""), quote=False))
        return "".join(out)

    def math(self, raw, block):
        source = ("$$" + raw.strip() + "$$") if block else ("$" + raw + "$")
        out, why = render_tex(raw.strip(), block)
        self.pkg.formulas.append({"doc": self.doc.file, "head": self.here(), "source": source, "ok": out is not None, "why": why})
        if out is None:
            return ('<pre class="tex-raw"><code>%s</code></pre>' if block else '<code class="tex-raw">%s</code>') % esc(source, quote=False)
        tag = "div" if block else "span"
        return '<%s class="tex%s" data-tex="%s">%s</%s>' % (tag, " tex-block" if block else "", esc(source), out, tag)

    def link(self, t):
        self.mute += 1
        url, text = t["attrs"]["url"], self.inline(t["children"])
        self.mute -= 1
        if re.match(r"(?i)^(https?:|mailto:)", url):
            return '<a href="%s">%s</a>' % (esc(url), text)
        path, _, frag = unquote(url).partition("#")
        target = self.pkg.by_file.get(os.path.normpath(path).replace("\\", "/")) if path else None
        if target:
            for h in target.heads:
                if frag and squash(h["title"]) == squash(frag):
                    return '<a href="#%s">%s</a>' % (h["id"], text)
            return '<a href="#%s">%s</a>' % (target.id, text)
        self.pkg.dead_links.append({"doc": self.doc.file, "head": self.here(), "url": url})
        return text

    def image(self, t):
        return self.picture(t["attrs"]["url"], self.plain(t["children"]), t["attrs"].get("title"))

    def html_image(self, attrs):
        """原文里用 HTML 写的图片标签（<img src=… alt=…>）。只取地址、说明、标题和宽高，别的属性不要。"""
        got = img_attrs(attrs)
        if got is None:
            return None
        return self.picture(got["src"], got["alt"], got["title"], got["size"])

    def html_images(self, raw):
        """一整块 HTML 里只有图片（可以包在 p、div 这类标签里）时，把图片显示出来。夹着别的内容、或者包在链接里，就不动它。"""
        tags = [img_attrs(a) for a in IMG_TAG_RE.findall(raw)]
        if not tags or None in tags or IMG_WRAP_RE.sub("", IMG_TAG_RE.sub("", raw)).strip():
            return None
        return "<p>" + " ".join(self.picture(g["src"], g["alt"], g["title"], g["size"]) for g in tags) + "</p>"

    def picture(self, url, alt, title, size=""):
        """一张图。网上的保留地址；文档包里的先记下来，写出页面时再放进去。"""
        more = (' title="%s"' % esc(title) if title else "") + size
        if re.match(r"(?i)^https?:", url):     # 原文引用的就是网上的图：保留地址，页面联网时才看得到
            self.pkg.remote_images.append({"doc": self.doc.file, "head": self.here(), "alt": alt, "url": url})
            return '<img src="%s" alt="%s"%s>' % (esc(url), esc(alt), more)
        if re.match(r"(?i)^data:", url):
            self.problems.error(self.where(), "图片要放在文档包的 images 文件夹里，不能把图片的内容直接写在文档里")
            return ""
        rel = os.path.normpath(unquote(url)).replace("\\", "/")
        full = os.path.join(self.pkg.root, rel)
        ext = os.path.splitext(rel)[1].lower()
        if rel.startswith("../") or os.path.isabs(rel):
            self.problems.error(self.where(), "图片必须在文档包里面：" + url)
            return ""
        if not os.path.isfile(full):
            self.problems.error(self.where(), "找不到图片 " + url)
            return ""
        if ext not in IMAGE_TYPES:
            self.problems.error(self.where(), "浏览器显示不了这种图片（%s），请转成 PNG：%s" % (ext or "没有扩展名", url))
            return ""
        self.pkg.images.setdefault(rel, full)
        return '<img src="%s" alt="%s"%s>' % ("\0IMG:" + rel + "\0", esc(alt), more)

    # ---- 块 ----
    def blocks(self, tokens, top=False):
        out = []
        for t in tokens or []:
            kind = t["type"]
            if kind == "blank_line":
                continue
            if kind == "heading" and top:
                out.append(self.heading(t))
                continue
            if top:
                text = self.plain([t])
                for h in self.open:
                    h["body"] += text + " "
                self.doc.body += text + " "
            if kind == "heading":     # 引用、列表里面的标题不进目录，按粗体的一段显示
                out.append("<p><strong>" + self.inline(t["children"]) + "</strong></p>")
            elif kind == "paragraph":
                before = len(self.pkg.links)
                out.append("<p>" + self.inline(t["children"]) + "</p>")
                self.pkg.paras += 1
                self.pkg.paras_linked += len(self.pkg.links) > before
            elif kind == "block_text":
                out.append(self.inline(t["children"]))
            elif kind == "block_quote":
                out.append("<blockquote>\n" + self.blocks(t["children"]) + "\n</blockquote>")
            elif kind == "list":
                tag = "ol" if t["attrs"].get("ordered") else "ul"
                start = t["attrs"].get("start")
                out.append("<%s%s>\n%s\n</%s>" % (tag, ' start="%d"' % start if start not in (None, 1) else "", self.blocks(t["children"]), tag))
            elif kind == "list_item":
                out.append("<li>" + self.blocks(t["children"]) + "</li>")
            elif kind == "block_code":
                info = (t.get("attrs") or {}).get("info") or ""
                lang = info.split()[0] if info.strip() else ""
                out.append("<pre><code%s>%s</code></pre>" % (' data-lang="%s"' % esc(lang) if lang else "", esc(t["raw"].rstrip("\n"), quote=False)))
            elif kind == "block_math":
                out.append(self.math(t["raw"], True))
            elif kind == "thematic_break":
                out.append("<hr>")
            elif kind == "table":
                out.append(self.table(t))
            elif kind == "block_html":       # 只有图片的一块显示成图片，别的 HTML 原样当代码显示
                shown = self.html_images(t["raw"])
                out.append(shown if shown is not None else "<pre><code>" + esc(t["raw"].rstrip("\n"), quote=False) + "</code></pre>")
            else:
                out.append("<p>" + (self.inline(t.get("children")) if "children" in t else esc(t.get("raw", ""), quote=False)) + "</p>")
        return "\n".join(out)

    def table(self, t):
        def cell(c):
            tag = "th" if c["attrs"].get("head") else "td"
            align = c["attrs"].get("align")
            self.mute += tag == "th"
            inner = self.inline(c["children"])
            self.mute -= tag == "th"
            return "<%s%s>%s</%s>" % (tag, ' style="text-align:%s"' % align if align else "", inner, tag)

        rows = []
        for part in t["children"]:
            if part["type"] == "table_head":
                rows.append("<thead><tr>" + "".join(cell(c) for c in part["children"]) + "</tr></thead>")
            else:
                rows.append("<tbody>\n" + "\n".join("<tr>" + "".join(cell(c) for c in r["children"]) + "</tr>" for r in part["children"]) + "\n</tbody>")
        return "<table>\n" + "\n".join(rows) + "\n</table>"

    def heading(self, t):
        h = self.doc.heads[self.doc.seen]
        self.doc.seen += 1
        while self.open and self.open[-1]["level"] >= h["level"]:
            self.open.pop()
        self.open.append(h)
        attrs = ""
        if h["level"] > 1:
            attrs += ' id="%s"' % h["id"]
        if h["nav"]:
            attrs += ' data-nav="%s"' % esc(h["nav"])
        self.mute += 1
        inner = self.inline(t["children"])
        self.mute -= 1
        return "<h%d%s>%s</h%d>" % (h["level"], attrs, inner, h["level"])


# ---------- 用 HTML 写的图片 ----------
IMG_TAG_RE = re.compile(r"<img\b([^>]*?)/?>", re.IGNORECASE)
IMG_ATTR_RE = re.compile(r"""([A-Za-z_:][-\w:.]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""")
IMG_WRAP_RE = re.compile(r"</?(?:p|div|center|figure|picture|span)\b[^>]*>|<br\s*/?>", re.IGNORECASE)
IMG_SIZE_RE = re.compile(r"\d{1,5}(?:px|%)?")


def img_attrs(text):
    """从 <img …> 里取出要用的几样：地址、说明、标题、宽高。没有地址时返回 None。"""
    got = {}
    for m in IMG_ATTR_RE.finditer(text):
        value = next(v for v in m.groups()[1:] if v is not None)
        got.setdefault(m.group(1).lower(), html.unescape(value))
    src = got.get("src", "").strip()
    if not src:
        return None
    size = "".join(' %s="%s"' % (k, got[k]) for k in ("width", "height") if IMG_SIZE_RE.fullmatch(got.get(k, "")))
    return {"src": src, "alt": got.get("alt", ""), "title": got.get("title") or None, "size": size}


def whole_word(text, a, b):
    """text[a:b] 是不是一个完整的词。英文和数字夹在更长的词里不算，用 . 或 - 连着的复合词也不拆。"""
    def word(i):
        return 0 <= i < len(text) and (text[i].isascii() and (text[i].isalnum() or text[i] == "_"))

    def joint(i):
        return 0 <= i < len(text) and text[i] in ".-"

    if word(a) and (word(a - 1) or (joint(a - 1) and word(a - 2))):
        return False
    if word(b - 1) and (word(b) or (joint(b) and word(b + 1))):
        return False
    return True


# ---------- 文档包 ----------
class Package:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.title, self.lang, self.docs, self.by_file = "", "", [], {}
        self.images, self.formulas, self.dead_links, self.remote_images = {}, [], [], []
        self.compared, self.not_compared = [], []
        self.keys, self.key_re = {}, None       # 合格的关键词 → 它的标题；认关键词用的式子，没有时不加跳转
        self.links, self.linked, self.sections = [], set(), set()
        self.paras, self.paras_linked, self.link_max = 0, 0, 0
        self.long_titles = []                   # 超长而没写短标题的标题，目录里会换行


def read_text(path):
    with open(path, "rb") as f:
        data = f.read()
    return data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def load(root, problems):
    pkg = Package(root)
    site = os.path.join(pkg.root, "site.json")
    if not os.path.isdir(pkg.root):
        problems.error("", "找不到文档包 " + root)
        return pkg
    if not os.path.isfile(site):
        problems.error("site.json", "文档包里没有这个文件")
        return pkg
    try:
        info = json.loads(read_text(site))
    except (ValueError, UnicodeDecodeError) as e:
        problems.error("site.json", "读不了：" + str(e))
        return pkg
    if not isinstance(info, dict):
        problems.error("site.json", "最外层应该是一对花括号")
        return pkg
    pkg.title = info.get("title") if isinstance(info.get("title"), str) else ""
    pkg.lang = info.get("lang") if isinstance(info.get("lang"), str) else ""
    if not pkg.title.strip():
        problems.error("site.json", "title（网站的名字）没有写")
    if pkg.lang not in LANGS:
        problems.error("site.json", "lang（界面语言）要写 zh-CN、ja 或 en，现在是 " + json.dumps(info.get("lang"), ensure_ascii=False))
    docs = info.get("docs")
    if not isinstance(docs, list) or not docs:
        problems.error("site.json", "docs（文档的先后）要是一个不空的列表")
        return pkg
    for i, item in enumerate(docs, 1):
        file = item if isinstance(item, str) else item.get("file") if isinstance(item, dict) else None
        source = item.get("source") if isinstance(item, dict) else None
        if not isinstance(file, str) or not file.strip():
            problems.error("site.json", "docs 的第 %d 项没有写文件名" % i)
            continue
        rel = os.path.normpath(file).replace("\\", "/")
        if rel in pkg.by_file:
            problems.error("site.json", "docs 里 %s 写了两次" % file)
            continue
        doc = Doc(pkg, len(pkg.docs) + 1, rel, source if isinstance(source, str) and source.strip() else None)
        pkg.docs.append(doc)
        pkg.by_file[rel] = doc
    return pkg


def parse(pkg, problems):
    """读每份文档，取出标注，解析结构，检查标题。"""
    md = mistune.create_markdown(renderer="ast", plugins=["table", "strikethrough", math_plugin])
    for doc in pkg.docs:
        path = os.path.join(pkg.root, doc.file)
        doc.tokens, doc.marks, doc.heads, doc.seen, doc.count, doc.body = [], [], [], 0, 0, ""
        if not os.path.isfile(path):
            problems.error(doc.file, "文档包里没有这个文件")
            continue
        try:
            doc.raw = read_text(path)
        except UnicodeDecodeError:
            problems.error(doc.file, "不是 UTF-8 编码")
            continue
        clean, doc.marks = split_marks(doc.raw)
        doc.tokens = md(clean)


def collect(pkg, problems):
    """把每份文档顶层的标题排成清单：级别、文字、标注、编号、上一级是谁。文档之间互相引用时要用。"""
    for doc in pkg.docs:
        r = doc.renderer = Renderer(pkg, doc, problems)
        tops = [t for t in doc.tokens if t["type"] == "heading"]
        ok = len(tops) == len(doc.marks) and all(
            t.get("style") == "atx" and t["attrs"]["level"] == m["level"] for t, m in zip(tops, doc.marks))
        if not ok:
            problems.error(doc.file, "标题认不准。标题请都写成单独一行、以 # 开头的样子，不要写在列表或引用里面")
        doc.heads, stack = [], []
        for n, t in enumerate(tops):
            level = t["attrs"]["level"]
            mark = doc.marks[n] if ok else {"line": 0, "key": [], "nav": None, "made": False}
            h = {"level": level, "title": squash(r.plain(t["children"])), "key": mark["key"], "nav": mark["nav"],
                 "made": mark["made"], "line": mark["line"], "body": "", "doc": doc}
            while stack and stack[-1]["level"] >= level:
                stack.pop()
            h["parent"] = stack[-1] if stack else None
            stack.append(h)
            if level == 1:
                h["id"] = doc.id
            else:
                doc.count += 1
                h["id"] = "%s-%d" % (doc.id, doc.count)
            doc.heads.append(h)


def render(pkg, problems, jumps=False):
    """把每份文档写成网页代码。要写两遍：第一遍算出每个标题管的正文，好检查关键词；
    关键词都合格以后再写第二遍（jumps），把正文里的关键词变成跳转。"""
    pkg.formulas, pkg.dead_links, pkg.remote_images = [], [], []
    pkg.links, pkg.linked, pkg.sections, pkg.paras, pkg.paras_linked = [], set(), set(), 0, 0
    pkg.key_re = None
    if jumps and pkg.keys:
        pkg.key_re = re.compile("|".join(re.escape(k) for k in sorted(pkg.keys, key=len, reverse=True)), re.IGNORECASE)
    for doc in pkg.docs:
        doc.seen, doc.body, doc.renderer.open, doc.renderer.mute = 0, "", [], 0
        for h in doc.heads:
            h["body"] = ""
        doc.html = doc.renderer.blocks(doc.tokens, top=True)


def check_structure(pkg, problems):
    """标题的规矩：开头一个大标题，只有一个；小标题不跳级；关键词和短标题合规。"""
    keys = {}
    for doc in pkg.docs:
        if not doc.tokens:
            continue
        heads = doc.heads
        first = next((t for t in doc.tokens if t["type"] != "blank_line"), None)
        if not heads or first is None or first["type"] != "heading" or heads[0]["level"] != 1:
            problems.error(doc.file, "开头要是一个一级标题（# 文档的名字）")
        if sum(1 for h in heads if h["level"] == 1) > 1:
            problems.error(doc.file, "一级标题只能有一个。一份文档一个文件，有几个就拆成几个文件")
        last = 0
        for h in heads:
            where = "%s 第 %d 行「%s」" % (doc.file, h["line"], h["title"])
            if last and h["level"] > last + 1:
                problems.error(where, "标题跳级了：上一个是 %d 级，这一个是 %d 级" % (last, h["level"]))
            last = h["level"]
            if not h["title"]:
                problems.error(where, "标题是空的")
            limit = "最多 %d 个汉字，英文 %d 个字母" % (NAV_MAX, NAV_MAX * 2)
            long = width(h["title"]) > NAV_LONG
            nav, number = h["nav"], number_of(h["title"])
            if h["made"] and width(h["title"]) > NAV_MAX:
                problems.error(where, "这个标题是后来起的，直接起短一些（%s）" % limit)
            elif nav is None:
                if long:
                    pkg.long_titles.append(h)
            elif not long:
                problems.error(where, "这个标题不算长（超过 %d 个汉字、英文 %d 个字母才算），不用写 nav，把它去掉。目录里写不下时会自己换行" % (
                    NAV_LONG, NAV_LONG * 2))
            elif not nav[len(number):].strip() if nav.startswith(number) else not nav.strip():
                problems.error(where, "短标题是空的" if not nav.strip() else "短标题「%s」只剩编号了" % nav)
            elif width(nav) > NAV_MAX:
                problems.error(where, "短标题「%s」还是太长（%s）。再删一些；删不出合适的就不写 nav" % (nav, limit))
            elif number and number_of(nav) != number:
                problems.error(where, "短标题「%s」丢了原标题开头的编号「%s」" % (nav, number))
            elif not cut_from(nav, h["title"]):
                problems.error(where, "短标题「%s」里有原标题没有的字。短标题只能从原标题里删字得来：不翻译，不换词，英文单词不拆开" % nav)
            section = (doc.body if h["level"] == 1 else h["body"]).lower()
            for k in h["key"]:
                low = k.lower()
                if len(k) < KEY_MIN:
                    problems.error(where, "关键词「%s」太短，至少 %d 个字符" % (k, KEY_MIN))
                elif low not in h["title"].lower():
                    problems.error(where, "关键词「%s」不是这个标题里的字" % k)
                elif h["made"] and low not in section:
                    problems.error(where, "这个标题是后来起的，关键词「%s」在这一节的原文里没有出现过" % k)
                elif low in keys and keys[low] is not h:
                    other = keys[low]
                    problems.error(where, "关键词「%s」和 %s 第 %d 行「%s」重复了。一个词只能写在一个标题上" % (
                        k, other["doc"].file, other["line"], other["title"]))
                else:
                    keys[low] = h
    pkg.keys = keys


def check_links(pkg, problems):
    """一个标题收到的跳转太多，说明它的关键词在这套文档里到处都是。超过上限就报错，并列出是哪些词带来的。"""
    pkg.link_max = max(LINK_MIN, len(pkg.sections) // LINK_SHARE)
    per = {}
    for link in pkg.links:
        got = per.setdefault(link["to"]["id"], {"head": link["to"], "count": 0, "by": {}})
        got["count"] += 1
        got["by"][link["key"]] = got["by"].get(link["key"], 0) + 1
    pkg.link_top = max((g["count"] for g in per.values()), default=0)
    pkg.link_targets = len(per)
    for got in sorted(per.values(), key=lambda g: -g["count"]):
        if got["count"] > pkg.link_max:
            h = got["head"]
            spelled = {k.lower(): k for k in h["key"]}
            words = "、".join("「%s」%d 个" % (spelled.get(k, k), n) for k, n in sorted(got["by"].items(), key=lambda kv: -kv[1]))
            problems.error("%s 第 %d 行「%s」" % (h["doc"].file, h["line"], h["title"]),
                           "有 %d 个小节会跳到这个标题，超过上限 %d 个。这些跳转来自关键词：%s。去掉其中到处都出现的词" % (
                               got["count"], pkg.link_max, words))


# ---------- 和原文核对 ----------
def essence(text, package_side):
    """把文字化简到只剩「字和先后」：去掉标注、后起的标题、标题的 # 号、空白，图片和链接的地址不比。"""
    if package_side:
        clean, heads = split_marks(text)
        lines = clean.split("\n")
        for h in heads:
            if h["made"]:
                lines[h["line"] - 1] = ""
        text = "\n".join(lines)
    out, fence = [], None
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        m = FENCE_RE.match(line)
        if fence:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not line[m.end():].strip():
                fence = None
            out.append(line)
            continue
        if m:
            fence = m.group(1)
            out.append(line)
            continue
        if re.match(r"^ {0,3}(=+|-+)[ \t]*$", line):      # 另一种标题写法的下划线，和分隔线
            continue
        line = re.sub(r"^ {0,3}#{1,6}[ \t]+", "", line)    # 标题的 # 号
        line = re.sub(r"[ \t]+#+[ \t]*$", "", line)
        out.append(line)
    text = "\n".join(out)
    text = re.sub(r"(!?\[[^\]]*\])\([^)]*\)", r"\1()", text)          # 图片和链接的地址
    text = re.sub(r"""(?i)(<img\b[^>]*?\bsrc\s*=\s*)("[^"]*"|'[^']*'|[^\s>]+)""", r'\1""', text)   # 用 HTML 写的图片的地址
    text = text.replace("\\(", "$").replace("\\)", "$").replace("\\[", "$$").replace("\\]", "$$").replace("\\$", "$")
    return re.sub(r"\s+", "", text)


def check_sources(pkg, problems):
    """site.json 里给文档写了 source 的，拿它和原文逐字比。几份文档出自同一个原文时，按先后接起来比。"""
    groups = {}
    for doc in pkg.docs:
        if doc.source:
            groups.setdefault(doc.source, []).append(doc)
        else:
            pkg.not_compared.append((doc.file, "site.json 里没有写它的原文"))
    for source, docs in groups.items():
        path = source if os.path.isabs(source) else os.path.join(pkg.root, source)
        names = "、".join(d.file for d in docs)
        if os.path.splitext(path)[1].lower() not in TEXT_SOURCES:
            pkg.not_compared += [(d.file, "原文不是文本文件，没法逐字比：" + source) for d in docs]
            continue
        if not os.path.isfile(path):
            pkg.not_compared += [(d.file, "找不到原文 " + source) for d in docs]
            continue
        try:
            a = essence(read_text(path), False)
        except UnicodeDecodeError:
            pkg.not_compared += [(d.file, "原文不是 UTF-8 编码：" + source) for d in docs]
            continue
        b = "".join(essence(d.raw, True) for d in docs)
        if a == b:
            pkg.compared.append((names, source))
            continue
        i = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        problems.error(names, "和原文 %s 对不上。从这里开始不一样——原文：「%s」 文档包：「%s」。原文的字不能改、不能漏、不能调先后" % (
            source, a[max(0, i - 12):i + 28], b[max(0, i - 12):i + 28]))


# ---------- 写出页面 ----------
def write(pkg, out_dir, images_mode, force, problems):
    out_file = os.path.join(out_dir, "index.html")
    if os.path.exists(out_file) and not force:
        problems.error("", "已经有 %s 了。要覆盖请加 --force" % out_file)
        return None
    if not os.path.isfile(SHELL):
        problems.error("", "找不到模板 " + SHELL)
        return None
    shell = read_text(SHELL)
    for name, times in (("{{语言}}", 1), ("{{网站标题}}", 2), ("{{正文}}", 1)):
        if shell.count(name) != times:
            problems.error("", "模板里的 %s 应该出现 %d 次" % (name, times))
            return None
    total = sum(os.path.getsize(p) for p in pkg.images.values())
    embed = images_mode == "embed" or (images_mode == "auto" and total <= EMBED_MAX)
    body = "\n".join('<article id="%s">\n%s\n</article>' % (d.id, d.html) for d in pkg.docs)

    def place(m):
        rel = m.group(1)
        if embed:
            with open(pkg.images[rel], "rb") as f:
                data = base64.b64encode(f.read()).decode("ascii")
            return "data:%s;base64,%s" % (IMAGE_TYPES[os.path.splitext(rel)[1].lower()], data)
        return esc(rel)

    body = re.sub("\0IMG:(.*?)\0", place, body)
    page = shell.replace("{{语言}}", esc(pkg.lang)).replace("{{网站标题}}", esc(pkg.title, quote=False)).replace("{{正文}}", body)
    os.makedirs(out_dir, exist_ok=True)
    if not embed:
        for rel, full in pkg.images.items():
            dst = os.path.join(out_dir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(full, dst)
    with open(out_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    return out_file, embed, total


def main():
    ap = argparse.ArgumentParser(description="检查文档包，并生成网页")
    ap.add_argument("package", help="文档包文件夹")
    ap.add_argument("-o", "--out", help="输出文件夹，默认是文档包旁边的 site")
    ap.add_argument("--force", action="store_true", help="输出文件夹里已经有 index.html 时覆盖")
    ap.add_argument("--images", choices=("auto", "embed", "folder"), default="auto",
                    help="图片放进网页文件里（embed）还是放在旁边的文件夹（folder）。auto：加起来不超过 15 MB 就放进去")
    ap.add_argument("--check", action="store_true", help="只检查，不生成页面")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    problems = Problems()
    pkg = load(args.package, problems)
    out_dir = args.out or os.path.join(os.path.dirname(pkg.root), "site")
    if not problems.errors:
        parse(pkg, problems)
    if not problems.errors:
        collect(pkg, problems)
    if not problems.errors:
        render(pkg, problems)                 # 第一遍：算出每个标题管的正文
        check_structure(pkg, problems)
        check_sources(pkg, problems)
    if not problems.errors and pkg.keys:
        render(pkg, problems, jumps=True)     # 第二遍：把正文里的关键词变成跳转
        check_links(pkg, problems)
    result = None
    if not problems.errors and not args.check:
        result = write(pkg, out_dir, args.images, args.force, problems)

    print("文档包：" + pkg.root)
    if problems.errors:
        for e in problems.errors:
            print("错误：" + e)
        print("没有生成页面。共 %d 处错误。" % len(problems.errors))
        old = os.path.join(out_dir, "index.html")
        if not args.check and os.path.exists(old):
            print("%s 是以前生成的，不是这一次的。" % old)
        return 1
    heads = [h for d in pkg.docs for h in d.heads]
    done = [f for f in pkg.formulas if f["ok"]]
    print("文档 %d 份，标题 %d 个（后来起的 %d 个），关键词 %d 个，放进包里的图片 %d 张，公式 %d 个（排好版 %d 个，保留原码 %d 个）" % (
        len(pkg.docs), len(heads), sum(1 for h in heads if h["made"]), sum(len(h["key"]) for h in heads),
        len(pkg.images), len(pkg.formulas), len(done), len(pkg.formulas) - len(done)))
    for names, source in pkg.compared:
        print("和原文一致：%s ← %s" % (names, source))
    for file, why in pkg.not_compared:
        print("没有和原文比：%s（%s）" % (file, why))
    if pkg.links:
        print("跳转：%d 处，指向 %d 个标题；%d 段里有 %d 段带跳转；一个标题最多收到 %d 个小节的跳转，上限 %d 个（有正文的小节 %d 个）" % (
            len(pkg.links), pkg.link_targets, pkg.paras, pkg.paras_linked, pkg.link_top, pkg.link_max, len(pkg.sections)))
    for h in pkg.long_titles:
        print("没写短标题、目录拉到最宽也要换行的标题：%s「%s」" % (h["doc"].file, h["title"]))
    if result:
        out_file, embed, total = result
        print("图片：%s" % ("没有" if not pkg.images else "放进了网页文件里" if embed else "放在页面旁边的 images 文件夹里（加起来 %.1f MB）" % (total / 1048576)))
        print("页面：%s（%.0f KB）" % (out_file, os.path.getsize(out_file) / 1024))
    else:
        print("检查通过。")
    # 下面这几种是做出来了、但和原文不完全一样的地方。交付时要原样告诉用户。
    for r in pkg.remote_images:
        print("未完成：%s「%s」里的图%s引用的是网上的地址，离线时看不到（%s）。" % (
            r["doc"], r["head"], "「%s」" % brief(r["alt"]) if r["alt"].strip() else "", r["url"]))
    for f in pkg.formulas:
        if not f["ok"]:
            print("未完成：%s「%s」里的公式 %s 没有排版，显示的是原来的代码（%s）。" % (f["doc"], f["head"], brief(f["source"], 60), f["why"]))
    for d in pkg.dead_links:
        print("未完成：%s「%s」里指向 %s 的链接在页面上打不开，只留了字。" % (d["doc"], d["head"], d["url"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
