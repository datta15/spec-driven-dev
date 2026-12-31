# Decision log

Choices made while the workflow was developed, newest last. "By" says whose
choice it was. Everything marked Claude can be changed: say so.

| # | When (UTC) | Choice | Why | By |
| :- | :- | :- | :- | :- |
| 1 | 31 Dec 09:58 | Stop for the person only when a wrong guess is costly | Minimal interaction | Datta |
| 2 | 31 Dec 10:00 | Add checkpoints when there is a lot of feedback, drop them when it is calm | "Start with low input but add more if I have a lot of feedback" | Datta |
| 3 | 31 Dec 10:05 | A lot means 3 corrections in a feature, or 2 that cause rework. Calm means 2 features in a row with at most 1 | A first guess, in one place in `sdd.py` | Claude |
| 4 | 31 Dec 10:05 | Claude may start the workflow itself when asked in words | Cloud sessions cannot always type `/sdd` | Claude |
| 5 | 31 Dec 10:20 | The installer adds two lines to `CLAUDE.md`, and `SKILL.md` says what to do when it is opened by hand | In the first fresh session the skill was not listed | Claude |
| 6 | 31 Dec 10:20 | Trials: easy is a tiny converter, medium changes the existing splitbill, hard is a booking website | Each tests something new: not overdoing it, working in existing code, and a project that must be split up | Claude |
| 7 | 31 Dec 10:16 | Merge into both main branches when something is ready | "You can merge into the two repos" | Datta |
| 8 | 31 Dec 10:20 | Spell out a short path for small jobs: branch, tests, hostile input, assumptions in the commit message | The easy trial rightly skipped the specs, but had to guess what still applied | Claude |
| 9 | 31 Dec 10:20 | New scale. Medium is: shared offline notes, a small language, a mini database, a multi-user spreadsheet, a job scheduler | "Use these as medium category". Replaces choice 6 | Datta |
| 10 | 31 Dec 10:22 | Add a plan level above the feature: roadmap, architecture with guarantees, a review before the build and one of the whole product at the end | The medium projects do not fit into one feature | Claude |
| 11 | 31 Dec 10:22 | Every promise such as "nothing gets lost" needs an attack: random input, a trusted model to compare with, failures caused on purpose | Examples cannot show that something never happens | Claude |
| 12 | 31 Dec 10:22 | Features are built one after another in one session, not in parallel | Parallel builders need interfaces that are already right. Look at this again after the trials | Claude |
| 13 | 31 Dec 10:22 | The hard trial is a WebAssembly runtime that compiles to machine code | Clearly harder than the medium five, and an official test suite judges it, not Claude | Claude |
| 14 | 31 Dec 10:22 | Easy trials are merged into mock-project's main. Each large trial stays on its own branch | Seven products in one folder would get in each other's way | Claude |
| 15 | 31 Dec 10:23 | The very hard project is a prediction market investor, built with this workflow after the hard trial | Picked from Datta's own idea | Datta |
| 16 | 31 Dec 10:37 | Do not run the test commands again when no code has changed. A detail may move between slices. A second look at a changed requirement judges only the change | Notes of the link checker trial | Claude |
| 17 | 31 Dec 10:45 | Up to five review rounds while the findings get rarer. Ask after three only if the same problem returns | The database plan took five rounds, and every round found a real way to lose data | Claude |
| 18 | 31 Dec 10:45 | Check protocols with a small model that tries every order of events, before the review | Same trial: the reviewer found the bad orders one at a time | Claude |
| 19 | 31 Dec 11:25 | Reviewers sort findings by the cost of finding out later. Only expensive ones block, cheap ones become tests | The notes plan took 9 review rounds and the scheduler's first feature 6. The late rounds each found one rare case that a test would have found | Claude |
| 20 | 31 Dec 11:25 | The tool refuses the next slice until the last one is committed | Two trials built five slices in one go | Claude |
| 21 | 31 Dec 11:50 | For existing code, record the old behavior before changing it, and compare old with new | What protected the existing splitbill commands best, and was the builder's own idea | Claude |
| 22 | 31 Dec 11:50 | From the second round on, the final reviewer checks the fixes and what changed, not everything again. Harmless results of implausible input do not block | Splitbill trips spent 57 of its 84 minutes in four final reviews, three of them about one odd input | Claude |
| 23 | 31 Dec 11:50 | If the person is away, decide, and put the choice at the top of the report. Steps that cannot be undone still wait | The rules only knew "stop and ask" | Claude |
| 24 | 31 Dec 12:20 | Two review rounds are normal. After that, what breaks no guarantee, no data and no main use goes to a backlog. Replaces 17 | After about two hours (one for the spreadsheet) four of the five medium trials were still on their first feature. The database had spent five final reviews mostly on the last digits of printed numbers, and the spreadsheet plan took 12 rounds, 8 of them on one clever algorithm | Claude |
| 25 | 31 Dec 12:20 | Smaller features (5 to 15 criteria), a shorter architecture, all features before any is perfect | Same | Claude |
| 26 | 31 Dec 12:20 | Give the running trials the new rules now instead of letting them finish with the old ones | They stop at 15:30, and the new rules need a test too. The trials become less clean as a comparison | Claude |
| 27 | 31 Dec 12:25 | Add rules for projects whose result is a finding: decide how to judge before looking, no knowledge of the future, costs, a judging part used once | The prediction market investor is one, and nothing in the workflow covered it. Written from general practice, not yet from a trial | Claude |
| 28 | 31 Dec 19:15 | Push after every slice, commit only after the tool says PASSED, prepare the next step in a second working copy during a review | Notes of the scheduler trial, and the usage limit that cut off every trial twice | Claude |
| 29 | 31 Dec 19:30 | Go wide first: a thin version of everything the brief names, then depth | The database never reached joins, and the language has four features with specs and no code. Both builders asked for this rule | Claude |
| 30 | 31 Dec 19:30 | Test commands must pass in a fresh clone and on a busy computer. Reviewers save as they go. An attack may not share the logic of the product | Running the trials' tests again: one needed a folder that only the builder had, and two had tests that failed under load. A review was lost to the usage limit | Claude |
| 31 | 31 Dec 19:30 | Do not restart the unfinished medium and hard trials | The time is over, and six large builds at once used up the usage limit twice | Claude |
| 32 | 31 Dec 23:50 | Use a suitable model for each task to balance quality with cost | Datta asked for it | Datta |
| 33 | 31 Dec 23:50 | Opus for specs, spec reviews, hard slices and the reviews that guard something costly. Sonnet for ordinary slices and other final reviews. Haiku only for looking things up | The comparison in [research.md](research.md): Sonnet built as well as Opus and reviewed at least as well, Haiku did neither | Claude |
| 34 | 31 Dec 23:50 | Move a slice up to Opus after two failed checks. Never pick Fable without being asked | A cheap model that is corrected often is not cheap. Fable costs twice as much as Opus | Claude |
