# Differences from bash

This page will list, per surface version, every known difference between pelt and bash 5.3.20 in its default mode. It is a skeleton: no surface is implemented, so no difference has been measured yet, and the entries below are the ones already known to need a decision.

An entry stays on this page until it is fixed, and a known difference never turns its test green or leaves the denominator of the reports.

| Entry | Surface | What is known |
|---|---|---|
| `assoc-order` | bash-core-1 | The manual does not specify the order in which an associative array enumerates its keys. Pelt will record bash's observed orders and say plainly which inputs they cover. |
| `locale-limits` | bash-core-1 | The first gates run in the C locale. UTF-8 and invalid-byte behaviour is separate. |
| `regex-engine` | bash-core-1 | `=~` and `BASH_REMATCH` wait for a regular-expression engine audit. |

The surface itself is described in `tests/bash/surfaces/bash-core-1.md`.
