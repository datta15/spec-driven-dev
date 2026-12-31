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
| 8 | 31 Dec 10:25 | Spell out a short path for small jobs: branch, tests, hostile input, assumptions in the commit message | The easy trial rightly skipped the specs, but had to guess what still applied | Claude |
