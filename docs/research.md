# Why it works this way

Researched and tried out on 31 December 2026.

## What the sources say, and what follows from it

| Finding | Source | What we do |
| :- | :- | :- |
| Requirements, then design, then tasks, is the shape that the common tools share. | [Böckeler on Kiro, spec-kit and Tessl][1], [GitHub spec-kit][2] | The same three levels. The lowest is a slice: a spec for one runnable step. |
| Tools often produce far too much text. One turned a small bug into 4 user stories and 16 acceptance criteria. Reviewing it was more tedious than reviewing code. | [Böckeler][1] | Small work skips the workflow. Four documents, no repeated content. |
| Agents ignored parts of long specs, and rebuilt classes that already existed. | [Böckeler][1] | Existing code goes into Context first. Facts are checked by a script. |
| Written instructions are followed most of the time. Only hooks and scripts are followed every time. | [Claude Code best practices][3] | Gates and a Stop hook for what must hold. Prose for judgment. |
| Wrong technical detail in an early spec cascades into the build. | [Anthropic, harness design][4] | The design fixes interfaces, not function internals. |
| A model judges its own work too kindly. A separate, sceptical reviewer is easier to get right. | [Anthropic, harness design][4] | Two reviewers with a fresh context. The builder may not write reviews. |
| Reviewers who are asked for problems always find some. | [Claude Code best practices][3] | Only a wrong or untestable result blocks. |
| Long runs fail by doing everything at once, by declaring victory early, and by leaving the next session without notes. | [Anthropic, long-running agents][5] | One slice and one commit at a time, state in a JSON file, `/sdd resume`. |
| Tests that match a wrong spec only prove that the code matches the spec. | [Spec-driven development, arXiv 2602.00180][6] | The final review goes back to the brief, which is never edited. |
| Have a second agent look for flaws in a spec before you build. Remove prose that only restates the code. | [O'Reilly Radar][7] | The spec review. Each level links to the one above and does not repeat it. |

There is little hard evidence on how much this helps. The arXiv paper quotes an
error reduction of up to 50% with specs refined by people, and calls the studies
early. Separate reviewers also cost time and tokens: in Anthropic's experiment a
full setup cost over 20 times as much as a single run, which is one more reason
to skip this for small work.

## What the trial showed

The brief was half a page for a bill-splitting command line tool. The result is in
[mock-project](https://github.com/datta15/mock-project), with every review.

| Round | Result |
| :- | :- |
| Spec review 1 | Failed. The specs disagreed on whether a share of 0.00 is valid. Built as written, one accepted expense could have locked the user out of their data. |
| Spec review 2 | Failed. "ana" and "Ana" in the same command would have become two people. |
| Spec review 3 | Passed. |
| Four slices | Each passed its gate after its tests had been seen to fail. |
| Final review 1 | Failed, with all tests passing. Saving changed the file permissions, and a display error looked like a refusal although the expense was stored. |
| Final review 2 | Failed. The report promised more about shared files than the code did. |
| Final review 3 | Passed. |

So the reviewers found real problems that the tests did not. The trial also
changed the workflow:

- From the second round on, a reviewer gets the previous review. The second review
  started over and found new things, so rounds did not converge.
- Reviewers write their own files. Copying their replies was slow and could be
  used to edit them.
- "Withdraw the promise instead of building more." The second final review led
  towards features that nobody had asked for.
- The slow test commands run only after the quick checks pass.

After the trial, the checkpoints became adaptive: they start low and grow with the
amount of feedback. The rule (three corrections, or two that cause rework) is a
first guess, not a measured value.

## Further trials, each in a fresh session

**Easy: CSV to Markdown table.** Three minutes. The session found the workflow
through `CLAUDE.md`, judged the job too small for it, and delivered one script with
10 tests. That was the right call. It found its worst bugs by trying hostile input,
which is now part of the short path.

**Easy: link checker for notes.** The first run by a session that had never seen the
workflow. It took about half an hour, needed nobody, and passed every gate: spec review in 3 rounds,
final review in 2. The final review found four kinds of links that were silently
missed although all tests passed. The skill and the reviewers were not listed in
that session, so it worked from the files, and general agents played the reviewers.
Its notes led to six small clarifications, and to not repeating a test run when no
code has changed.

**Easy: trips for splitbill, a change to existing code.** 84 minutes, five slices, 81
tests, old tests untouched. Final review took 57 of those minutes in four rounds, all
about one unlikely input that the new options had taken away. The builder first
withdrew the promise, and the reviewer rightly refused, because the promise came from
the brief. Recording the old behavior first protected the known commands best. It is
now part of step 1.

**Medium and hard: six large products.** All ran in fresh sessions with nobody to ask.
Each had about three hours of work, because the account's usage limit stopped them at
about 12:45 and again at 14:57 UTC. **None is finished.**

| Trial | Finished features | Also built, not through its final review |
| :- | :- | :- |
| [Mini database](https://github.com/datta15/mock-project/tree/claude/mini-database) | 2 of 6: tables, transactions | Constraints and indexes. No joins or grouping yet |
| [Shared offline notes](https://github.com/datta15/mock-project/tree/claude/project-thread-6dpy3w) | 2 of 6: live notes, offline | Sharing |
| [Programming language](https://github.com/datta15/mock-project/tree/claude/plum-language) | 3 of 7: first programs, whole language, clear errors (two of them with open findings in the backlog) | |
| [Job scheduler](https://github.com/datta15/mock-project/tree/claude/project-thread-v25e1q) | 3 of 6: cluster, running again, timing | |
| [Spreadsheet](https://github.com/datta15/mock-project/tree/claude/project-thread-f3274n) | 1 of 6: live grid | Rows, columns and undo; calculation |
| [WebAssembly runtime](https://github.com/datta15/mock-project/tree/wasm-runtime) (hard) | 1 of 6: runs C programs as machine code | Containment |

What they showed:

- **Polishing was the biggest problem.** After about two hours (one for the spreadsheet) four of the five
  medium trials were still on their first feature. The spreadsheet plan took 12 review rounds.
  With two rounds and a backlog, four of them finished a feature in the next 26 minutes, partly
  because open findings could now be deferred.
  The hard trial started with the new rules: 2 rounds for its plan, 1 for its first spec,
  1 for its first final review.
- **Attacks found more than reviews did**, and faster: comparing with SQLite, killing
  processes, random edits by several users.
- **Reviews found what the attacks could not see:** a removed person could get back into
  a shared note, and the attack repeated the same wrong rule.
- **Too deep too early.** Even with the new rules, time went into the first features.

I ran the tests of all six branches again at the end. The scheduler, language and
spreadsheet passed. The database passed after creating a folder that its test script
expects. In the notes app and the WebAssembly runtime 1 and 2 tests failed
while other suites ran beside them, and passed when repeated alone.

## Which model for which task

Tried on 31 December 2026 with the link checker, whose specs, tests and known faults were
already there. Every run got the same text and a copy without the later history. Six runs
used one model each.

**Building all four slices from the finished specs**, then checked with the original
builder's 35 tests, which the runs had not seen. Differences in wording, and two cases that
every run got wrong, are not counted.

| Model | Time | Own tests | Faults in behavior | Price per token, Opus = 1 |
| :- | :- | :- | :- | :- |
| Haiku 5.5 | 9.3 min | 52 pass | 4: an HTML image and a link definition missed, an existing file reported, 9.6 s where 5 s is the limit | 0.025 (0.125 above 100,000 tokens of input) |
| Sonnet 5.6 | 4.2 min | 31 pass | 0 | 0.5 |
| Opus 5.6 | 7.8 min | 45 pass | 0 | 1 |

**Final review of the version that had four known kinds of missed links:**

| Model | Known kinds found | Also found |
| :- | :- | :- |
| Haiku 5.5 | 0 of 4 | |
| Sonnet 5.6 | 4 of 4 | A line of stars after a code block made the program hang, which nobody had seen |
| Opus 5.6 | 3 of 4 | A quoted fence inside a fence hides links |

All three wrote PASS, because they put these findings in the backlog. So the builder now
has to read the backlog too, and a hang or a silent wrong result with input that people
really have counts as blocking.

After that, the `slice-builder` agent built slices 01 and 02 on Sonnet in 2.8 minutes,
through the tool and with one commit each.

What follows: [`models.md`](../skills/sdd/models.md). It also rests on Anthropic's own advice
to [start with Opus for complex work and use Sonnet for well-scoped tasks][8], and on how
Claude Code [picks the model of an agent][9]. **How far to trust this:** one small project,
one run per model, and the specs were good. I could not see the split of tokens per run, so
the saving in money is not measured, only the price per token. Spec reviews were not compared.

### Not tested yet

- A large product from start to end. The product review has never run.
- `findings.md`, the rules for projects whose result is a measurement or a prediction.
- The last changes (go wide first, and choices 28 to 30 in the
  [decision log](decisions.md)).
- The skill loaded by name, and the Stop hook, in a live session. Sessions that attach the
  repository late work from the files, where no hook runs.
- Model choice on a whole project, and its real saving. Hard slices on Sonnet.
- Checkpoints that adapt to feedback, with a real person giving it.
- Whether all this beats a plain prompt. No trial was built both ways.

[1]: https://www.martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html
[2]: https://github.com/github/spec-kit
[3]: https://code.claude.com/docs/en/best-practices
[4]: https://www.anthropic.com/engineering/harness-design-long-running-apps
[5]: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
[6]: https://arxiv.org/abs/2602.00180
[7]: https://www.oreilly.com/radar/the-right-amount-of-spec-for-agentic-development/
[8]: https://code.claude.com/docs/en/costs
[9]: https://code.claude.com/docs/en/sub-agents
