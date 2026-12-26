# Reproducing Blood Relay

## What this measures

Blood 0.0.21 knows when a previous test pass can be used again. [Its runner](https://github.com/anomalyco/blood/blob/v0.0.21/compiler/drive/test_run/verdicts.blood#L1-L11) keys these records on the code reached by each test and the applicable execution context. [Eligibility](https://github.com/anomalyco/blood/blob/v0.0.21/compiler/query/close/test_schema.blood#L9-L39) depends on compiler facts, including effects. Host-dependent tests must still run. The runner may also reject a result because of the engine, ABI, toolchain or request. See [the original helper-edit regression test](https://github.com/anomalyco/blood/blob/v0.0.21/compiler/drive/test_run/verdicts_tests.blood#L56-L96).

The intervention here is moving just those records, under 120 KB in this experiment, to another machine. No source hashing by Relay, complete build outputs, mutable checkout databases or test skipping logic. A tar archive of the same files is an important control. The broader problem has [an open proposal](https://github.com/anomalyco/blood/issues/6522). [VEIN](https://github.com/207studio-oss/vein) addresses whole commands. Its documentation describes storing a test command after all verdicts were reused. We did not benchmark VEIN.

## Environment and timing

Eight independent InstaBox Linux guests, each 16 vCPU, 32 GiB RAM, Debian 13 x86-64. Blood 0.0.21, compiler ID ecd70744, store vintage 84dcf744. The release digest is checked in [setup.sh](scripts/setup.sh). Independent experiment using InstaBox credits. No production workloads or private runner data. [The upstream workflow](https://github.com/context-dot-dev/blood-browser/blob/e72029e9b8ef8f7576f8c5a5c032eb6be3951b72/.github/workflows/pr-tests.yml#L15-L17) expressly excludes caches. Leave it that way.

A clean run here starts with a new workspace store. Installed dependencies, OS buffers, compiler binaries and host caches may exist. Guest scheduling, hardware placement and concurrent load vary. The browser timings are **one observation per condition**. Compare correctness, not providers. The synthetic trials vary the edit and reuse the guest, so they are not independent machine samples.

## Browser recipe

Use disposable hosts with no secrets. On each, from this repo, run the following once. It installs packages with sudo and writes to HOME, so keep it off a regular workstation.

~~~bash
bash scripts/setup.sh
~~~

Use one unmodified guest to produce the artifact. Check a complete passing receipt before publishing any seed. Here and below, build the tool separately from the timed run.

~~~bash
(cd relay && blood build relay.main -o "$HOME/relay-bin")
bash scripts/run.sh cold
grep '^ok listed' "$HOME/cold.log"
"$HOME/relay-bin" pack "$HOME/browser/.blood/store-main" "$HOME/seed.br"
sha256sum "$HOME/seed.br"
bash scripts/run.sh warm
BLOOD_NO_VERDICT_CACHE=1 bash scripts/run.sh no-verdict
~~~

Use separate guests for each consumer and clean control, under the same checkout path. Copy the seed and trusted executable to the consumers. In both arms apply one variant from base, rgb, broken or extra before running tests.

~~~bash
python3 scripts/edit.py "$HOME/browser" broken
# Clean control only
bash scripts/run.sh cold
~~~

On the paired consumer, instead of the last command, set EXPECTED to the independently trusted SHA-256 value.

~~~bash
echo "${EXPECTED:?}  $HOME/seed.br" | sha256sum -c -
"$HOME/relay-bin" unpack "$HOME/seed.br" "$HOME/browser/.blood/store-main"
bash scripts/run.sh relay
~~~

Broken intentionally exits 1. Compare exact failure lines in both logs. Browser timings cover the test command including planning, compilation and execution. They exclude provisioning, package fetch, bundle preparation, transfer and import. These are not submit-to-green times.

* **base** uses [c9243620](https://github.com/context-dot-dev/blood-browser/tree/c924362044dcb359e5f019eed9d89eaba9034325).
* **rgb** overlays the three changed Blood source paths from [b7ad4d92](https://github.com/context-dot-dev/blood-browser/blob/b7ad4d92f334c493ccadc6805254489ceaa4466c/pkg/engine/web/css_tests.blood#L52). This isolates the source delta.
* **broken** swaps red and blue in that patch's fast path. The checks compare the named failing assertions in the compact receipts. Successful single-case tests have only aggregate counts in this output.
* **extra** appends a tiny independent arithmetic test. The first attempt accidentally used untyped integer literals. Both arms refused the test. Those logs remain as invalid. The corrected run used explicit u64 suffixes on the same two guests after moving both the old workspace store and host object cache aside.

The producer created a 119,570-byte seed. Original executable and records came from the initial version in commit 6223439. The repeated run with verdict reads disabled refreshed two records with different VM-to-native cutover reasons. We verified round trips against both the original frozen copy and the refreshed store separately. Do not compare an old bundle to a live database after new writes.

## Synthetic experiment

Generate a 16 by 16 palette, with one test per independent color helper. Even edits swap red and blue and must fail. Odd edits return the same color using a different expression. Multiplication by 73 modulo 256 selects distinct helpers. The small program intentionally favors independent tests. The browser is a counterexample to extrapolating this hit rate.

~~~bash
bash scripts/fixture.sh producer "$PWD/relay-bin" base
seed=$PWD/producer/palette.br
sha256sum "$seed"
tar czf palette.tgz -C producer/palette/.blood/store-main k2-verdicts
sha256sum palette.tgz
~~~

Copy these artifacts to the other guests. Set the two hashes from a trusted source. The tar input must be a known local archive of only these records. The script extracts it with ordinary tar. Use normal Python with assertions enabled.

~~~bash
python3 scripts/sweep.py palette.br "$SEED_SHA256" ./relay-bin 0 100 > sweep.jsonl
COMPARE_TAR=palette.tgz TAR_SHA256="$ARCHIVE_SHA256" \
  python3 scripts/sweep.py palette.br "$SEED_SHA256" ./relay-bin 0 100 > paired.jsonl
python3 scripts/negative.py palette.br ./relay-bin
~~~

The original clean comparison split the range into 0–49 and 50–99 on two guests. The tar comparisons used a third guest with the same edits. Each trial generates source and creates an empty directory before starting the monotonic timer. Timing includes opening local artifacts, restore, compiler invocation and receipt capture. It excludes outer digest verification, transfer and seed creation. The scripts alternate ordering in blocks of two to balance passing and failing cases. A clean arm lacks verdict rows. Tar and Relay both supply exactly the same candidate rows.

[versus.jsonl](results/versus.jsonl) uses the original dev build. [fast.jsonl](results/fast.jsonl) uses the revised release build. [restore.csv](results/restore.csv) isolates extraction including process launch and output directory creation, with byte comparisons outside the clock. The original dev binary is relay-bin, its release build is optimized and the revised release is fast. The archive is gzip-compressed. Build both original binaries from commit 6223439 with and without --dev. Then run the following on one machine.

~~~bash
python3 scripts/restore_bench.py palette.br palette.tgz ./relay-bin ./optimized ./fast
~~~

The original importer used a durable file replacement per row. The new importer writes each file exclusively inside private scratch space, then renames the directory once. It trades crash durability for speed on disposable stores. Discard interrupted outputs. Multiple writers, persistent caches, cross-project sharing, cross-version reuse and untrusted producers are out of scope.

## Audit without a VM

~~~bash
python3 scripts/verify.py
python3 scripts/summarize.py results/browser
~~~

The first check verifies exact failed swatch identities, pass counts, hit counts and exit codes, then reports the median and nearest-rank p95. The second compares the browser receipts and the named failures. The negative tests separately cover a damaged local verdict, an evicted row and forced re-execution. [check.py](scripts/check.py) verifies byte identity, malformed bundle handling and refusal to overwrite a store. None of these tests proves that every possible cache hit is sound.
