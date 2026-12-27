# File to parse HTML file to Python string
# The parser rewrites the HTML into one spelling, so the PDA only needs to know that one

import re
from pathlib import Path

# VOID is the list of elements without a closing tag
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}

# FOREIGN is the list of SVG and MathML elements
FOREIGN = {"svg", "circle", "ellipse", "g", "line", "path", "polygon", "polyline",
           "rect", "text", "defs", "use", "tspan", "stop", "linearGradient",
           "radialGradient", "symbol", "desc", "clipPath", "pattern", "math", "mspace", "mo", "mi", "mn", "mrow"}

# CASED is the list of names that are not all lowercase
CASED = {name.lower(): name for name in FOREIGN | {
    "viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "clipPathUnits",
    "patternUnits", "patternContentUnits", "patternTransform"}}

# RAW is the list of elements whose content is text, not HTML
RAW = {"script", "style", "textarea", "title"}

# HEAD is the list of elements that may appear before </head>
HEAD = {"base", "link", "meta", "noscript", "script", "style", "template", "title"}

# BOOLEAN is the list of attributes that may be written as name, name="" or name="name"
BOOLEAN = {"async", "autofocus", "autoplay", "checked", "controls", "default", "defer",
           "disabled", "formnovalidate", "hidden", "inert", "itemscope", "loop",
           "multiple", "muted", "nomodule", "novalidate", "open", "playsinline",
           "readonly", "required", "reversed", "selected"}

# KEYWORDS is the list of attributes whose values ignore capital letters
KEYWORDS = {"autocapitalize", "autocorrect", "contenteditable", "dir", "draggable",
            "enterkeyhint", "inputmode", "popover", "role", "spellcheck", "translate"}

# TOKEN finds a comment, a doctype or a tag
TOKEN = re.compile(r"""<!--.*?-->|<!doctype\s+html\s*>|</?[A-Za-z](?:"[^"]*"|'[^']*'|[^'"<>])*>""",
                   re.DOTALL | re.IGNORECASE)

# TAG splits a tag into its parts
TAG = re.compile(r"""<(/?)([A-Za-z][^\s/>]*)(.*?)(/?)>""", re.DOTALL)

# ATTRIBUTE splits an attribute into its name and value
ATTRIBUTE = re.compile(r"""(\s*)([^\s"'<>/=]+)(?:\s*=\s*("[^"]*"|'[^']*'|[^\s"'=<>`]+))?""")

# cased writes a name with its standard capital letters
def cased(name):
    return CASED.get(name.lower(), name.lower())

# clean_attribute writes one attribute in the form the PDA knows
def clean_attribute(space, name, value):
    text = (" " if space else "") + cased(name)
    if value is None:
        return text
    if value[0] in "\"'":
        value = value[1:-1]
    if name.lower() in BOOLEAN and value.lower() in ("", name.lower()):
        return text
    if name.lower() in KEYWORDS or name.lower().startswith("aria-") and value.lower() in ("true", "false", "mixed"):
        value = value.lower()
    return text + '="' + value.replace('"', "&quot;") + '"'

# clean_tag returns (kind, name, text) of a tag, broken tags are kept so the PDA rejects them
def clean_tag(tag):
    closing, name, rest, slash = TAG.match(tag).groups()
    name = cased(name)
    rest = rest.rstrip()
    if closing:
        return "end", name, f"</{name}>" if not rest and not slash else "</ >"

    attributes, position = [], 0
    for match in ATTRIBUTE.finditer(rest):
        if match.start() != position:
            return "start", name, tag
        attributes.append(clean_attribute(*match.groups()))
        position = match.end()
    if position != len(rest):
        return "start", name, tag

    opening = "<" + name + "".join(attributes)
    if slash and name in FOREIGN:
        return "start", name, f"{opening}></{name}>"
    return "start", name, opening + ("/>" if slash else ">")

# tokenize splits the file into doctype, tags and text
def tokenize(content):
    tokens, position = [], 0
    while position < len(content):
        match = TOKEN.search(content, position)
        end = match.start() if match else len(content)
        text = "< ".join("".join(part.split()) for part in re.split(r"<\s+", content[position:end]))
        if text:
            tokens.append(("text", "", text))
        if not match:
            break
        tag, position = match.group(), match.end()
        if tag.startswith("<!--"):
            continue
        if tag.startswith("<!"):
            tokens.append(("doctype", "", "<!DOCTYPE html>"))
            continue
        kind, name, text = clean_tag(tag)
        tokens.append((kind, name, text))
        if kind == "start" and name in RAW:
            close = re.compile(rf"</{name}\s*>", re.IGNORECASE).search(content, position)
            end = close.start() if close else len(content)
            if content[position:end].strip():
                tokens.append(("text", "", "x"))
            position = end
    return tokens

# add_omitted_tags adds the html, head and body tags that were left out
def add_omitted_tags(tokens):
    if not tokens or tokens[0][0] != "doctype":
        return tokens
    result, rest = [tokens[0]], tokens[1:]
    written = {(kind, name) for kind, name, _ in tokens}

    def add(kind, name):
        result.append((kind, name, f"</{name}>" if kind == "end" else f"<{name}>"))

    def take(kind, name):
        if rest and rest[0][:2] == (kind, name):
            result.append(rest.pop(0))
        else:
            add(kind, name)

    take("start", "html")
    take("start", "head")
    templates = 0
    while rest:
        kind, name, _ = rest[0]
        in_head = kind == "start" and name in HEAD or kind == "end" and name != "head"
        raw_text = kind == "text" and result[-1][1] in RAW
        if not (templates or in_head or raw_text):
            break
        templates += (name == "template") * (1 if kind == "start" else -1)
        result.append(rest.pop(0))
    take("end", "head")
    take("start", "body")

    closers = [("end", "body"), ("end", "html")]
    while rest and rest[0][:2] not in closers:
        result.append(rest.pop(0))
    if ("end", "body") not in written:
        add("end", "body")
    else:
        take("end", "body")
    if ("end", "html") not in written:
        add("end", "html")
    return result + rest

# normalize rewrites HTML into the one spelling the PDA knows
def normalize(content: str) -> str:
    return "".join(text for _, _, text in add_omitted_tags(tokenize(content)))

# html_to_string reads an HTML file and normalizes it
def html_to_string(file_path: str) -> str:
    path = Path(file_path).expanduser().resolve()

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file() or path.suffix.lower() not in {".html", ".htm"}:
        raise ValueError(f"Expected an HTML file, got: {path.name}")

    return normalize(path.read_text(encoding="utf-8-sig", errors="replace"))