"""Tiny KiCad s-expression reader/writer shared by the library, check and schematic scripts.

Quoted strings are parsed to `Q` (a str subclass) so they are written back with quotes.
Atoms (numbers, keywords like `yes`) stay plain str. Lists are Python lists whose first
item is the node name.
"""
import re


class Q(str):
    """A quoted string."""


_TOKEN = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse(text):
    stack = [[]]
    pos = 0
    text = text.rstrip()
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"parse error at {pos}: {text[pos:pos + 40]!r}")
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            done = stack.pop()
            stack[-1].append(done)
        elif m.group(3) is not None:
            stack[-1].append(Q(m.group(3).replace('\\"', '"').replace("\\\\", "\\")))
        else:
            stack[-1].append(m.group(4))
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("unbalanced s-expression")
    return stack[0][0]


def _atom(x):
    if isinstance(x, Q):
        return '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(x)


def flat(node):
    if isinstance(node, list):
        return "(" + " ".join(flat(c) for c in node) + ")"
    return _atom(node)


def dump(node, indent=0, width=110):
    """Pretty print: lists that fit on one line stay flat, others get one child per line."""
    if not isinstance(node, list):
        return _atom(node)
    one = flat(node)
    if len(one) + indent * 2 <= width and "\n" not in one:
        return one
    head = []
    i = 0
    while i < len(node) and not isinstance(node[i], list):
        head.append(_atom(node[i]))
        i += 1
    pad = "\t" * (indent + 1)
    out = "(" + " ".join(head)
    for c in node[i:]:
        out += "\n" + pad + dump(c, indent + 1, width)
    return out + "\n" + "\t" * indent + ")"


def name(node):
    return node[0] if isinstance(node, list) and node and not isinstance(node[0], list) else None


def children(node, nm):
    return [c for c in node[1:] if isinstance(c, list) and name(c) == nm]


def child(node, nm):
    r = children(node, nm)
    return r[0] if r else None


def prop(node, key):
    """Value of (property "key" "value" ...)."""
    for c in children(node, "property"):
        if c[1] == key:
            return c[2]
    return None


def set_prop(node, key, value):
    for c in children(node, "property"):
        if c[1] == key:
            c[2] = Q(value)
            return
    raise KeyError(key)


def num(x):
    return float(x)


def xy(node, nm="at"):
    c = child(node, nm)
    return (float(c[1]), float(c[2])) if c else None


def strip_uuids(node):
    """Remove uuid/tstamp children recursively (library files do not need them)."""
    if not isinstance(node, list):
        return node
    return [strip_uuids(c) for c in node if not (isinstance(c, list) and name(c) in ("uuid", "tstamp"))]
