# Reel Brief Kit

Reel Brief Kit turns a short JSON brief into everything a short-form video
creator needs before hitting record — or before prompting an AI video
generator:

- a four-scene **shot list** (hook, magic moment, showcase, call to action)
  with timings that add up exactly to your target duration,
- a ready-to-post **caption** with cleaned-up hashtags,
- a **pinned comment** that invites replies, and
- a polite **client enquiry reply** you can paste when someone asks for a
  video of their own.

It is a small, dependency-free Python command-line tool. The same brief
always produces the same output, so plans can be reviewed, versioned, and
diffed like any other file in your project.

## Why this exists

Creators who sell personalized AI videos repeat the same planning work for
every reel: a hook that stops the scroll, one memorable transformation, a
short showcase, a clear call to action, then the caption and the reply to
the first enquiry. Reel Brief Kit captures that structure once, validates
the brief so nothing essential is missing, and generates the whole package
from a few lines of JSON.

## Getting started

Requirements: Python 3.10 or newer. There are no runtime dependencies.

Clone the repository and run the tool directly from the source tree:

```bash
git clone <repository-url>
cd reel-brief-kit
python3 -m reel_brief_kit examples/sample-brief.json
```

Or install it, which also provides a `reel-brief-kit` command:

```bash
python3 -m pip install .
reel-brief-kit examples/sample-brief.json
```

## Usage

```text
reel-brief-kit <brief.json> [--format markdown|json] [--output FILE]
```

- `brief.json` — path to a JSON brief, or `-` to read from standard input.
- `--format` — `markdown` (default, human-readable) or `json`
  (machine-readable, for scripts and other tools).
- `--output` / `-o` — write to a file instead of standard output.

Examples:

```bash
# Print a Markdown plan
python3 -m reel_brief_kit examples/sample-brief.json

# Save a JSON plan for another tool to consume
python3 -m reel_brief_kit examples/sample-brief.json --format json -o plan.json

# Pipe a brief in
cat examples/sample-brief.json | python3 -m reel_brief_kit -
```

Invalid briefs fail fast with a clear message and exit code `2`, for
example when a required field is missing, the style is unsupported, or the
duration is outside the supported range.

The generated output for the sample brief is checked in at
[`examples/sample-output.md`](examples/sample-output.md) so you can see
exactly what the tool produces before running it.

## The brief format

| Field | Required | Description |
| --- | --- | --- |
| `creator_name` | yes | Name of the person on camera. |
| `service` | yes | What is being offered, e.g. "personalized AI videos". |
| `audience` | yes | Who the video is for. |
| `hook` | yes | The opening line that stops the scroll. |
| `magic_moment` | yes | The one memorable transformation or reveal. |
| `cta` | yes | The closing call to action. |
| `style` | no | One of `selfie-vlog` (default), `studio`, `ugc`, `product-demo`. |
| `language` | no | Dialogue language. Default: `Hindi`. |
| `duration_seconds` | no | Whole number from 10 to 180. Default: `36`. |
| `location` | no | Setting description added to every scene prompt. |
| `contact` | no | Contact detail appended to the caption. Leave it out to keep it private. |
| `hashtags` | no | List of strings; they are cleaned and de-duplicated. |

Unknown fields are rejected, so typos in field names surface immediately
instead of being silently ignored.

Scene timings split the duration roughly 25% / 25% / 30% / 20% across
hook, magic moment, showcase, and call to action, adjusted so the scenes
are contiguous and sum exactly to `duration_seconds`.

## Architecture

```text
reel_brief_kit/
├── __init__.py   Public API: Brief, BriefError, build_plan, render_markdown
├── __main__.py   Enables `python -m reel_brief_kit`
├── cli.py        Argument parsing, file/stdin/stdout handling, exit codes
└── core.py       Brief validation, scene planning, caption/reply builders
tests/
├── test_core.py  Validation, timing, hashtag, and rendering tests
└── test_cli.py   End-to-end CLI tests, including error paths
examples/
├── sample-brief.json   A complete example brief
└── sample-output.md    The exact output that brief generates
```

Design choices worth knowing:

- **Standard library only.** Nothing to install, nothing to break when a
  dependency changes.
- **Deterministic output.** No randomness, no network calls, no model
  calls. The tool structures a brief; creative judgement stays with the
  creator.
- **Validation at the boundary.** `Brief.from_dict` is the single place
  that accepts untrusted input, and it either returns a valid `Brief` or
  raises `BriefError` with a specific reason.
- **Plain data in the middle.** `build_plan` returns dictionaries, so the
  Markdown renderer and JSON output share one source of truth.

## Running the tests

The test suite uses Python's built-in `unittest` framework:

```bash
python3 -m unittest discover -s tests -v
```

All tests should pass on Python 3.10 and newer. Continuous integration
runs the same suite on every push and pull request; see
[`.github/workflows/tests.yml`](.github/workflows/tests.yml).

## Contributing

Contributions are welcome. Please read
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to set up, run tests, and
open a pull request. Bug reports and feature requests have templates under
[`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/) — using them helps
maintainers reproduce and prioritise issues quickly.

## Security

Reel Brief Kit reads only the brief file you point it at and writes only
the output you ask for. It makes no network requests and stores no data.
If you find a security issue, please follow [`SECURITY.md`](SECURITY.md).

## License

Released under the [MIT License](LICENSE).
