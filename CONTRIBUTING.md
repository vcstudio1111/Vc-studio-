# Contributing to Reel Brief Kit

Thanks for your interest in improving Reel Brief Kit. This is a small,
dependency-free project, and contributions that keep it that way are
especially welcome.

## Setting up

You need Python 3.10 or newer. There are no dependencies to install.

```bash
git clone <repository-url>
cd reel-brief-kit
python3 -m reel_brief_kit examples/sample-brief.json
```

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

Please make sure the full suite passes before opening a pull request, and
add tests for any behaviour you change or add. Continuous integration runs
the same command on every push and pull request.

## Making changes

1. Fork the repository and create a branch from `main`.
2. Keep each change focused: one fix or one feature per pull request.
3. Match the existing style — standard library only, type hints on public
   functions, and clear error messages for invalid input.
4. If you change generated output, regenerate
   `examples/sample-output.md` with:

   ```bash
   python3 -m reel_brief_kit examples/sample-brief.json -o examples/sample-output.md
   ```

5. Update `README.md` if you change the brief format, CLI flags, or
   behaviour a user can observe.
6. Write commit messages that explain *why*, not just *what*, for example
   `Reject unknown brief fields so typos fail fast`.

## Reporting bugs and requesting features

Use the templates under `.github/ISSUE_TEMPLATE/`. For bugs, include the
brief file (with any private contact details removed), the command you
ran, what you expected, and what happened instead. For features, describe
the creator workflow it would improve before describing the implementation
you have in mind.

## Code of conduct

Be kind and constructive. Assume good faith, critique ideas rather than
people, and keep discussions focused on the work.
