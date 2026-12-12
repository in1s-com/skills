"""Lays a server description out as readable Markdown, without changing a word of it.

A tool's description is one long line, written for an assistant. A person reads it as paragraphs, lists, `code` and
code blocks, so this module only adds structure: `layouts.txt` says where a paragraph, a list item or a code block
starts, and the rules below decide everything else (which words are code, where a plain text is long enough to break).
`render()` then compares the words of its answer with the words it was given and fails when they differ.

layouts.txt has one section for each text. A `# ` line names the texts it lays out (`tool` for a description,
`tool.argument` for an argument's); `# *` holds rules for every text with the phrase. Each rule is a kind and a phrase
that appears exactly once in the text:

    p <phrase>      a paragraph starts at the phrase
    - <phrase>      a list item starts at the phrase
    + <phrase>      another paragraph of the same list item (or of the text) starts at the phrase
    code <phrase>   the bracketed value that starts at the phrase becomes a code block
    keys <phrase>   the object that starts at the phrase becomes a list, one item for each key
    inline <phrase> the whole phrase is code
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUTS = os.path.join(HERE, 'layouts.txt')
KINDS = ('p', '-', '+', 'code', 'keys', 'inline')

# A text without rules of its own is broken into paragraphs past this many characters.
LONG_TEXT = 320
# A bracketed value longer than this is printed as text with its names as code: one long code span cannot be read.
LONG_SPAN = 110
# A code block's member longer than this is opened over several lines.
LONG_MEMBER = 64

OPEN, CLOSE = '{[(', '}])'


def load_layouts(path: str = LAYOUTS) -> tuple[dict, list]:
    """The rules of each text, and the rules of `# *`."""
    layouts, names = {}, []
    with open(path, encoding='utf-8') as lines:
        for number, line in enumerate(lines, 1):
            line = line.rstrip('\n')
            if not line.strip():
                continue
            if line.startswith('# '):
                names = line[2:].split()
                for name in names:
                    assert name not in layouts, f'layouts.txt:{number}: {name} is laid out twice'
                    layouts[name] = []
                continue
            kind, _, phrase = line.partition(' ')
            assert kind in KINDS and phrase and names, f'layouts.txt:{number}: not a rule: {line}'
            for name in names:
                layouts[name].append((kind, phrase))
    return layouts, layouts.pop('*', [])


def outside(text: str):
    """Each character outside quotes as (index, character, bracket depth after it)."""
    depth, quoted = 0, False
    for index, char in enumerate(text):
        if char == '"':
            quoted = not quoted
        elif not quoted:
            depth += (char in OPEN) - (char in CLOSE)
            yield index, char, depth


def closing(text: str, start: int) -> int:
    """The index after the bracket that closes the one at `start`, or -1."""
    return next((start + index + 1 for index, char, depth in outside(text[start:]) if char in CLOSE and depth == 0), -1)


def members(text: str) -> list[str]:
    """The parts of an object or a list. A comma inside a value's explanation splits nothing."""
    parts, start = [], 0
    next_member = re.compile(r',\s*("[\w$<>]+"\??\s*([:,(]|$)|\.\.\.|[{\[])')
    for index, char, depth in outside(text):
        if char == ',' and depth == 0 and next_member.match(text, index):
            parts.append(text[start:index].strip())
            start = index + 1
    return [part for part in [*parts, text[start:].strip()] if part]


def block(text: str, depth: int = 0) -> str:
    """The bracketed value `text` starts with, over several lines. What follows its end stays after it."""
    end = closing(text, 0)
    lines = []
    for part in members(text[1:end - 1]):
        value = re.match(r'("[^"]+"\??:\s*)?([{\[].*)$', part)
        if value and len(part) > LONG_MEMBER and closing(value[2], 0) > 0:
            part = (value[1] or '') + block(value[2], depth + 1)
        elif len(part) > LONG_MEMBER:
            part = part.replace(' | ', '\n' + '  ' * (depth + 2) + '| ')
        lines.append('  ' * (depth + 1) + part)
    return text[0] + '\n' + ',\n'.join(lines) + '\n' + '  ' * depth + text[end - 1:]


# ----------------------------------------------------------------------------------------------------------------
# Inline text
# ----------------------------------------------------------------------------------------------------------------
TOKENS = re.compile(
    r'(?P<liquid>\{\{.*?\}\}|\{%.*?%\})'
    # A name with its value: "to_team": true, "delay_seconds": 0-300
    r'|(?P<pair>"\w+": (?:true|false|null|\d+(?:-\d+)?)\b(?! to\b))'
    r'|(?P<quoted>"[^"]*")'
    # An address: /about, /<language>/<address>, in1s://routes/{id}
    r'|(?P<address>(?<![\w<>/])(?:in1s://|/)[\w<>{}/.:@*\-]*[\w<>}*])'
    # A file or a folder: layout/theme.liquid, assets/
    r'|(?P<file>(?<![\w/])[\w.<>*\-]+(?:/[\w.<>*\-]+)*(?:\.(?:json|liquid|webp|ics|vcf)\b|/(?=[\s,).;:]|$)))'
    # A name: list_forms, form.submitted, conditions.status, templateSuffix
    r'|(?P<name>(?<![\w\-])(?:(?:[a-z0-9]+\.)*[a-z0-9]+(?:_[a-z0-9]+)+(?:\.[a-z0-9_]+)*'
    r'|(?:form|entry|schedule|conditions|capacity|period)\.[a-z][a-z_]+'
    r'|[a-z]+(?:[A-Z][a-z0-9]+)+(?:\.[A-Za-z_]+)*)(?!\w))'
    r'|(?P<bracket>[{\[])'
)
CHOICES = re.compile(r'\b(?:one of|operators): ((?:[a-z][a-z_]*, )+(?:or )?[a-z][a-z_]*)')


def escape(text: str) -> str:
    """Text safe in Markdown: `<` would start an HTML tag, and `*`, `_`, `[` and a backtick their own markup."""
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return re.sub(r'([*_\[\]`|~])', r'\\\1', text)


def code(text: str) -> str:
    return f'`{text}`'


def is_value(quoted: str) -> bool:
    """Whether a quoted text is a name or a value, rather than words quoted as a screen shows them."""
    if re.fullmatch(r'"[A-Z][a-z]+"', quoted) or re.search(r'[A-Za-z]{2,} [A-Za-z(]{2,}', quoted):
        return bool(re.search(r'[{}<>=:*]', quoted))
    return True


def unquoted(quoted: str) -> str:
    """A name or a value without its quotes, unless the quotes are part of what the text says."""
    inner = quoted[1:-1]
    return inner if inner and inner.strip() == inner and '{{' not in inner else quoted


def is_data(bracketed: str) -> bool:
    """Whether a bracketed text is a value to show as code, rather than brackets around an explanation."""
    explanation = re.sub(r'"[^"]*"|<[^<>]*>', '', bracketed)
    return len(bracketed) <= LONG_SPAN and len(re.findall(r'[A-Za-z]{2,}', explanation)) <= 4


class Inline:
    """The inline markup of one text. `link(name)` answers a tool's address or None; a tool is linked once a text."""

    def __init__(self, link, phrases: list[str]):
        self.link = link
        self.phrases = phrases
        self.linked = set()

    def name(self, text: str) -> str:
        target = self.link(text)
        if not target or text in self.linked:
            return code(text)
        self.linked.add(text)
        return f'[{code(text)}]({target})'

    def render(self, text: str) -> str:
        for phrase in self.phrases:
            if phrase in text:
                before, after = text.split(phrase, 1)
                return self.render(before) + code(phrase) + self.render(after)
        choice = CHOICES.search(text)
        if choice:
            values = re.sub(r'\b(?!or\b)[a-z][a-z_]*', lambda match: code(match[0]), choice[1])
            return self.render(text[:choice.start(1)]) + values + self.render(text[choice.end(1):])

        out, position = [], 0
        while found := TOKENS.search(text, position):
            out.append(escape(text[position:found.start()]))
            token, position = found[0], found.end()
            if found.lastgroup == 'bracket':
                end = closing(text, found.start())
                if end < 0 or not is_data(text[found.start():end]):
                    out.append(escape(token))
                    continue
                token, position = text[found.start():end], end
            if found.lastgroup == 'name':
                out.append(self.name(token))
            elif found.lastgroup == 'quoted':
                out.append(self.name(unquoted(token)) if is_value(token) else escape(token))
            else:
                out.append(code(token))
        return ''.join(out) + escape(text[position:])


# ----------------------------------------------------------------------------------------------------------------
# Structure
# ----------------------------------------------------------------------------------------------------------------
def sentences(text: str) -> list[str]:
    """The sentences of a text. A full stop inside brackets or quotes ends nothing."""
    parts, start = [], 0
    for index, char, depth in outside(text):
        if char == '.' and depth == 0 and re.match(r'\. (?=["A-Z])', text[index:]):
            parts.append(text[start:index + 1])
            start = index + 2
    return [*parts, text[start:]]


def paragraphs(text: str) -> list[str]:
    """A text as paragraphs: its first sentence on its own, then about three lines each."""
    if len(text) <= LONG_TEXT:
        return [text]
    first, *others = sentences(text)
    parts = [first]
    for sentence in others:
        if len(parts) > 1 and len(parts[-1]) + len(sentence) <= LONG_TEXT:
            parts[-1] += ' ' + sentence
        else:
            parts.append(sentence)
    return parts


def cut(text: str, rules: list, name: str) -> list[tuple]:
    """The pieces of a text as (kind, text), in order. The kinds are `p`, `-`, `+` and `code`."""
    marks = []  # (where the piece before ends, where the next one starts, the next one's kind)
    for kind, phrase in rules:
        assert text.count(phrase) == 1, f'layouts.txt: {name}: the server text no longer holds this once: {phrase}'
        start = text.index(phrase)
        if kind not in ('code', 'keys'):
            marks.append((start, start, kind))
            continue
        end = closing(text, start)
        assert end > 0, f'layouts.txt: {name}: nothing closes the bracket at: {phrase}'
        if kind == 'code':
            marks += [(start, start, 'code'), (end, end, '+')]
            continue
        position = start + 1
        for index, member in enumerate(members(text[start + 1:end - 1])):
            at = text.index(member, position)
            marks.append((at if index else start, at, '-'))
            position = at + len(member)
        marks.append((end - 1, end, 'p'))

    pieces, position, kind = [], 0, 'p'
    for end, start, next_kind in sorted(marks):
        pieces.append((kind, text[position:end]))
        position, kind = start, next_kind
    return [*pieces, (kind, text[position:])]


def without_brackets(text: str) -> str:
    """A text without the round brackets around all of it, or without the half of them it holds."""
    end = closing(text, 0) if text.startswith('(') else 0
    if end < 0:
        text = text[1:]
    elif end and text[end:] in ('', '.'):
        text = text[1:end - 1]
    return text[:-1] if text.endswith(')') and text.count(')') > text.count('(') else text


def long_objects(text: str) -> list[tuple]:
    """A `keys` rule for each object too long to show as one code span."""
    rules, position = [], 0
    while (start := text.find('{"', position)) >= 0:
        end = closing(text, start)
        span = text[start:end]
        if end < 0 or is_data(span) or len(members(span[1:-1])) < 2 or text.count(span) > 1:
            position = start + 1
            continue
        rules.append(('keys', span))
        position = end
    return rules


def tidy(pieces: list[tuple]) -> list[tuple]:
    """Drops the punctuation that only joined the pieces into one line."""
    out = []
    for index, (kind, text) in enumerate(pieces):
        text = text.strip()
        if kind != 'code':
            if kind in ('p', '+'):
                text = re.sub(r'^[.,;:)\]}]+(\s+|$)', '', text)
            if index + 1 < len(pieces):
                text = re.sub(r'\s*[,;]$', '', text)
            if kind != '-':
                text = without_brackets(text)
        if text:
            out.append((kind, text))
    return [(kind, text if kind == 'code' else punctuated(kind, text, out[index - 1:index], out[index + 1:]))
            for index, (kind, text) in enumerate(out)]


def punctuated(kind: str, text: str, previous: list[tuple], following: list[tuple]) -> str:
    """A piece that stands on its own: a capital letter, and a colon before what it introduces or else a full stop. A
    piece after a code block carries its sentence on, so it keeps its small letter."""
    if kind != '-' and not (previous and previous[0][0] == 'code') and re.match(r'(?!null\b)[a-z]+[ ,:]', text):
        text = text[0].upper() + text[1:]
    if following and (following[0][0] == 'code' or kind == 'p' and following[0][0] == '-'):
        return text if text.endswith((':', '.')) else text + ':'
    if kind == '-' and following and following[0][0] == '-' or text.endswith(('.', ':', '!', '?')):
        return text
    return text + '.'


def words(text: str) -> list[str]:
    return re.findall(r'[^\W_]+', text.lower())


def visible(markdown: str) -> str:
    """The text a reader sees: no fence lines, no link targets, entities read back."""
    markdown = re.sub(r'^\s*```.*$', '', markdown, flags=re.M)
    markdown = re.sub(r'\]\((?:/docs/|#)[^)]*\)', ']', markdown)
    return markdown.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')


def render(text: str, name: str, layouts: tuple[dict, list], link) -> list[str]:
    """The Markdown lines of the server text `name`."""
    own, shared = layouts
    text = re.sub(r'\s+', ' ', text.strip())
    rules = [*own.get(name, []), *(rule for rule in shared if text.count(rule[1]) == 1)]
    breaks = [rule for rule in rules if rule[0] != 'inline'] or long_objects(text)
    inline = Inline(link, [phrase for kind, phrase in rules if kind == 'inline'])
    pieces = tidy(cut(text, breaks, name)) if breaks else [('p', part) for part in paragraphs(text)]

    out, in_list = [], False
    for kind, piece in pieces:
        if kind == '-':
            if out and not in_list:
                out.append('')
            out.append('- ' + inline.render(piece))
            in_list = True
            continue
        in_list = in_list and kind != 'p'
        if out:
            out.append('')
        lines = ['```json title="Shape"', *block(piece).split('\n'), '```'] if kind == 'code' else [inline.render(piece)]
        out += [('  ' if in_list else '') + line for line in lines]

    before, after = words(text), words(visible('\n'.join(out)))
    if before != after:
        at = next((i for i, pair in enumerate(zip(before, after)) if pair[0] != pair[1]), min(len(before), len(after)))
        raise AssertionError(f'{name}: the layout changed the words near: {" ".join(before[max(0, at - 5):at + 6])}')
    return out
