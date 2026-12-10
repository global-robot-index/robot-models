#!/usr/bin/env python3
"""Render a maker permission request as a short, scannable HTML email or GitHub-issue markdown.

One JSON spec per maker (see docs/requests/2026-12-08/v2/*.json) gives both outputs with the same structure:
greeting, one sentence on who we are, a "What we'd like to show" block, a bold "One question" block with 2-3
answer options, a forward line and a signature. Nothing is sent from here.

Every globalrobotindex.com link gets UTM parameters (utm_source=outreach, utm_medium=email for emails,
utm_medium=github-issue for issues, utm_campaign, utm_content=<slug>). Links to other hosts, including
github.com/global-robot-index, stay unchanged.

  python3 ops/outreach_email.py SPEC.json [SPEC.json ...] --out-dir DIR
      email specs -> DIR/<slug>.html     issue specs -> DIR/<slug>.issue-body.md and DIR/<slug>.issue.md
      prints the send command of each (ghl_mail.py --dry first, then without --dry)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shlex
import sys
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

CAMPAIGN = '3d-permission-2026-12'
SOURCE = 'outreach'
MEDIUM = {'email': 'email', 'github_issue': 'github-issue'}
GRI_HOSTS = {'globalrobotindex.com', 'www.globalrobotindex.com'}
SITE = 'https://globalrobotindex.com'
GHL_MAIL = '/Users/julieng/Projects/GRI/data/pipeline/ghl_mail.py'
LIBRARY = 'https://github.com/global-robot-index/robot-models'
URL_RE = re.compile(r'https?://[^\s<>"`]+')

STRINGS = {
    'en': {
        'who': 'Global Robot Index is an independent robot directory: where the licence allows it, we publish a maker\'s own '
               'model as a free 3D model in the browser, credited to {maker} and the original licence, in our {library}. '
               'This is not a request for endorsement.',
        'library': 'open library',
        'show': "What we'd like to show",
        'product': 'Product',
        'source': 'Source',
        'context': 'Context',
        'colon': ':',
        'question': 'One question',
        'also': 'Also',
        'forward': 'If someone else handles this, please forward it to them.',
        'unsubscribe': 'If you would rather not hear from us again, reply STOP and we will not write again.',
        'thanks': 'Thank you,',
        'greeting': 'Hello {maker} team,',
    },
    'zh': {
        'who': 'Global Robot Index 是独立机器人目录：在许可允许的前提下，我们会把厂商自己的模型转换为可在浏览器中查看的免费 3D 模型，'
               '注明 {maker} 的署名和原始许可证，公开发布于{library}。我们并非请求任何背书。',
        'library': '开放库',
        'show': '我们想展示的内容',
        'product': '产品',
        'source': '来源',
        'context': '背景',
        'colon': '：',
        'question': '一个问题',
        'also': '补充',
        'forward': '如有其他同事负责此事，请转发给他们。',
        'unsubscribe': '如果您不希望再收到我们的邮件，请回复 STOP（reply STOP），我们不会再联系您。',
        'thanks': '谢谢！',
        'greeting': '您好，{maker}团队：',
    },
}


# --- UTM ----------------------------------------------------------------------------------------

def utm_url(url: str, content: str, medium: str = 'email', campaign: str = CAMPAIGN, source: str = SOURCE) -> str:
    """Append utm_* to a globalrobotindex.com URL (with or without a query string or #fragment); leave other hosts alone.
    Existing utm_* keys are replaced, other query keys are kept in order."""
    parts = urlsplit(url)
    if (parts.hostname or '').lower() not in GRI_HOSTS:
        return url
    keep = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not k.lower().startswith('utm_')]
    utm = [('utm_source', source), ('utm_medium', medium), ('utm_campaign', campaign), ('utm_content', content)]
    query = urlencode(keep + utm, quote_via=quote, safe='')
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment))


def tag_urls(text: str, content: str, medium: str) -> str:
    """UTM every globalrobotindex.com URL found in free text (trailing punctuation stays outside the link)."""
    def one(m: re.Match) -> str:
        url = m.group(0)
        tail = ''
        while url and url[-1] in '.,;:)!?':
            tail = url[-1] + tail
            url = url[:-1]
        return utm_url(url, content, medium) + tail
    return URL_RE.sub(one, text)


# --- spec handling ------------------------------------------------------------------------------

class Doc:
    """Resolved, UTM-tagged content for one language."""

    def __init__(self, spec: dict, lang: str, medium: str):
        s = STRINGS[lang]
        part = spec if lang == 'en' else {**{k: spec.get(k) for k in ('listings', 'source')}, **spec['zh']}
        slug = spec['slug']
        t = lambda x: tag_urls(x, slug, medium)  # noqa: E731
        maker = part.get('maker') or spec['maker']
        self.lang = lang
        self.s = s
        self.slug = slug
        self.medium = medium
        self.greeting = part.get('greeting') or s['greeting'].format(maker=maker)
        self.preface = [t(x) for x in part.get('preface', [])]
        self.skip_who = bool(spec.get('skip_who'))
        self.who = s['who'].format(maker=maker, library='{library}')
        self.library_label = s['library']
        self.product = t(part['product'])
        self.listings = [{'label': l['label'], 'url': utm_url(l['url'], slug, medium)} for l in spec['listings']]
        self.source = [t(x) for x in part.get('source', spec.get('source', []))]
        self.facts = [t(x) for x in part.get('facts', [])]
        self.question = t(part['question'])
        self.options = [t(x) for x in part.get('options', [])]
        self.also = [t(x) for x in part.get('also', [])]
        self.site = utm_url(SITE, slug, medium)
        self.unsubscribe = bool(spec.get('unsubscribe'))


def docs(spec: dict) -> list:
    medium = MEDIUM[spec['channel']]
    out = [Doc(spec, 'en', medium)]
    if spec.get('zh'):
        out.append(Doc(spec, 'zh', medium))
    return out


# --- HTML ---------------------------------------------------------------------------------------

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
P = f'margin:0 0 16px;font:16px/1.6 {FONT};color:#111'
LINK = 'color:#0b57d0;text-decoration:underline'


def inline(text: str) -> str:
    """Escape, then turn `code` into <code> and bare URLs into links."""
    chunks = re.split(r'(`[^`]+`)', text)
    out = []
    for c in chunks:
        if c.startswith('`') and c.endswith('`') and len(c) > 1:
            out.append(f'<code style="font:13px/1.5 {MONO};background:#eceef1;padding:1px 4px;border-radius:3px">{html.escape(c[1:-1])}</code>')
        else:
            def link(m: re.Match) -> str:
                url = m.group(0)
                tail = ''
                while url and url[-1] in '.,;:)!?':
                    tail = url[-1] + tail
                    url = url[:-1]
                return f'<a href="{html.escape(url, quote=True)}" style="{LINK}">{html.escape(url)}</a>{html.escape(tail)}'
            esc, pos = '', 0
            for m in URL_RE.finditer(c):
                esc += html.escape(c[pos:m.start()]) + link(m)
                pos = m.end()
            out.append(esc + html.escape(c[pos:]))
    return ''.join(out)


def _code_line(text: str) -> str:
    return (f'<div style="margin:0 0 8px;padding:8px 10px;background:#fff;border:1px solid #d9dce1;border-radius:4px;'
            f'font:13px/1.5 {MONO};color:#111;word-break:break-all">{html.escape(text.strip("`"))}</div>')


def _bullets(items: list, spacing: int = 6) -> str:
    li = ''.join(f'<li style="margin:0 0 {spacing}px;padding:0">{inline(i)}</li>' for i in items)
    return f'<ul style="margin:0 0 12px;padding:0 0 0 20px;font:16px/1.5 {FONT};color:#111">{li}</ul>'


def _options(items: list) -> str:
    rows = ''.join(f'<div style="margin:0 0 6px;padding:0 0 0 4px">{inline(i)}</div>' for i in items)
    return f'<div style="margin:0 0 12px;font:16px/1.5 {FONT};color:#111">{rows}</div>'


def _html_part(d: Doc, first: bool) -> str:
    s = d.s
    b = []
    b.append(f'<p style="{P}">{inline(d.greeting)}</p>')
    for line in d.preface:
        b.append(f'<p style="{P}">{inline(line)}</p>')
    if not d.skip_who:
        lib = f'<a href="{LIBRARY}" style="{LINK}">{html.escape(d.library_label)}</a>'
        b.append(f'<p style="{P}">{html.escape(d.who).replace("{library}", lib)}</p>')

    # What we'd like to show
    show = [f'<div style="margin:0 0 10px;font:13px/1.4 {FONT};letter-spacing:.04em;text-transform:uppercase;color:#555;font-weight:700">{html.escape(s["show"])}</div>']
    links = ' · '.join(f'<a href="{html.escape(l["url"], quote=True)}" style="{LINK}">{html.escape(l["label"])}</a>' for l in d.listings)
    show.append(f'<p style="margin:0 0 12px;font:16px/1.5 {FONT};color:#111"><b>{inline(d.product)}</b><br>{links}</p>')
    if d.source:
        show.append(f'<div style="margin:0 0 6px;font:13px/1.4 {FONT};color:#555">{html.escape(s["source"])}</div>')
        show.extend(_code_line(x) for x in d.source)
    if d.facts:
        show.append(f'<div style="margin:10px 0 6px;font:13px/1.4 {FONT};color:#555">{html.escape(s["context"])}</div>' + _bullets(d.facts))
    b.append(f'<div style="margin:0 0 24px;padding:16px 18px;background:#f3f4f6;border-left:4px solid #111;border-radius:0 6px 6px 0">{"".join(show)}</div>')

    # One question
    q = [f'<div style="margin:0 0 8px;font:13px/1.4 {FONT};letter-spacing:.04em;text-transform:uppercase;color:#555;font-weight:700">{html.escape(s["question"])}</div>',
         f'<p style="margin:0 0 12px;font:bold 17px/1.5 {FONT};color:#111">{inline(d.question)}</p>']
    if d.options:
        q.append(_options(d.options))
    for a in d.also:
        q.append(f'<p style="margin:0 0 10px;font:15px/1.5 {FONT};color:#333"><b>{html.escape(s["also"])}{s["colon"]}</b> {inline(a)}</p>')
    b.append(f'<div style="margin:0 0 24px">{"".join(q)}</div>')

    b.append(f'<p style="{P}">{html.escape(s["forward"])}</p>')
    if d.unsubscribe:
        b.append(f'<p style="margin:0 0 16px;font:14px/1.5 {FONT};color:#555">{html.escape(s["unsubscribe"])}</p>')
    site = f'<a href="{html.escape(d.site, quote=True)}" style="{LINK}">globalrobotindex.com</a>'
    b.append(f'<p style="margin:0;font:16px/1.6 {FONT};color:#111">{html.escape(s["thanks"])}<br>Julien Gadea<br>Global Robot Index<br>{site}</p>')
    return ''.join(b)


def render_html(spec: dict) -> str:
    ds = docs(spec)
    body = _html_part(ds[0], True)
    for d in ds[1:]:
        body += '<hr style="border:0;border-top:1px solid #d9dce1;margin:32px 0">' + _html_part(d, False)
    return f'<div style="max-width:600px;margin:0 auto;padding:8px 4px;font:16px/1.6 {FONT};color:#111">{body}</div>\n'


# --- Markdown (GitHub issue) --------------------------------------------------------------------

def _md_part(d: Doc) -> str:
    s = d.s
    lines = [d.greeting, '']
    for x in d.preface:
        lines += [x, '']
    if not d.skip_who:
        lines += [d.who.replace('{library}', f'[{d.library_label}]({LIBRARY})'), '']
    lines += [f'### {s["show"]}', '']
    links = ' · '.join(f'[{l["label"]}]({l["url"]})' for l in d.listings)
    lines += [f'**{d.product}**  ', links, '']
    if d.source:
        lines += [f'{s["source"]}{s["colon"]}', '']
        lines += [f'- {x if x.startswith("`") else "`" + x + "`"}' for x in d.source]
        lines += ['']
    if d.facts:
        lines += [f'{s["context"]}{s["colon"]}', ''] + [f'- {x}' for x in d.facts] + ['']
    lines += [f'### {s["question"]}', '', f'**{d.question}**', '']
    lines += [f'- {x}' for x in d.options] + ([''] if d.options else [])
    for a in d.also:
        lines += [f'**{s["also"]}{s["colon"]}** {a}', '']
    lines += [s['forward'], '']
    if d.unsubscribe:
        lines += [s['unsubscribe'], '']
    lines += [f'{s["thanks"]}  ', 'Julien Gadea  ', 'Global Robot Index  ', f'[globalrobotindex.com]({d.site})']
    return '\n'.join(lines)


def render_markdown(spec: dict) -> str:
    ds = docs(spec)
    return '\n\n---\n\n'.join(_md_part(d) for d in ds) + '\n'


# --- commands and CLI ---------------------------------------------------------------------------

def send_command(spec: dict, out_dir: str) -> str:
    slug = spec.get('file', spec['slug'])
    out_dir = str(Path(out_dir).resolve())
    if spec['channel'] == 'email':
        return ('python3 ' + GHL_MAIL + ' --to %s --subject %s --html-file %s/%s.html --company %s --tag gri-3d-permission'
                % (spec['to'], shlex.quote(spec['subject']), out_dir, slug, shlex.quote(spec.get('company', spec['maker']))))
    return 'gh issue create --repo %s --title %s --body-file %s/%s.issue-body.md' % (spec['repo'], shlex.quote(spec['title']), out_dir, slug)


def write(spec: dict, out_dir: Path) -> list:
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = spec.get('file', spec['slug'])
    if spec['channel'] == 'email':
        p = out_dir / f'{slug}.html'
        p.write_text(render_html(spec), encoding='utf-8')
        return [p]
    body = render_markdown(spec)
    a, b = out_dir / f'{slug}.issue-body.md', out_dir / f'{slug}.issue.md'
    a.write_text(body, encoding='utf-8')
    b.write_text(f'TITLE: {spec["title"]}\nREPO: {spec["repo"]}\n\n--- BODY ---\n\n{body}', encoding='utf-8')
    return [a, b]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('specs', nargs='+')
    ap.add_argument('--out-dir', required=True)
    a = ap.parse_args(argv)
    for f in a.specs:
        spec = json.loads(Path(f).read_text(encoding='utf-8'))
        for p in write(spec, Path(a.out_dir)):
            print('wrote', p)
        print('  ' + send_command(spec, a.out_dir))
    return 0


if __name__ == '__main__':
    sys.exit(main())
