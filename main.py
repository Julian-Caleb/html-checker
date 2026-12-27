# Main file
#   python main.py --upload FILE   check one HTML file
#   python main.py --test    run the test folder
#   python main.py --ui      open the web UI

import argparse
import difflib
import json
import re
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from preprocessing import html_to_string
from pda import check
from rule import check_rules
from transition_function import start_stack, start_state, transition_function

FOLDER = Path(__file__).parent

# Elements without a closing tag, only used to word the error message
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}

RAW = {"title", "script", "style"}

# Run the PDA with a to-do list, and remember the furthest position reached
def run_pda(text):
    todo = [(start_state, 0, tuple(reversed(start_stack)))]
    visited = set()
    furthest = 0

    while todo:
        state, pos, stack = todo.pop()
        if pos == len(text) and not stack:
            return True, pos
        if (state, pos, stack) in visited:
            continue
        visited.add((state, pos, stack))
        
        if state not in RAW:
            furthest = max(furthest, pos)
        if pos == len(text) or not stack:
            continue

        rules = transition_function.get((state, text[pos], stack[-1]))
        if rules is None:
            rules = transition_function.get((state, "ε", stack[-1]), [])
        for next_state, push in reversed(rules):
            added = () if push == "ε" else tuple(reversed(push))
            todo.append((next_state, pos + 1, stack[:-1] + added))

    return False, furthest

# Find the line in the original file for a position in the processed text
def find_index(source, text, pos):
    matcher = difflib.SequenceMatcher(None, text, source, autojunk=False)
    index = 0
    for a, b, size in matcher.get_matching_blocks():
        if size and a <= pos:
            index = b + min(pos - a, size - 1)
    return index

def describe_error(source, index, ended):
    open_tags, found = [], None
    for match in re.finditer(r"<!--.*?-->|<(/?)([A-Za-z][\w-]*)[^>]*>", source, re.DOTALL):
        closing, name = match.group(1), match.group(2)
        if name is None:
            continue
        name = name.lower()
        if not ended and match.start() <= index < match.end():
            found = (closing, name, match.start())
            break
        if closing and name in open_tags:
            while open_tags.pop() != name:
                pass
        elif not closing and name not in VOID:
            open_tags.append(name)

    expected = f"</{open_tags[-1]}>" if open_tags else None
    if ended:
        return index, f"The file ended early. Expected {expected or 'more content'}."
    if found is None:
        return index, "Unexpected text here."
    closing, name, start = found
    if closing and expected and open_tags[-1] != name:
        return start, f"Expected {expected}, found </{name}>."
    tag = source[start:source.find(">", start) + 1]
    if name == "img" and not closing and not re.search(r"\salt\b", tag):
        return start, "<img> needs an alt attribute."
    return start, f"<{closing}{name}> is not allowed here, or has invalid syntax."

# A title, script or style that is never closed
def find_unclosed(source):
    pattern = r"<!--.*?-->|<(title|script|style)\b[^>]*>(.*?</\1\s*>)?"
    for match in re.finditer(pattern, source, re.DOTALL | re.IGNORECASE):
        if match.group(1) and not match.group(2):
            return match.start(), f"Expected </{match.group(1)}> to close this element."
    return None

# is_valid checks one file with both the PDA and the extra rules
def is_valid(file_path):
    source = Path(file_path).read_text(encoding="utf-8-sig", errors="replace")
    return check(html_to_string(str(file_path))) and check_rules(source) is None

def check_source(source):
    source = source.lstrip("\ufeff")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "input.html"
        path.write_text(source, encoding="utf-8")
        text = html_to_string(str(path))

    valid, pos = run_pda(text)
    broken = check_rules(source)
    if broken:
        return {"valid": False, "line": broken[0], "message": broken[1]}
    if valid:
        return {"valid": True}
    unclosed = find_unclosed(source)
    if unclosed:
        index, message = unclosed
    else:
        ended = pos >= len(text)
        index = len(source.rstrip()) - 1 if ended else find_index(source, text, pos)
        index, message = describe_error(source, index, ended)
    return {"valid": False, "line": source.count("\n", 0, index) + 1, "message": message}

# Read the first table of a markdown file
def read_table(name):
    path = FOLDER / name
    if not path.exists():
        return [["Missing file"], [f"{name} was not found"]]
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines()]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in lines if line.startswith("|") and not set(line) <= set("|-: ")]

def all_tables():
    rules = [[state, char, top, next_state, push]
             for (state, char, top), moves in transition_function.items()
             for next_state, push in moves]
    return {"rules": rules, "states": read_table("state.md"), "symbols": read_table("symbol.md")}

class Handler(BaseHTTPRequestHandler):
    def send(self, content, content_type="application/json"):
        data = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            page = (FOLDER / "index.html").read_text(encoding="utf-8")
            self.send(page.replace("<head>", "<head><script>window.LOCAL = true</script>"), "text/html")
        elif self.path == "/tables":
            self.send(json.dumps(all_tables()))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/check":
            return self.send_error(404)
        length = int(self.headers.get("Content-Length", 0))
        source = self.rfile.read(length).decode("utf-8", errors="replace")
        try:
            result = check_source(source)
        except Exception as error:
            result = {"error": str(error)}
        self.send(json.dumps(result))

# Start the web UI on this computer
def run_ui():
    print("Open http://localhost:8000 (Ctrl+C to stop)")
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    webbrowser.open("http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()

def run_test_folder() -> int:
    from test.test import EXPECTED_RESULTS

    test_folder = Path(__file__).resolve().parent / "test"
    if not test_folder.is_dir():
        print(f"Test folder not found: {test_folder}")
        return 1

    test_files = sorted(
        (
            path for path in test_folder.rglob("*")
            if path.is_file() and path.suffix.lower() == ".html"
        ),
        key=lambda path: int(path.stem) if path.stem.isdigit() else 0,
    )
    if not test_files:
        print(f"No HTML test files found in: {test_folder}")
        return 1

    passed = 0
    for test_file in test_files:
        expected = EXPECTED_RESULTS.get(test_file.name)
        if expected is None:
            print(f"FAIL: no expected result configured for {test_file.name}")
            continue

        actual = is_valid(test_file)
        if actual == expected:
            print(f"PASS: {test_file.relative_to(test_folder)}")
            passed += 1
        else:
            print(
                f"FAIL: {test_file.relative_to(test_folder)} "
                f"(expected {expected}, got {actual})"
            )

    print(f"{passed}/{len(test_files)} test cases passed")
    return int(passed != len(test_files))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Check an HTML file or run the HTML test folder."
    )
    parser.add_argument("--upload", metavar="FILE", help="Check one HTML file.")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run all HTML tests in the test folder.",
    )
    parser.add_argument("--ui", action="store_true", help="Open the web UI.")
    args = parser.parse_args()

    if bool(args.upload) + args.test + args.ui != 1:
        parser.error("use one of --upload FILE, --test or --ui")

    if args.test:
        sys.exit(run_test_folder())
    if args.ui:
        run_ui()
    else:
        print(is_valid(args.upload))