# Symbols

| Symbol | Description | Input | curr_top | next_top | Symbolizes |
|---|---|---|---|---|---|
| `ε` | Epsilon | Any single character | - | Remove the top and don't append anything | Any character on input, empty on next_top |
| `“` | Attribute value marker | - | Inside an attribute value | Expect a value | Text and the closing `"` |
| Literal characters | Characters such as `<`, `!`, `h`, `=`, `>` | That character | That character is expected | Expect that character later | The character itself |
| `§` | Custom name marker | - | Inside a `data-`, `aria-` or `on` name | Expect the rest of the name | Name characters up to `=` |
| `‹` | `<` of `<body>` | - | `<body>` is expected next | Expect `<body>` | `<`, then the state becomes `body` |
| `›` | Last `>` of `</head>` and `</body>` | - | The closing tag is ending | Expect that `>` later | `>`, then the state becomes `html` |
| `»` | Last `>` of `</script>` inside `body` | - | A `body` script is ending | Expect that `>` later | `>`, then the state becomes `body` |
| `¶` | Comment text marker | - | Inside comment text | Expect more text | Any text, or the first `-` of `-->` |
| `²` | Second `-` of `-->` | - | The second `-` is expected | Expect the second `-` later | `-` |
| `Ŧ` | `<` inside `table` | - | Only table sections, rows or `</table>` | Limit what `table` contains | `<` |
| `Ŝ` | `<` inside `thead`, `tbody`, `tfoot` | - | Only `tr` or the closing tag | Limit what a section contains | `<` |
| `Ř` | `<` inside `tr` | - | Only `td`, `th` or `</tr>` | Limit what `tr` contains | `<` |
| `Ĉ` | `<` inside `colgroup` | - | Only `col` or `</colgroup>` | Limit what `colgroup` contains | `<` |
| `Ł` | `<` inside `ul`, `ol`, `menu` | - | Only `li` or the closing tag | Limit what a list contains | `<` |
| `Š` | `<` inside `select` | - | Only `option`, `optgroup` or `</select>` | Limit what `select` contains | `<` |
| `Ô` | `<` inside `optgroup`, `datalist` | - | Only `option` or the closing tag | Limit what they contain | `<` |
| `π` | `<` inside `p` | - | Normal elements except `p` | Stop `p` nesting in `p` | `<` |
| `δ` | `<` inside `dt`, `dd` | - | Normal elements except `dt`, `dd` | Stop them nesting | `<` |
| `λ` | `<` after an unclosed `li` | - | Normal elements and `li` | Allow the next `li` | `<` |
| `τ` | `<` after an unclosed `td`, `th` | - | Normal elements, `td`, `th`, `tr` | Allow the next cell or row | `<` |
| `ρ` | `<` after an unclosed `tr` | - | `td`, `th`, `tr` | Allow the next cell or row | `<` |
| `σ` | `<` after an unclosed `option` | - | `option`, `optgroup`, text | Allow the next option | `<` |
| `Ω` | `<` inside `template` | - | Every body element | Allow anything in a template | `<` |
| `⌐` | `>` of `img` before `alt` | - | `alt` is still required | Require `alt` | `>`, after `alt` is written |