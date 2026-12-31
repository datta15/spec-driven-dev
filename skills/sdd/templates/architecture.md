# Architecture: <<fill: product>>

Holds for every feature. A feature's design.md adds to it and may not contradict it.

## Parts and boundaries

<<fill: the parts, what each owns, and which may call which>>

## Shared interfaces and formats

<<fill: what more than one feature depends on: file formats, protocols, core types, with versions>>

## Guarantees

<!-- The promises that must hold in every state, such as "a confirmed write
survives a crash". Each needs an attack: a test that tries hard to break it. -->

| # | Guarantee | How it could break | Attack that runs with the tests |
| :- | :- | :- | :- |
| G1 | <<fill>> | <<fill>> | <<fill>> |

## Quality limits

<<fill: speed, size and platform limits, with numbers and how they are measured>>

## Decisions

| Decision | Reason | Rejected alternative |
| :- | :- | :- |
| <<fill>> | <<fill>> | <<fill>> |
