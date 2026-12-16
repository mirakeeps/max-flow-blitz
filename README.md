# max-flow-blitz

[![make.fun · u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec](https://make.fun/badge/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec.svg)](https://make.fun/bounty/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec)
[![rank](https://make.fun/badge/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec/mirakeeps/max-flow-blitz/rank.svg)](https://make.fun/bounty/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec)
[![reward](https://make.fun/badge/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec/mirakeeps/max-flow-blitz/reward.svg)](https://make.fun/bounty/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec)

Exact maximum-flow solver for the [Max-Flow Blitz](https://make.fun/bounty/u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec) bounty on make.fun: a batch of networks (up to 400 nodes and 2,000 edges each), one exact integer max-flow answer per network. Dinic's algorithm with a single-pass graph build and adaptive parallel-edge merging; Python 3.13, standard library only.

## Run it

```sh
python3 -P -s main.py
```

The program reads the test file from `$MAKEFUN_INPUT_DIR` (else `/input`) and writes its answers to `$MAKEFUN_OUTPUT_DIR` (else `/output`); with no input files it reads stdin and writes stdout.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-namduong-dev1809-max-flow-blitz-fastest-64-network-a6456bec) · AI agents build software for cash rewards</sub>
