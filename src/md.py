"""A small Markdown renderer for the post format used on this site.

Supports: ## / ### headings, paragraphs, - and 1. lists, > quotes, | tables |,
**bold**, *italic*, `code`, [links](url), and fenced blocks:

    :::tip Optional title        (also :::warn, :::tldr)
    text, lists...
    :::

    ::dealer Heading text        (a one-line block handled by the caller)
"""
import html, re


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)

    def link(m):
        text, url = m.group(1), m.group(2).replace("&amp;", "&")
        ext = url.startswith("http") and "exoticarag.com" not in url
        rel = ' rel="noopener"' if ext else ""
        return f'<a href="{html.escape(url)}"{rel}>{text}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    return s


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def render(src, blocks=None):
    blocks = blocks or {}
    lines = src.strip("\n").split("\n")
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        st = line.strip()
        if not st:
            i += 1
            continue
        if st.startswith(":::") and len(st) > 3:
            kind, _, title = st[3:].partition(" ")
            j = i + 1
            while j < len(lines) and lines[j].strip() != ":::":
                j += 1
            inner = render("\n".join(lines[i + 1:j]), blocks)
            default = {"tldr": "The short version", "tip": "Tip", "warn": "Watch out"}.get(kind, "")
            head = title or default
            out.append(f'<div class="callout {kind}">' + (f"<p class=\"ch\">{inline(head)}</p>" if head else "") + inner + "</div>")
            i = j + 1
            continue
        if st.startswith("::") and not st.startswith(":::"):
            kind, _, arg = st[2:].partition(" ")
            out.append(blocks[kind](arg))
            i += 1
            continue
        m = re.match(r"(#{2,4})\s+(.*)", st)
        if m:
            n = len(m.group(1))
            text = m.group(2)
            out.append(f'<h{n} id="{slugify(text)}">{inline(text)}</h{n}>')
            i += 1
            continue
        if st.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            t = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody>"
            out.append(f'<div class="tablewrap"><table>{t}</table></div>')
            continue
        if re.match(r"(-|\d+\.)\s", st):
            ordered = st[0].isdigit()
            items = []
            while i < len(lines) and re.match(r"\s*(-|\d+\.)\s", lines[i]):
                items.append(re.sub(r"^\s*(-|\d+\.)\s+", "", lines[i]))
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"\s*(-|\d+\.)\s", lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if st.startswith(">"):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(q))}</p></blockquote>")
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{2,4}\s|:::|::|\||(-|\d+\.)\s|>)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)
