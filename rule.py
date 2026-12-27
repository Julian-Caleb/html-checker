# Rules that the PDA does not check, such as comparing ids
import re
from html.parser import HTMLParser

# VOID is the list of elements without a closing tag
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}

# HEADINGS is the list of heading elements
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}

# BLOCK is the list of block elements
BLOCK = HEADINGS | {"address", "article", "aside", "blockquote", "details", "dialog", "div",
                    "dl", "fieldset", "figcaption", "figure", "footer", "form", "header",
                    "hgroup", "hr", "main", "menu", "nav", "ol", "p", "pre", "search",
                    "section", "table", "ul"}

# PHRASING is the list of elements that may not contain block elements
PHRASING = HEADINGS | {"abbr", "b", "bdi", "bdo", "cite", "code", "data", "dfn", "em", "i",
                       "kbd", "label", "mark", "output", "p", "pre", "q", "s", "samp", "small",
                       "span", "strong", "sub", "summary", "sup", "time", "u", "var"}

# INTERACTIVE is the list of elements the user can interact with
INTERACTIVE = {"a", "button", "details", "embed", "iframe", "input", "label", "select", "textarea"}

# LABELABLE is the list of elements a label can name
LABELABLE = {"button", "input", "meter", "output", "progress", "select", "textarea"}

# FORBIDDEN is the list of elements that may not be anywhere inside each element
FORBIDDEN = {name: BLOCK for name in PHRASING}
FORBIDDEN.update({
    "a": INTERACTIVE, "button": INTERACTIVE, "form": {"form"},
    "label": BLOCK | {"label"}, "dfn": BLOCK | {"dfn"},
    "header": {"header", "footer"}, "footer": {"header", "footer"},
    "address": HEADINGS | {"address", "article", "aside", "header", "footer", "nav", "section"},
    "th": HEADINGS | {"header", "footer"}, "dt": HEADINGS | {"header", "footer"},
    "caption": {"table"}, "meter": {"meter"}, "progress": {"progress"},
    "audio": {"audio", "video"}, "video": {"audio", "video"},
})

# PARENTS is the list of the only parents each element may have
PARENTS = {
    "li": {"ul", "ol", "menu"}, "dt": {"dl", "div"}, "dd": {"dl", "div"},
    "tr": {"table", "thead", "tbody", "tfoot"}, "td": {"tr"}, "th": {"tr"},
    "caption": {"table"}, "colgroup": {"table"}, "col": {"colgroup"},
    "thead": {"table"}, "tbody": {"table"}, "tfoot": {"table"},
    "option": {"select", "optgroup", "datalist"}, "optgroup": {"select"},
    "summary": {"details"}, "legend": {"fieldset"}, "figcaption": {"figure"},
    "source": {"audio", "video", "picture"}, "track": {"audio", "video"},
    "area": {"map"}, "rp": {"ruby"}, "rt": {"ruby"},
}

# REQUIRED is the list of attributes each element needs, at least one from each group
REQUIRED = {
    "img": [{"alt"}], "optgroup": [{"label"}], "map": [{"name"}], "bdo": [{"dir"}],
    "data": [{"value"}], "meter": [{"value"}], "base": [{"href", "target"}],
}

# CLOSED_BY is the list of start tags that may end each element without its end tag
CLOSED_BY = {
    "p": BLOCK, "li": {"li"}, "dt": {"dt", "dd"}, "dd": {"dt", "dd"},
    "tr": {"tr", "tbody", "tfoot"}, "td": {"td", "th", "tr", "tbody", "tfoot"},
    "th": {"td", "th", "tr", "tbody", "tfoot"}, "option": {"option", "optgroup"}, "optgroup": {"optgroup"},
    "thead": {"tbody", "tfoot"}, "tbody": {"tbody", "tfoot"},
    "colgroup": {"thead", "tbody", "tfoot", "tr"},
}

# REFERENCES is the list of attributes that point to the id of another element
REFERENCES = ["for", "list", "form", "headers", "popovertarget", "aria-activedescendant",
              "aria-controls", "aria-describedby", "aria-details", "aria-errormessage",
              "aria-flowto", "aria-labelledby", "aria-owns"]

# VALUES is the list of allowed values, "element.attribute" is for one element only
VALUES = {
    "input.type": "button checkbox color date datetime-local email file hidden image month "
                  "number password radio range reset search submit tel text time url week",
    "button.type": "button submit reset", "form.method": "get post dialog",
    "ol.type": "1 a i", "th.scope": "row col rowgroup colgroup",
    "textarea.wrap": "soft hard", "track.kind": "subtitles captions descriptions chapters metadata",
    "area.shape": "rect circle poly default", "img.loading": "lazy eager",
    "iframe.loading": "lazy eager", "audio.preload": "none metadata auto",
    "video.preload": "none metadata auto",
}

# INTEGERS is the list of number attributes and their lowest value
INTEGERS = {"tabindex": -999999, "colspan": 1, "rowspan": 0, "span": 1, "rows": 1, "cols": 1,
            "maxlength": 0, "minlength": 0, "start": -999999, "img.width": 0, "img.height": 0,
            "iframe.width": 0, "iframe.height": 0, "video.width": 0, "video.height": 0,
            "canvas.width": 0, "canvas.height": 0}

# RuleError is raised when a rule is broken
class RuleError(Exception):
    pass

# Checker reads the HTML and checks the rules
class Checker(HTMLParser):
    # __init__ prepares what has to be remembered
    def __init__(self):
        super().__init__()
        self.open = []
        self.ids = set()
        self.references = []
        self.maps = set()
        self.seen = set()
        self.titles = 0

    # fail stops the check with a line and a message
    def fail(self, message, line=None):
        raise RuleError(line or self.getpos()[0], message)

    # names returns the names of the open elements
    def names(self):
        return [element[0] for element in self.open]

    # once fails if something appears twice
    def once(self, what):
        if what in self.seen:
            self.fail(f"Only one {what} is allowed.")
        self.seen.add(what)

    # handle_starttag checks an opening tag
    def handle_starttag(self, tag, attrs):
        while self.open and tag in CLOSED_BY.get(self.open[-1][0], set()):
            self.close_element()
        self.check_attributes(tag, attrs)
        self.check_position(tag, dict(attrs))
        if self.open:
            self.open[-1][1].append(tag)
        self.open.append([tag, [], self.getpos()[0], 0, False])
        if tag in VOID:
            self.open.pop()

    # handle_startendtag checks a tag that ends with />
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.close_element()

    # handle_endtag checks a closing tag
    def handle_endtag(self, tag):
        if tag in ("body", "html"):
            return
        if tag not in self.names():
            if tag != "head":
                self.fail(f"</{tag}> has no matching <{tag}>.")
            return
        while self.open[-1][0] != tag:
            if self.open[-1][0] not in CLOSED_BY:
                self.fail(f"Expected </{self.open[-1][0]}>, found </{tag}>.")
            self.close_element()
        self.close_element()

    # handle_data remembers that an element has text
    def handle_data(self, data):
        if self.open and data.strip():
            self.open[-1][4] = True

    # handle_decl checks the doctype
    def handle_decl(self, decl):
        if decl.lower().split() != ["doctype", "html"]:
            self.fail("The doctype must be <!DOCTYPE html>.")

    # check_attributes checks the attributes of one tag
    def check_attributes(self, tag, attrs):
        names = [name for name, _ in attrs]
        for name in names:
            if names.count(name) > 1:
                self.fail(f"<{tag}> repeats the attribute {name}.")
        values = {name: value or "" for name, value in attrs}

        if "id" in values:
            if not values["id"] or re.search(r"\s", values["id"]):
                self.fail("An id cannot be empty or contain spaces.")
            if values["id"] in self.ids:
                self.fail(f"The id \"{values['id']}\" is used twice.")
            self.ids.add(values["id"])
        for name in REFERENCES:
            for target in values.get(name, "").split():
                self.references.append((target, name, self.getpos()[0]))
        if tag == "map":
            self.maps.add(values.get("name", ""))
        if "usemap" in values:
            self.references.append((values["usemap"], "usemap", self.getpos()[0]))

        for group in REQUIRED.get(tag, []):
            if not group & set(names):
                self.fail(f"<{tag}> needs the attribute {' or '.join(sorted(group))}.")
        if tag == "input" and values.get("type", "").lower() == "image" and "alt" not in values:
            self.fail("<input type=\"image\"> needs an alt attribute.")
        if tag == "area" and "href" in values and "alt" not in values:
            self.fail("<area> with href needs an alt attribute.")

        for name, value in values.items():
            allowed = VALUES.get(f"{tag}.{name}")
            if allowed and value.lower() not in allowed.split():
                self.fail(f"\"{value}\" is not a valid {name} for <{tag}>.")
            lowest = INTEGERS.get(f"{tag}.{name}", INTEGERS.get(name))
            if lowest is not None and not (re.fullmatch(r"-?\d+", value) and int(value) >= lowest):
                self.fail(f"\"{value}\" is not a valid number for {name}.")

    # check_position checks where an element is placed
    def check_position(self, tag, values):
        names = self.names()
        if "svg" in names or "math" in names:
            return
        parent = self.open[-1] if self.open else None
        for ancestor in names:
            if tag in FORBIDDEN.get(ancestor, set()):
                self.fail(f"<{tag}> is not allowed inside <{ancestor}>.")
        if "a" in names + ["button"] and "tabindex" in values and {"a", "button"} & set(names):
            self.fail(f"<{tag}> with tabindex is not allowed inside a link or button.")

        if tag in PARENTS and (not parent or parent[0] not in PARENTS[tag] | {"template"}):
            self.fail(f"<{tag}> is not allowed here.")
        if parent:
            before = parent[1]
            if tag == "caption" and before:
                self.fail("<caption> must be the first element in a table.")
            if tag == "colgroup" and {"thead", "tbody", "tfoot", "tr"} & set(before):
                self.fail("<colgroup> must come before the table rows.")
            if tag == "thead" and {"thead", "tbody", "tfoot", "tr"} & set(before):
                self.fail("<thead> must come before the table rows, only once.")
            if tag in ("tbody", "tr", "tfoot") and parent[0] == "table" and "tfoot" in before:
                self.fail(f"<{tag}> cannot come after <tfoot>.")
            if tag in ("summary", "legend") and (before or parent[4]):
                self.fail(f"<{tag}> must come first.")
            if parent[0] == "figure" and "figcaption" in before and (tag == "figcaption" or before[0] != "figcaption"):
                self.fail("<figcaption> must be the first or last element, only once.")

        if tag in LABELABLE and "label" in names and values.get("type") != "hidden":
            label = self.open[names.index("label")]
            label[3] += 1
            if label[3] > 1:
                self.fail("A <label> can only contain one form control.")

        if tag in ("html", "head", "body", "base"):
            self.once(f"<{tag}>")
        if tag == "main" and "hidden" not in values:
            self.once("visible <main>")
        if tag == "meta" and "charset" in values:
            self.once("<meta charset>")
        if tag == "title" and "svg" not in names:
            self.once("<title>")
            self.titles += 1

    # close_element checks an element when it ends
    def close_element(self):
        name, children, line, _, has_text = self.open.pop()
        if name == "title" and not has_text:
            self.fail("The <title> cannot be empty.", line)
        if name == "details" and children[:1] != ["summary"]:
            self.fail("<details> must start with a <summary>.", line)

    # finish checks the rules that need the whole file
    def finish(self):
        while self.open:
            self.close_element()
        for target, name, line in self.references:
            found = target[1:] in self.maps and target.startswith("#") if name == "usemap" else target in self.ids
            if not found:
                self.fail(f"{name}=\"{target}\" does not match anything.", line)
        if not self.titles:
            self.fail("The document needs a <title>.", 1)

# check_rules returns None, or (line, message) for the first broken rule
def check_rules(source):
    checker = Checker()
    try:
        checker.feed(source)
        checker.close()
        checker.finish()
    except RuleError as error:
        return error.args
    return None