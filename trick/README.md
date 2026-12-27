# Can you trick `blood test` into skipping the wrong test?

`blood test` skips a test when nothing it can reach has changed. If that is ever wrong, you get a pass on broken code. So I tried to make it wrong.

## 100 swapped calls

[@_sneeker_ found the way in](https://x.com/_sneeker_/status/2136135089742352477) and [worked out why](https://x.com/_sneeker_/status/2136135289848414714). On 0.0.22, swap two function calls whose names are the same length and you get the old compiled code back. They also saw `blood test` pass on it. I ran that trick on 100 functions, across four versions.

Each edit turns `add(mul(x))` into `mul(add(x))`. The answer changes every time, so one test must fail every time.

| Version | Released (UTC) | Caught, `mul` / `add` | Caught, `multiply` / `add` | Tests run per edit |
| --- | --- | ---: | ---: | ---: |
| 0.0.21 | Dec 23 | 0 / 100 | not run | 1 |
| 0.0.22 | Dec 24 | 0 / 100 | 100 / 100 | 1 |
| 0.0.23 | Dec 25 | 100 / 100 | not run | 1 |
| 0.0.24 | Dec 26 | 100 / 100 | 100 / 100 | 1 |

In my runs the right test did run again, but against stale compiled code. On 0.0.22 the same 100 swaps built from nothing fail 100 / 100, so the compiler was right and the cache was wrong.

Clearing `BLOOD_CACHE_DIR` and the test store is not enough to get a clean build on 0.0.22. There is also a cache under the home folder.

    python3 swap100.py 0.0.24   # expects the release in /data/home/v0.0.24

## 40 random edits to real code

33 of Blood's own packages, 2,567 tests, 0.0.24. Each edit changes one number or operator in one random line.

* 21 of the 40 broke at least one test. The other 19 broke none, with or without skipping.
* Skipping and running everything reported the same failures 40 / 40 times.
* 1,655 tests can be skipped. The median edit reran 22.5 of them, the worst 141.
* The other 912 always run, because they read raw memory, the clock, files or similar.
* Median 24 s with skipping, 43 s running everything. The skipping run went first and paid for compiling, so this undersells it. First run from nothing: 57 to 83 s.
* I then rebuilt all 40 with every cache empty, home folder included. All 40 reported the same failures again. Median 69 s.

Raw data: [results/edits](../results/edits).

## Where it helps less

One package at a time, 14 random edits each. All 42 matched a full run.

| Package | Tests | Rerun per edit |
| --- | ---: | --- |
| color | 37 | 1 to 10 |
| csv | 49 | 2 to 43 |
| toml | 79 | 33 to 77 |

In toml nearly every test goes through the same parser, so nearly every edit reaches it. The film shows color, line 183 of `primaries.blood`: 2 of 37 tests ran and both failed.

Run on InstaBox credits.

The film is a 3D render of that run. `film/` has the Blender scene and the script that adds type and sound.
