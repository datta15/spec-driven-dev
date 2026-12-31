# When the result is a finding

Read this when the brief asks for a number, a prediction, a comparison or "does this
work?", and not only for software. Tests show that the program does what the spec says.
They do not show that the finding is true, and the usual mistakes all make it look
better than it is.

## In the requirements, before any result exists

Write a section "How we will judge it" in `requirements.md`, and in `architecture.md` for
a large product:

- the question, the one main measure, and the simple baseline it has to beat (always
  yes, the market's own price, last year's value);
- which data counts, what is left out and why, and how much is needed to tell a real
  effect from luck;
- the rule that turns the result into an answer, including what counts as "no".

Changing any of this after seeing results is allowed only under Changes, with the reason,
and the report says so.

## Data

- Keep the raw data as it was received, with source, time of retrieval and terms of use.
  Everything after that is computed by code and can be repeated.
- Collect once, then work from the copy. Tests use a small recorded sample and never the
  network. Made-up data is for tests only and is named so that nobody can mistake it.
- Look at real records by hand before you write the parser. Count what is missing, late,
  duplicated or cancelled. A source that keeps only winners or survivors is biased.

## Knowing the future

For anything that is tested on the past, this is the guarantee that needs an attack:

- Every fact carries the time at which it became *known*, not the time it is about. One
  single function gives out data "as of" a moment, and nothing else may read the data.
- Attack it: plant records from after the decision and check that they never get
  through. Shuffle the outcomes and check that the advantage disappears.
- A language model has read about the past. It may know how an event ended, whatever
  you show it. Use it only on events after its training data ends, or measure how much
  it knows by asking without evidence, and report both.
- Edited pages, revised statistics and search results show today's version.

## Judging

- Split by time into a part for building and a part for judging. Look at the second part
  once, at the end. Count how many variants you tried and report the number.
- Include all costs, and only trades or actions that were really possible then: price,
  fees, spread, how much could be bought, how long the money is tied up.
- Give a range, not only a value, and show what a few lucky cases contribute.
- "It does not work" is a valid result. Report it as plainly as a good one, and do not go
  on searching for a variant that does.

Add to the final review: the reviewer recomputes the main number from the raw data with
code of its own.
