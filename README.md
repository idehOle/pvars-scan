# pvars-scan

`pvars` walks prompt files, collects every template variable, and compares the
result with a declared list. Prompt libraries tend to collect placeholders that
nobody fills in any more; this tool makes that drift visible before a render
fails downstream.

```console
$ pvars prompts/*.md --declared vars.txt
prompts/archive/summary.md:4: log_window (double)
prompts/archive/summary.md:11: archive_id (single)
prompts/archive/summary.md:18: archive_id (double)

used (2): archive_id, log_window
declared (3): archive_id, log_window, retention_days
unused (1): retention_days
```

## How it works

Two placeholder syntaxes are recognised per line: `{{ name }}` for Jinja style
prompts and `{name}` for `str.format` prompts. The single brace pattern uses a
negative lookaround, so `{{ a }}` yields one variable rather than two.

Files are read as UTF-8. Directories given on the command line are searched
recursively for `.md`, `.txt` and `.prompt` files; explicit file arguments are
always scanned regardless of suffix.

## Declarations

`--declared FILE` reads one variable name per line. Blank lines and lines
starting with `#` are ignored. With a declaration file present the report gains
two extra rows:

- `unused`: declared but never referenced in any scanned prompt
- `undeclared`: referenced but missing from the declaration file

Without `--declared` both rows stay empty and the report only lists what it
found.

## Options

| flag | default | meaning |
| --- | --- | --- |
| `--declared FILE` | none | declaration file with one name per line |
| `--strict` | off | exit 1 when unused or undeclared names exist |
| `--json` | off | print the full report as JSON |
| `--quiet` | off | skip per-occurrence lines |

## Exit codes

| code | meaning |
| --- | --- |
| 0 | scan finished, nothing to report |
| 1 | `--strict` found unused or undeclared names |
| 2 | a path argument does not exist |

## Development

```console
$ python -m unittest discover -s tests -v
```

The project uses only the standard library: `argparse`, `pathlib`, `json` and
`unittest`. No install step is required to run it from a checkout.

## Limitations

Single brace matching is line based and does not understand escaped braces
inside f-strings, so a prompt that prints a literal `{` may need an explicit
declaration. JSON output is pretty printed but not versioned; treat it as a
debug view rather than a stable interface.
