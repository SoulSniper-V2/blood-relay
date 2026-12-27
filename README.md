# Blood Relay

Experiments with the Blood programming language.

**[Bad Apple, but every pixel is a web browser](pixels/README.md).** 1,000 Blood Browsers at once on one 16 GB machine. Chrome filled it at 258.

**Can you trick `blood test` into skipping the wrong test?** @_sneeker_ found a way: swap two function calls whose names are the same length. I did it in 100 places. Blood 0.0.22 (Dec 24) missed all 100 bugs. Blood 0.0.24 (Dec 26) caught all 100, running one test each time. On 40 random edits to Blood's own packages, skipping found the same failures as running everything. [Results, limits and scripts](trick/README.md)

> **Use 0.0.23 or later.** The first experiment, below, is pinned to 0.0.21, which can pass a test against stale compiled code after an edit. Its broken runs were each compared with a clean run and matched, but don't copy that version.

## First experiment: moving test results between machines

**A fresh Linux machine can reuse Blood test results from a different checkout.** I tried it on a color grid and then deliberately broke RGB parsing in [Blood Browser](https://github.com/context-dot-dev/blood-browser).

| Workload | Tests selected | Reused | Executed | Outcome |
| --- | ---: | ---: | ---: | --- |
| Color grid, one wrong swatch | 256 | 255 | 1 | Swatch 112 failed |
| Browser, unchanged source | 2,665 | 570 | 2,095 | Passed |
| Browser, added test | 2,666 | 184 | 2,482 | Passed |
| Browser, RGB patch | 2,666 | 76 | 2,590 | Passed |
| Browser, red and blue swapped | 2,666 | 76 | 2,590 | Same two failures as the clean run |

The last row is the reason for this experiment. A test file can be untouched while code it calls changes. The broken parser made both [the CSSOM test and the typed color test](results/browser/broken-relay.log) fail. [The control without a seed](results/browser/broken-cold.log) failed at the same two assertions.

[Every browser run](results/browser.csv) · [Reproduce the experiment](EXPERIMENT.md) · [Check the results without Blood](scripts/verify.py)

## Who chooses what to run?

Relay packs individual [Blood 0.0.21 verdict records](https://github.com/anomalyco/blood/blob/v0.0.21/compiler/drive/test_run/verdicts.blood) into one deterministic file. Each consumer restores them into a new private store. The stock compiler still selects tests, checks the transitive code and environment keys, executes misses and decides the result. No shared mutable store, branch-name guesses or test filters.

A passing base run produced a 119,570-byte bundle for the browser. The browser needed to execute most tests again. The broken patch took 326.38 seconds in the clean run and 336.39 seconds with a seed. One run per condition, different VMs. There is no reliable browser speedup claim here.

## 100 controlled edits

I moved a 41,848-byte seed to two other Linux machines and compared every patch with a clean run. **25,600 executions became 100 after seeding.** All 50 intentionally broken swatches failed by name. All 50 correct edits passed. The initial 256-test seed run is separate.

| Color grid, 100 trials per arm | Median | p95 |
| --- | ---: | ---: |
| Fresh store | 11.651 s | 13.078 s |
| Original Relay import + test | 0.539 s | 0.950 s |

This is a synthetic best case. The timer includes local import but excludes producing and transmitting the seed. [Paired trials 0–49](results/sweep-1.jsonl) · [Trials 50–99](results/sweep-2.jsonl)

## Would an ordinary archive work?

Yes. I tested the same 100 synthetic single-helper edits with a gzip tar archive of the verdict files. Both arms caught every deliberately broken swatch and accepted the other edits. Median restore plus test time was **362.02 ms with Relay and 362.49 ms with tar**. Relay won 52 pairs. Use the archive if it already fits your workflow.

An earlier importer used durable writes for every temporary row. Replacing them with exclusive writes inside one staging directory cut median local restore from 150.68 ms to 3.78 ms in release builds, versus 5.88 ms for tar. This isolated improvement all but disappeared once the compiler ran. [Measurements, controls and reproduction steps](EXPERIMENT.md) · [Raw results](results)

## Try it on Linux x86-64

Use the [pinned Blood release](https://github.com/anomalyco/blood/releases/tag/v0.0.21) on both machines. With blood on PATH, Python 3 and a native toolchain, run this from the repository root.

~~~bash
bash scripts/demo.sh
~~~

The demo compiles Relay, tests pack/unpack, exercises malformed inputs, deliberately breaks one swatch and checks the failure. A verified expected failure exits successfully.

### Manual steps for separate machines

~~~bash
(cd relay && blood test && blood build relay.main -o ../relay-bin)
bash scripts/fixture.sh producer "$PWD/relay-bin" base
~~~

Copy producer/palette.br to the consumer. Give the consumer its expected SHA-256 from the trusted producer through an independent channel. The following example uses the producer file locally for convenience.

~~~bash
seed="$PWD/producer/palette.br"
digest=$(sha256sum "$seed" | cut -d' ' -f1)
bash scripts/fixture.sh consumer "$PWD/relay-bin" edit "$seed" "$digest"
# Expected to fail a real assertion
bash scripts/fixture.sh broken "$PWD/relay-bin" fault "$seed" "$digest"
~~~

The fixture generates 256 independent color helpers. The edit changes one helper while preserving its output. The fault swaps red and blue in that same helper.

## Scope

Use only reviewed inputs, identical pinned toolchains, private fresh directories and a trusted producer whose complete run passed. Transfer the bundle as a build artifact. Do not take an expected checksum from an untrusted uploader. A digest checks integrity, not authorization. The compiler owns inner record validation. Relay only checks framing, size bounds and key paths. It does not authenticate arbitrary input, share revocations, coalesce work or implement a remote service.

Discard the seed after the batch, especially after a failure. Never restore into a live or previously populated store. Do not use this experiment to gate untrusted contributions. The upstream browser workflow explicitly excludes caches. This experiment runs separately.

Tested using InstaBox credits. MIT · Independent project. No affiliation with Anomaly, Context or Jog.
