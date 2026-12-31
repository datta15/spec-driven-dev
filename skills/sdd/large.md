# Products that need several features

Read this when step 0 says "too big". You plan the whole once, then take the
features one at a time through steps 1 to 4 of `SKILL.md`, and check the whole
again at the end.

## Plan

Run `sdd plan --brief <path>`. It creates these files in `specs/`:

- `architecture.md`: only what more than one feature depends on. Parts, shared
  formats and interfaces, guarantees, limits.
- `roadmap.md`: the features in build order.

How to cut the roadmap:

- After every feature the product runs and does something a user wants. The first
  one is the thinnest whole product, not a foundation layer.
- Second comes whatever could prove the architecture wrong. That is usually the
  hardest guarantee in the brief, not the biggest feature.
- Aim for features of 5 to 15 acceptance criteria. Split what is larger. The first one
  should be small: a big first feature delays everything that could prove you wrong.
- Every statement in the brief is assigned to a feature or listed as cut.
- **Go wide first.** Everything the brief names by name comes early in a thin but real
  version. Depth, extras and speed beyond what the brief asks come after that, as features
  of their own. A user can do more with six thin features than with two perfect ones.
  With a deadline, plan to have them all by about two thirds of the time.
- Write the specs of a feature when its turn comes, not all of them ahead.
- If there is a deadline, put what matters most to the person first, so that
  stopping early still leaves a useful product. Never skip a gate to be faster:
  cut features from the end and say so.

**Guarantees need an attack.** Words like "never", "always", "nothing gets lost",
"even if" and "at the same time" are promises about every state, and a handful of
examples cannot show them. For each one, write an attack into `architecture.md`, and
build it in the first feature that depends on the guarantee:

- Compare with something you trust: a slow and simple model of the same behavior,
  an existing program, or an official test suite. Prefer one you did not write.
- Make the input with a seeded random generator, and print the seed on failure.
- Cause the failure on purpose: kill the process at every write, drop, repeat and
  reorder messages, run operations at the same time.
- The check must not repeat the logic of the product. If both contain the same wrong rule,
  the attack passes.
- Prove that the attack works: break the code once by hand and see it fail.
- Keep a short run in the test command, and a longer one as a separate command that
  you run before the final and the product review.

**Test a protocol before you describe it.** If a guarantee depends on the order of
events between processes, machines or crashes, do not argue about it in prose. Write
a small throwaway model of the steps, let it try every order of a few events, and
fix the design until it holds. That takes minutes, finds what several rounds of review
find one at a time, and often becomes the first version of the attack. From then on the
model decides whether the steps are right, not a review on paper.

**Keep `architecture.md` short.** Two or three pages. It names the choice and the
guarantee. How a part works inside belongs in the design of the feature that builds it.

**Roadmap review.** Start `spec-reviewer` with the `specs/` folder path, the words
"roadmap review", and the file to write, `specs/reviews/roadmap-N.md`. Run
`sdd review roadmap --file <that file>`, and fix and repeat like a spec review.

## Build

For each feature in turn: `sdd init <name>`, then steps 1 to 4 of `SKILL.md`. The
brief is copied for you. The feature answers only for its own roadmap entry. Its
`design.md` refers to `architecture.md` and does not repeat it.

- Put its tests in a folder of their own, such as `tests/<name>/`, and register that
  with `--test-paths`, because every feature has an AC-1.1. The test *command* still
  runs everything.
- When the test command takes longer than about a minute, make it run in parallel or
  move the long attacks to the separate command.

Between two features, look up from the details:

1. Use the whole product for a few minutes, like a user would.
2. Is the architecture still right? If not, change it now, and list the change
   under Changes in the roadmap. Later it only gets more expensive.
3. Is the rest of the roadmap still the best order? Change it if not.
4. Pay back what the last feature left messy, in a commit of its own.
5. Take from `specs/backlog.md` what has become urgent. The rest waits.

If a change to the architecture breaks a finished feature, its tests show it. Fix it
as part of the current feature. You do not need to reopen the old one.

## Finish

When every feature is done, work through `specs/backlog.md`: what users would notice
first, then the rest while there is time. What stays goes into the report as known limits.

When `sdd next` asks for the product review: write `specs/report.md` from the report
template, and run the long attacks. Then start `implementation-verifier` on `opus` with the
`specs/` folder path, the words "product review", and the file to write,
`specs/reviews/product-N.md`. Run `sdd review product --file <that file>`. The work
is done when `sdd next` prints `[product] DONE`. Then do step 5 of `SKILL.md`, once
for the whole product.
