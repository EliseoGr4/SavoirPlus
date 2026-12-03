"""Rendu Markdown minimal et sûr pour les réponses de l'assistant (le HTML est toujours échappé)."""
import re

from django.utils.html import escape
from django.utils.safestring import mark_safe


def _inline(text, source_links):
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?!\w)", r"<em>\1</em>", text)

    def cite(match):
        n = int(match.group(1))
        url = source_links.get(n)
        return f'<a class="cite" href="{url}">[{n}]</a>' if url else f"[{n}]"

    return re.sub(r"\[(\d{1,2})\]", cite, text)


def render(text, source_links=None):
    source_links = source_links or {}
    html, para, items, in_code, code, quote = [], [], [], False, [], []

    def flush():
        nonlocal para, items, quote
        if para:
            html.append("<p>" + "<br>".join(_inline(escape(l), source_links) for l in para) + "</p>")
            para = []
        if items:
            tag = "ol" if items[0][0] else "ul"
            html.append(f"<{tag}>" + "".join(f"<li>{_inline(escape(t), source_links)}</li>" for _o, t in items) + f"</{tag}>")
            items = []
        if quote:
            html.append("<blockquote>" + "<br>".join(_inline(escape(l), source_links) for l in quote) + "</blockquote>")
            quote = []

    for line in (text or "").splitlines():
        if line.strip().startswith("```"):
            if in_code:
                html.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
                code, in_code = [], False
            else:
                flush()
                in_code = True
            continue
        if in_code:
            code.append(line)
            continue
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)", stripped)
        bullet = re.match(r"^[-*•]\s+(.*)", stripped)
        number = re.match(r"^\d+[.)]\s+(.*)", stripped)
        if heading:
            flush()
            html.append(f"<h4>{_inline(escape(heading.group(2)), source_links)}</h4>")
        elif stripped.startswith(">"):
            if para or items:
                flush()
            quote.append(stripped.lstrip("> ").strip())
        elif bullet or number:
            if para or quote:
                flush()
            items.append((bool(number), (bullet or number).group(1)))
        else:
            if items or quote:
                flush()
            para.append(stripped)
    if in_code:
        html.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
    flush()
    return mark_safe("".join(html))
