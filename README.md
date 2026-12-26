# Blood Relay

Can an empty Linux machine inherit useful test results from a different checkout without copying a compiler workspace?

Relay packs individual [Blood 0.0.21 verdict records](https://github.com/anomalyco/blood/blob/v0.0.21/compiler/drive/test_run/verdicts.blood) into one deterministic file. Each consumer restores them into a new private store. The stock compiler still selects tests, checks the transitive code and environment keys, executes misses and decides the result. No shared mutable store, branch-name guesses or test filters.

This is an experimental CLI for disposable, trusted jobs. The unit of reuse is a previous eligible pass. A small transfer can still leave compilation and most of the execution time intact.

## Try it on Linux x86-64

Use the [pinned Blood release](https://github.com/anomalyco/blood/releases/tag/v0.0.21) on both machines. Run the following from the repository root with blood on PATH.

~~~bash
(cd relay && blood test && blood build --dev relay.main -o ../relay-bin)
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

MIT · Independent project. No affiliation with Anomaly, Context or Jog.
