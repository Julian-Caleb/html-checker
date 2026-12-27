# ε as input matches any single character, ε as next_top appends nothing

start_state = "doctype"
start_stack = "<!DOCTYPE html>"

names = [
    "accesskey", "autocapitalize", "autocorrect", "autofocus", "class",
    "contenteditable", "dir", "draggable", "enterkeyhint", "hidden", "id",
    "inert", "inputmode", "is", "itemid", "itemprop", "itemref", "itemscope",
    "itemtype", "lang", "nonce", "popover", "slot", "spellcheck",
    "style", "tabindex", "title", "translate", "writingsuggestions",
]

# Attributes that may be written without a value
no_value = [
    "autocorrect", "autofocus", "contenteditable", "hidden", "inert",
    "itemscope", "popover", "spellcheck", "translate", "writingsuggestions",
]

# Attributes that end with any name
prefixes = ["data-", "on"]

# The only values allowed for role
roles = """alert alertdialog application article banner blockquote button
caption cell checkbox code columnheader combobox complementary contentinfo
definition deletion dialog document emphasis feed figure form generic grid
gridcell group heading img insertion link list listbox listitem log main
marquee math menu menubar menuitem menuitemcheckbox menuitemradio meter
navigation none note option paragraph presentation progressbar radio
radiogroup region row rowgroup rowheader scrollbar search searchbox separator
slider spinbutton status strong subscript superscript switch tab table tablist
tabpanel term textbox time timer toolbar tooltip tree treegrid treeitem""".split()

# ARIA attributes that only accept certain values
aria_values = {
    "atomic": "true false",
    "autocomplete": "inline list both none",
    "busy": "true false",
    "checked": "true false mixed undefined",
    "current": "page step location date time true false",
    "disabled": "true false",
    "expanded": "true false undefined",
    "haspopup": "true false menu listbox tree grid dialog",
    "hidden": "true false undefined",
    "invalid": "true false grammar spelling",
    "live": "off polite assertive",
    "modal": "true false",
    "multiline": "true false",
    "multiselectable": "true false",
    "orientation": "horizontal vertical undefined",
    "pressed": "true false mixed undefined",
    "readonly": "true false",
    "required": "true false",
    "selected": "true false undefined",
    "sort": "ascending descending none other",
}

# ARIA attributes that accept any text
aria_text = """activedescendant colcount colindex colspan controls describedby
details errormessage flowto keyshortcuts label labelledby level owns
placeholder posinset roledescription rowcount rowindex rowspan setsize
valuemax valuemin valuenow valuetext""".split()

# supporting functions
# function add_rule do add a rule to a table without overwriting the existing ones
def add_rule(table, state, char, top, next_state, next_top):
    rules = table.setdefault((state, char, top), [])
    if (next_state, next_top) not in rules:
        rules.append((next_state, next_top))

# function add_attributes do add attributes to an element
def add_attributes(table, state, options):
    for option in options:
        rules = table.setdefault((state, " ", ">"), [])
        rules.append((state, option + ">"))
        for c in option:
            if c not in "“§":
                table[(state, c, c)] = [(state, "ε")]
    table[(state, "ε", "“")] = [(state, "“")]
    table[(state, '"', "“")] = [(state, "ε")]

# function add_global_attributes do add every global attribute to an element
def add_global_attributes(state):
    options = [name + '="“' for name in names] + no_value
    options += [prefix + "§" for prefix in prefixes]
    options += [f'role="{role}"' for role in roles]
    options += [f'aria-{name}="“' for name in aria_text]
    for name, values in aria_values.items():
        options += [f'aria-{name}="{value}"' for value in values.split()]
    add_attributes(global_attribute, state, options)
    global_attribute[(state, "ε", "§")] = [(state, "§")]
    global_attribute[(state, "=", "§")] = [(state, '"“')]
    global_attribute[(state, ">", "§")] = []
    global_attribute[(state, "<", "§")] = []

# doctype acts as a start to PDA and transition function for <!DOCTYPE html>
# "DOCTYPE" is case insensitive
doctype = {
    ("doctype", "<", "<") : [("doctype", "ε")],
    ("doctype", "!", "!") : [("doctype", "ε")],
    ("doctype", "D", "D") : [("doctype", "ε")],
    ("doctype", "d", "D") : [("doctype", "ε")],
    ("doctype", "O", "O") : [("doctype", "ε")],
    ("doctype", "o", "O") : [("doctype", "ε")],
    ("doctype", "C", "C") : [("doctype", "ε")],
    ("doctype", "c", "C") : [("doctype", "ε")],
    ("doctype", "T", "T") : [("doctype", "ε")],
    ("doctype", "t", "T") : [("doctype", "ε")],
    ("doctype", "Y", "Y") : [("doctype", "ε")],
    ("doctype", "y", "Y") : [("doctype", "ε")],
    ("doctype", "P", "P") : [("doctype", "ε")],
    ("doctype", "p", "P") : [("doctype", "ε")],
    ("doctype", "E", "E") : [("doctype", "ε")],
    ("doctype", "e", "E") : [("doctype", "ε")],
    ("doctype", " ", " ") : [("doctype", "ε")],
    ("doctype", "h", "h") : [("doctype", "ε")],
    ("doctype", "t", "t") : [("doctype", "ε")],
    ("doctype", "m", "m") : [("doctype", "ε")],
    ("doctype", "l", "l") : [("doctype", "ε")],
    ("doctype", ">", ">") : [("html", "<html>")],
}

# html is a transition function to <head></head>
html = {
    ("html", "<", "<") : [("html", "ε")],
    ("html", "h", "h") : [("html", "ε")],
    ("html", "t", "t") : [("html", "ε")],
    ("html", "m", "m") : [("html", "ε")],
    ("html", "l", "l") : [("html", "ε")],
    ("html", "/", "/") : [("html", "ε")],
    ("html", "<", "‹") : [("body", "ε")],
    ("html", ">", ">") : [("head", "<head></head›‹body></body›</html>"), ("html", "ε")],
}

# head is a transition function to <head></head>
head = {
    ("head", "<", "<") : [
        ("head", "ε"),
        ("title", "title></title><"),
        ("meta", "meta><"),
        ("style", "style></style><"),
        ("link", "link><"),
        ("script", "script></script><"),
        ("base", "base><"),
        ("noscript", "noscript></noscript><"),
        ("comment", "!--¶²><"),
    ],
    ("head", "h", "h") : [("head", "ε")],
    ("head", "e", "e") : [("head", "ε")],
    ("head", "a", "a") : [("head", "ε")],
    ("head", "d", "d") : [("head", "ε")],
    ("head", "/", "/") : [("head", "ε")],
    ("head", ">", ">") : [("head", "ε")],
    ("head", ">", "›") : [("html", "ε")],
}

# title is a transition function to <title></title>
title = {
    ("title", "t", "t") : [("title", "ε")],
    ("title", "i", "i") : [("title", "ε")],
    ("title", "l", "l") : [("title", "ε")],
    ("title", "e", "e") : [("title", "ε")],
    ("title", "/", "/") : [("title", "ε")],
    ("title", "<", "<") : [("title", "ε"), ("title_lt", "<")],
    ("title_lt", " ", "<") : [("title", "<")],
    ("title", "ε", "<") : [("title", "<")],
    ("title", ">", ">") : [("title", "ε"), ("head", "ε")],
}

# meta is a transition function to <meta>
meta = {
    ("meta", "m", "m") : [("meta", "ε")],
    ("meta", "e", "e") : [("meta", "ε")],
    ("meta", "t", "t") : [("meta", "ε")],
    ("meta", "a", "a") : [("meta", "ε")],
    ("meta", ">", ">") : [("head", "ε")],
}

# style is a transition function to <style></style>
style = {
    ("style", "s", "s") : [("style", "ε")],
    ("style", "t", "t") : [("style", "ε")],
    ("style", "y", "y") : [("style", "ε")],
    ("style", "l", "l") : [("style", "ε")],
    ("style", "e", "e") : [("style", "ε")],
    ("style", "/", "/") : [("style", "ε")],
    ("style", "<", "<") : [("style", "ε"), ("style", "<")],
    ("style", "ε", "<") : [("style", "<")],
    ("style", ">", ">") : [("style", "ε"), ("head", "ε")],
}

# link is a transition function to <link>
link = {
    ("link", "l", "l") : [("link", "ε")],
    ("link", "i", "i") : [("link", "ε")],
    ("link", "n", "n") : [("link", "ε")],
    ("link", "k", "k") : [("link", "ε")],
    ("link", ">", ">") : [("head", "ε")],
}

# script is a transition function to <script></script>
script = {
    ("script", "s", "s") : [("script", "ε")],
    ("script", "c", "c") : [("script", "ε")],
    ("script", "r", "r") : [("script", "ε")],
    ("script", "i", "i") : [("script", "ε")],
    ("script", "p", "p") : [("script", "ε")],
    ("script", "t", "t") : [("script", "ε")],
    ("script", "/", "/") : [("script", "ε")],
    ("script", "<", "<") : [("script", "ε"), ("script", "<")],
    ("script", "ε", "<") : [("script", "<")],
    ("script", ">", ">") : [("script", "ε"), ("head", "ε")],
    ("script", ">", "»") : [("body", "ε")],
}

# base is a transition function to <base>
base = {
    ("base", "b", "b") : [("base", "ε")],
    ("base", "a", "a") : [("base", "ε")],
    ("base", "s", "s") : [("base", "ε")],
    ("base", "e", "e") : [("base", "ε")],
    ("base", ">", ">") : [("head", "ε")],
}

# noscript is a transition function to <noscript></noscript>
noscript = {
    ("noscript", "n", "n") : [("noscript", "ε")],
    ("noscript", "o", "o") : [("noscript", "ε")],
    ("noscript", "s", "s") : [("noscript", "ε")],
    ("noscript", "c", "c") : [("noscript", "ε")],
    ("noscript", "r", "r") : [("noscript", "ε")],
    ("noscript", "i", "i") : [("noscript", "ε")],
    ("noscript", "p", "p") : [("noscript", "ε")],
    ("noscript", "t", "t") : [("noscript", "ε")],
    ("noscript", "/", "/") : [("noscript", "ε")],
    ("noscript", "<", "<") : [("noscript", "ε"), ("noscript", "<")],
    ("noscript", "ε", "<") : [("noscript", "<")],
    ("noscript", ">", ">") : [("noscript", "ε"), ("head", "ε")],
}

# body is a transition function to <body></body> and the text and tags inside it
containers = [
    "a", "abbr", "address", "article", "aside", "audio", "b", "bdi", "bdo",
    "blockquote", "button", "canvas", "caption", "cite", "code", "colgroup",
    "data", "datalist", "dd", "del", "details", "dfn", "dialog", "div", "dl",
    "dt", "em", "fieldset", "figcaption", "figure", "footer", "form", "h1",
    "h2", "h3", "h4", "h5", "h6", "header", "hgroup", "i", "iframe", "ins",
    "kbd", "label", "legend", "li", "main", "map", "mark", "menu", "meter",
    "nav", "object", "ol", "optgroup", "option", "output", "p", "picture",
    "pre", "progress", "q", "rp", "rt", "ruby", "s", "samp", "search",
    "section", "select", "slot", "small", "span", "strong", "sub", "summary",
    "sup", "table", "tbody", "td", "template", "textarea", "tfoot", "th",
    "thead", "time", "tr", "u", "ul", "var", "video",
    # SVG
    "svg", "circle", "ellipse", "g", "line", "path", "polygon", "polyline",
    "rect", "text", "defs", "use", "tspan", "stop", "linearGradient",
    "radialGradient", "symbol", "desc", "clipPath", "pattern",
    # MathML
    "math", "mfrac", "mi", "mn", "mo", "mroot", "mrow", "mspace", "msqrt",
    "msub", "msup", "mtable", "mtd", "mtext", "mtr",
]
voids = ["area", "br", "col", "embed", "hr", "img", "input", "source", "track", "wbr"]

# The "<" inside an element is a different symbol if only some elements are allowed there
content = {
    "table": "Ŧ", "thead": "Ŝ", "tbody": "Ŝ", "tfoot": "Ŝ", "tr": "Ř",
    "colgroup": "Ĉ", "ul": "Ł", "ol": "Ł", "menu": "Ł", "select": "Š",
    "optgroup": "Ô", "datalist": "Ô",
    "p": "π", "dt": "δ", "dd": "δ", "template": "Ω",
}
# <title> is also allowed inside these SVG elements
svg_elements = containers[containers.index("svg"):containers.index("math")]
content.update({name: "Ʃ" for name in svg_elements})

# The only elements allowed for each of those symbols
allowed = {
    "Ŧ": ["caption", "colgroup", "thead", "tbody", "tfoot", "tr"],
    "Ŝ": ["tr"],
    "Ř": ["td", "th"],
    "Ĉ": ["col"],
    "Ł": ["li"],
    "Š": ["option", "optgroup"],
    "Ô": ["option"],
}
limited = [name for names in allowed.values() for name in names]

# Elements whose end tag may be left out, and the symbol they leave on the stack
# None means the symbol of the parent stays
optional = {
    "p": None, "dt": None, "dd": None, "option": "σ", "optgroup": "σ",
    "li": "λ", "td": "τ", "th": "τ", "tr": "ρ",
    "thead": "κ", "tbody": "κ", "tfoot": "κ",
    "colgroup": "γ",
}

# Symbols where text and normal elements are allowed
flow = ["<", "π", "δ", "λ", "τ", "Ω", "Ʃ"]

# Extra elements after an end tag is left out, and everything inside template
allowed.update({
    "λ": ["li"],
    "τ": ["td", "th", "tr", "tbody", "tfoot"],
    "ρ": ["td", "th", "tr", "tbody", "tfoot"],
    "κ": ["tr", "tbody", "tfoot"],
    "γ": ["col", "thead", "tbody", "tfoot", "tr"],
    "σ": ["option", "optgroup"],
    "Ω": list(dict.fromkeys(limited)),
})

# Elements that may not be directly inside their own kind
excluded = {"π": ["p"], "δ": ["dt", "dd"]}

body = {
    ("body", ">", ">") : [("body", "ε")],
    ("body", ">", "›") : [("html", "ε")],
}
for context in dict.fromkeys(flow + list(allowed)):
    body[("body", "<", context)] = [
        ("body", "ε"),
        ("script", "script></script»" + context),
        ("comment", "!--¶²»" + context),
    ]
add_rule(body, "body", "<", "Ʃ", "body", "title></title>Ʃ")

# An option without an end tag still has text
for context in flow + ["σ"]:
    body[("body", "ε", context)] = [("body", context)]

for context in flow:
    body[("body", "<", context)].append(("body", "noscript></noscript>" + context))

body_element = {}

# function add_body_element do add an element that is allowed inside body
def add_body_element(name, inner):
    parents = [context for context, names in allowed.items() if name in names]
    if name not in limited:
        parents += [context for context in flow if name not in excluded.get(context, [])]
    # template is allowed everywhere
    if name == "template":
        parents = list(dict.fromkeys(flow + list(allowed)))
    for context in dict.fromkeys(parents):
        add_rule(body, "body", "<", context, name, inner + context)
        if name in optional:
            add_rule(body, "body", "<", context, name, f"{name}>{optional[name] or context}")
    for c in name:
        add_rule(body_element, name, c, c, name, "ε")
        add_rule(body, "body", c, c, "body", "ε")
    add_rule(body_element, name, ">", ">", "body", "ε")

for name in containers:
    add_body_element(name, f"{name}>{content.get(name, '<')}/{name}>")
for name in voids:
    add_body_element(name, f"{name}>")

# Letters of the other closing tags that body reads
for c in "/bodyscriptnoscript":
    add_rule(body, "body", c, c, "body", "ε")

# comment is a transition function to <!-- -->
comment = {
    ("comment", "!", "!") : [("comment", "ε")],
    ("comment", "-", "-") : [("comment", "ε")],
    ("comment", "-", "¶") : [("comment", "ε")],
    ("comment", "ε", "¶") : [("comment", "¶")],
    ("comment", "-", "²") : [("comment", "ε")],
    ("comment", "ε", "²") : [("comment", "¶²")],
    ("comment", "-", ">") : [("comment", ">")],
    ("comment", ">", ">") : [("head", "ε")],
    ("comment", "ε", ">") : [("comment", "¶²>")],
    ("comment", "-", "»") : [("comment", "»")],
    ("comment", ">", "»") : [("body", "ε")],
    ("comment", "ε", "»") : [("comment", "¶²»")],
}

# global_attribute is a transition function for every attributes that is allowed on every html tag, even though it might not be useful for that tag
global_attribute = {}
for state in [
    "html", "head", "title", "meta", "style", "link", "script", "base",
    "noscript", "body",
] + containers + voids:
    add_global_attributes(state)


# element_attribute is a transition function for the attributes of certain elements
element_attribute = {}
for state, attributes in [
    ("meta", "charset name content http-equiv property"),
    ("link", "rel href type media sizes crossorigin integrity as"),
    ("script", "src type crossorigin integrity"),
    ("style", "media"),
    ("base", "href target"),
    ("a", "href target rel download"),
    ("area", "shape coords href alt target"),
    ("audio", "src preload"),
    ("video", "src preload width height poster"),
    ("source", "src srcset type media sizes"),
    ("track", "kind src srclang label"),
    ("img", "src alt width height loading srcset sizes usemap"),
    ("slot", "name"),
    ("math", "display xmlns"),
    ("iframe", "srcdoc src width height name sandbox allow loading"),
    ("embed", "src type width height"),
    ("object", "data type width height name"),
    ("canvas", "width height"),
    ("map", "name"),
    ("form", "action method enctype target autocomplete"),
    ("input", "src alt width height type name value placeholder list min max step pattern size maxlength minlength accept autocomplete"),
    ("button", "formaction formmethod type name value form popovertarget popovertargetaction"),
    ("label", "for"),
    ("select", "name size"),
    ("option", "value label"),
    ("optgroup", "label"),
    ("textarea", "wrap name rows cols placeholder maxlength minlength"),
    ("fieldset", "name"),
    ("output", "for name"),
    ("progress", "value max"),
    ("meter", "value min max low high optimum"),
    ("table", "border"),
    ("col", "span"),
    ("colgroup", "span"),
    ("th", "colspan rowspan scope abbr"),
    ("td", "colspan rowspan"),
    ("ol", "start type"),
    ("li", "value"),
    ("blockquote", "cite"),
    ("q", "cite"),
    ("del", "cite datetime"),
    ("ins", "cite datetime"),
    ("time", "datetime"),
    ("data", "value"),
    ("details", "name"),
    ("svg", "width height viewBox xmlns fill"),
    ("symbol", "viewBox width height"),
    ("clipPath", "clipPathUnits transform"),
    ("pattern", "x y width height viewBox patternUnits patternContentUnits patternTransform"),
    ("circle", "cx cy r fill stroke transform stroke-width"),
    ("ellipse", "cx cy rx ry fill stroke transform stroke-width"),
    ("rect", "x y width height rx ry fill stroke transform stroke-width"),
    ("line", "x1 y1 x2 y2 stroke transform stroke-width"),
    ("tspan", "x y dx dy fill"),
    ("stop", "offset stop-color stop-opacity"),
    ("linearGradient", "x1 y1 x2 y2 gradientUnits gradientTransform"),
    ("radialGradient", "cx cy r fx fy gradientUnits gradientTransform"),
    ("g", "transform fill stroke stroke-width"),
    ("text", "x y dx dy fill font-size font-family text-anchor transform"),
    ("use", "href x y width height"),
    ("path", "d fill stroke transform stroke-width"),
    ("polygon", "points fill stroke transform stroke-width"),
    ("polyline", "points fill stroke transform stroke-width"),
]:
    add_attributes(element_attribute, state, [name + '="“' for name in attributes.split()])

# clip-path may be used on the drawn SVG elements
for state in ["g", "circle", "ellipse", "line", "path", "polygon", "polyline",
              "rect", "text", "use"]:
    add_attributes(element_attribute, state, ['clip-path="“'])

# Element attributes that may be written without a value
for state, attributes in [
    ("script", "async defer nomodule"),
    ("audio", "controls autoplay loop muted"),
    ("video", "controls autoplay loop muted playsinline"),
    ("track", "default"),
    ("input", "required checked disabled readonly multiple"),
    ("button", "disabled"),
    ("select", "multiple required disabled"),
    ("option", "selected disabled"),
    ("textarea", "required disabled readonly"),
    ("fieldset", "disabled"),
    ("form", "novalidate"),
    ("ol", "reversed"),
    ("details", "open"),
    ("a", "download"),
    ("button", "formnovalidate"),
    ("input", "formnovalidate autofocus"),
    ("iframe", "sandbox allowfullscreen"),
    ("dialog", "open"),
]:
    add_attributes(element_attribute, state, attributes.split())

# Tags that may end with />
for state in ["meta", "link", "base"] + voids:
    element_attribute[(state, "/", ">")] = [(state, ">")]

# img must have alt: "⌐" is used instead of ">" until alt is written
for context, names in list(body.items()):
    if context[:2] == ("body", "<"):
        body[context] = [(state, top.replace("img>", "img⌐") if state == "img" else top)
                         for state, top in names]
for table in [global_attribute, element_attribute]:
    for (state, char, top), rules in list(table.items()):
        if (state, char, top) == ("img", " ", ">"):
            for next_state, option in rules:
                if not option.startswith("alt="):
                    option = option[:-1] + "⌐"
                add_rule(table, "img", " ", "⌐", next_state, option)

# transition_function is a dictionary of all transition function, with (curr_state, input, curr_top) being key and [(next_state, next_top)] being value
transition_function = {**doctype, **html, **head, **title, **meta, **style,
                       **link, **script, **base, **noscript, **body,
                       **body_element, **comment, **global_attribute}

# Some keys are also global attribute keys, so their values are joined
for key, rules in element_attribute.items():
    old = transition_function.get(key, [])
    transition_function[key] = old + [rule for rule in rules if rule not in old]