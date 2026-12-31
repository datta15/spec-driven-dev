# Which model does what

Cost follows the price of the model, the number of tokens, and how often work is redone.
A cheap model that has to be corrected twice is not cheap. The strong model decides what
to build. A cheaper one can build it, because the specs are precise and the tests notice
when it goes wrong.

| Work | Model | Why |
| :- | :- | :- |
| Requirements, architecture, design, slices | `opus`, normally the session itself | A mistake here is copied into everything after it |
| Spec and roadmap review | `opus` | Same |
| Building an ordinary slice | `sonnet`, agent `slice-builder` | The spec and the tests hold it in place |
| Building a hard slice (see below) | `opus` | The tests may not notice a subtle mistake |
| Final review of a feature | `sonnet` | It runs the program and compares |
| Final review if the feature carries a guarantee, or handles money, private data or access; product review; a finding | `opus` | The last check on what is costly to get wrong |
| Finding places in the code, summing up long logs or pages | `haiku` | Easy to check, and it keeps long text out of your context |

**A slice is hard** if it holds a guarantee from `architecture.md`, a protocol, concurrency,
crash safety, a parser for a language, numerical code, or speed that needs a clever
algorithm. Also if you could not fix its interfaces in `design.md`, or a mistake could pass
its tests. Everything else is ordinary: commands, forms, storage through a library, output,
wiring. Write the choice into the slice as `Builder: sonnet` or `Builder: opus`.
`sdd next` repeats it.

## Handing over a slice

- Start `slice-builder` with the feature folder and the slice numbers, and nothing that is
  not in the specs. If it needs more explanation, the slice is not finished: add it there.
- **Give one builder all ordinary slices that follow each other.** Every new agent has to
  read the specs and the code again. It still finishes and commits them one at a time.
- **Build it yourself** if handing over is more work than the slice: a few dozen
  lines, or code that you have just read. If the slice says `opus` and you run on Opus, build
  it yourself too.
- Only one builder works in a working copy, and you change nothing there meanwhile.
- When it returns, run `git status` and `sdd next`, read the diff, and use the result once by
  hand. Its report is a claim, not evidence. Tests that were weakened, skipped or that repeat
  the code are the first thing to look for.

## Moving up and down

- **Two failed `slice-done` runs, or a wrong result in the diff: move up.** Give the slice
  to Opus with the failure, and change its `Builder:` line. Do not try a third time on the
  same model. If Opus fails too, suspect the spec.
- If two slices of a kind had to move up, start the rest of that kind on Opus.
- If the final review finds blocking faults in what a builder made, let Opus fix them.
- Haiku does not write product code, tests or reviews. Check what it finds before you
  build on it.
- **Fable is only for when the person asks.** It costs twice as much as Opus. If Opus is
  stuck on something that matters, you may suggest it in your question.

## If things are different here

- What the person says about models or cost comes first, also in `CLAUDE.md`. "As cheap as
  possible" means Sonnet for ordinary specs too. "Quality first" means Opus for everything.
- The model of each agent is the `model:` line in `.claude/agents/`. For one start, the
  `model` parameter wins over it.
- If the session itself runs on a cheaper model, start Opus agents for the rows above that
  need it. You cannot change your own model, and you should not ask for it in the middle.
- If a model is not available, the agent runs on the model of the session. Go on.
- An agent you start by hand from its file does not know its `model:` line. Pass it yourself.
