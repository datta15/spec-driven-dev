# spec-driven-dev

Instructions that let Claude Code take a short, high-level spec to working,
verified code: requirements, then a design, then low-level specs for small
slices, then the build. You write the brief and read the report. Claude asks you
something in between only when a wrong guess would be expensive.

    brief ──> requirements ──> design + slices ──> build slice by slice ──> verify ──> report
    (you)                      spec review         tests after each slice   final review   (you)

## Use it

You need Claude Code, git and Python 3.9 or later.

1. Install it into a project, and commit what it adds (`.claude/` and two lines in
   `CLAUDE.md`):

       ./install.sh /path/to/project

2. Write a brief: who has what problem, what they must be able to do, and any hard
   limits. Half a page is plenty. See the
   [example](https://github.com/datta15/mock-project).
3. In that project, start Claude Code and type:

       /sdd path/to/brief.md

   Where you cannot type a command, ask for it in words: "Use the sdd workflow to
   build path/to/brief.md".

4. If a session ends early, start a new one and type `/sdd resume`. All progress
   is in files.

**How often it stops for you.** At first, only when a wrong guess would be costly.
If you correct a lot, it starts asking you to approve the requirements, and then
the design as well. After two smooth features in a row it drops a stop again. You
can always just say it: "ask me less", or "let me approve the design". Your
corrections are kept in `specs/feedback.json`, so that later features use them.

**Which models it uses.** Start the session on Opus. It writes the specs and builds the hard
parts, and hands ordinary slices and most final reviews to Sonnet, which costs half as much
per token. Haiku only looks things up. Fable is used only if you ask. To change that, say so
("as cheap as possible", "quality first"), or edit the `model:` line of an agent in
`.claude/agents/`.

Skip it for small changes. For a bug fix or a one-file change a normal prompt is
faster, and the instructions tell Claude to say so.

## What is in here

| Path | What it is |
| :- | :- |
| [`skills/sdd/SKILL.md`](skills/sdd/SKILL.md) | The step by step instructions. Start reading here. |
| [`skills/sdd/large.md`](skills/sdd/large.md) | What is added when the brief is too big for one feature |
| [`skills/sdd/findings.md`](skills/sdd/findings.md) | What is added when the result is a measurement or prediction |
| [`skills/sdd/templates/`](skills/sdd/templates) | Requirements, design, slice, report, and the plan of a large product |
| [`skills/sdd/scripts/sdd.py`](skills/sdd/scripts/sdd.py) | Checks that do not depend on Claude's judgment |
| [`skills/sdd/models.md`](skills/sdd/models.md) | Which Claude model does which work, and when to move up |
| [`agents/`](agents) | Two reviewers that start without knowing the builder's reasoning, and a builder for ordinary slices |
| [`docs/research.md`](docs/research.md) | Why it works this way, with sources, and what the trial showed |

## What keeps it honest without you

- **Every step has a gate.** `sdd.py` refuses to go on if a criterion has no slice,
  a criterion has no test, a slice is out of order, or a command fails. It runs
  the test commands itself.
- **Reviews go stale.** Change the requirements after the spec review, or anything
  after the final one, and the gate asks for a new review.
- **The reviewers judge against your brief,** not against the builder's summary.
- **Claude cannot stop half way by accident.** While the workflow is open, a Stop
  hook sends it back to the next step, unless it is waiting for your answer.

The limits: the script proves that a test *mentions* a criterion, not that it is a
good test. That is the final reviewer's job. Nothing here stops a model that sets
out to cheat, so read the report and the diff before you merge.

## Change it

Run the tests after changing the script: `python3 -m unittest discover -s tests`.
When Claude gets something wrong twice, add one line to `SKILL.md`. When a line no
longer changes what Claude does, delete it.
