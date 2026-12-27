<div align="center">

# 🔍 HTML Checker

*A Python HTML validator powered by a **Pushdown Automaton**. Insert a file, follow the stack, and find the first broken tag.*

</div>

<br>

## 🎯 Purpose of the project

This project is intended to:

- 🧠 Practice formal language and automata theory by modelling HTML syntax as a Pushdown Automaton.

---

## 📐 Valid HTML

Valid HTML here is based on the [HTML Living Standard](https://html.spec.whatwg.org/) by WHATWG, the successor of HTML5. It has no version number, because it is updated continuously.

A file is valid when it passes both checks:

- The Pushdown Automaton accepts its syntax and structure.
- The extra rules in `rule.py` find no problem.

This project covers **a subset** of the standard. A `True` result does not certify full conformance. For that, use the [W3C validator](https://validator.w3.org/).

---

## 🗂️ Project layout

- 🌐 `app.py` — serves the web UI.
- ✂️ `preprocessing.py` — rewrites the file into one spelling and adds omitted tags.
- ⚙️ `pda.py` — runs the Pushdown Automaton.
- 📜 `transition_function.py` — defines the transition function.
- 📏 `rule.py` — checks rules outside the PDA, such as duplicate `id`s.
- 📚 `state.md` and `symbol.md` — reference tables for the states and stack symbols.

---

## ▶️ Run the checker

> Run the commands from the project directory. Only Python 3 is needed, with no extra packages.

### 📄 Check one file

It prints `True` if the file is valid, or `False` if it is not:

```bash
python main.py --upload page.html
```

### 🧪 Run the test folder

It checks every `.html` file in `test/` against the expected results in `test/test.py`:

```bash
python main.py --test
```

### 🌐 Open the web UI

It starts a local server and opens `http://localhost:8000` in your browser. Press `Ctrl+C` to stop it:

```bash
python main.py --ui
```

### ☁️ Run on GitHub Pages

`index.html` also works as a static page without a local server. It runs the same Python files in the browser with [Pyodide](https://pyodide.org/), so it needs an internet connection and can take a moment to load.

---

## ⚙️ How it works

## 🖥️ Web UI

- Select **Insert File** to check an `.html` or `.htm` file.
- A valid file is shown as a rendered page.
- An invalid file is shown as source code, with the first error highlighted. The line and message are a best estimate.
- Select **PDA Table** to browse the transition functions, states, and symbols.

### 🧮 The automaton

- Each transition maps `(state, input, top of stack)` to a list of `(next state, push)` choices.
- The program tries each choice until one succeeds or none are left.
- The PDA accepts when all input is read and the **stack is empty**.
- A file is valid when the PDA accepts it and the extra rules pass.
- The start state is `doctype`, and the stack initially holds `<!DOCTYPE html>`.
- `ε` as input matches **any single character**. `ε` as a push adds nothing.

### ✅ What is checked

- The doctype, `head`, `body`, and the order of opening and closing tags.
- Which elements may appear inside tables, lists, and dropdowns.
- Optional end tags, such as `</p>` and `</li>`.
- Supported element and attribute names, including `role` and ARIA values.
- A required `alt` attribute on `img`.

### ⚠️ Limitations

- Only the elements and attributes in the transition function are accepted.
- The contents of CSS and JavaScript are not validated.
- The extra rules cover common parts of the HTML standard, not every rule in it.

---

## 🤖 AI usage

Claude assisted with:

- Preprocessing
- Transition functions and rules
- Web UI
- README

---

<sub>Inspired by IF2124 Formal Language Theory and Automata - Project #1</sub>