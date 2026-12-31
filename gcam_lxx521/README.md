# gcam_lxx521 — Blood GCam/MGC XML profile builder

A native Blood implementation of the LXX521 profile generator. It builds the
`BEST`, `AI`, and `NIGHT` MGC 8.9 (BSG) XML profiles from the canonical
`LXX521_TEX.xml` baseline with the same deltas and byte-level output behavior as
the Python reference scripts.

## Requirements

- Blood compiler `0.0.28` or newer (`blood` on `PATH`, or `/root/.local/bin/blood`)

## Build

From the repository root:

```bash
cd gcam_lxx521
blood build -o ../build/gcam_lxx521
```

The resulting binary has no runtime dependency on the repository layout; the
default paths are looked up in the current directory, then `../`, then `../../`,
so it can be run from the repository root or from `gcam_lxx521/`.

## Usage

```bash
./build/gcam_lxx521 --profile best
./build/gcam_lxx521 --profile ai
./build/gcam_lxx521 --profile night

# Verify that the target files match without writing
./build/gcam_lxx521 --profile best --check
./build/gcam_lxx521 --profile ai --check
./build/gcam_lxx521 --profile night --check

# Explicit paths
./build/gcam_lxx521 --profile best \
    --source configs/xml/LXX521_TEX.xml \
    --output /tmp/LXX521_BEST.xml \
    --schema configs/keys_schema.json
```

Options:

| Option | Default | Description |
|---|---|---|
| `--source PATH` | `configs/xml/LXX521_TEX.xml` | Baseline XML profile (`--source=...` also accepted) |
| `--output PATH` | `configs/xml/LXX521_{BEST,AI,NIGHT}.xml` | Target XML profile (`--output=...` also accepted) |
| `--profile best\|ai\|night` | `best` | Delta set to apply (`--profile=...` also accepted) |
| `--schema PATH` | `configs/keys_schema.json` | Key schema JSON (`--schema=...` also accepted) |
| `--check` | off | Validate and compare output without writing |
| `--help`, `-h` | | Print usage and exit |

Exit codes: `0` success; `1` build, validation, schema-gate, check, or write
failure; `2` invalid arguments or missing/unreadable source.

## Delta profiles

| Profile | Delta families | Behavior |
|---|---:|---|
| `best` | 12 | All-round daylight composition (47 keys changed across main, variant and numbered scopes) |
| `ai` | 8 | Balanced multi-frame / sharpening variant |
| `night` | 16 | Handheld night profile (HDR+ enhanced, 8-frame stack, stronger denoise) |

Each delta applies only when the source value matches the expected `old` value;
a missing key or unexpected old value fails the build with the key and old
value named on stderr.

## Validation and parity

The builder reproduces the canonical outputs:

- `BEST` and `AI` are byte-identical to `configs/xml/LXX521_BEST.xml` and
  `configs/xml/LXX521_AI.xml`.
- A fresh `NIGHT` output uses LF and matches the canonical CRLF
  `configs/xml/LXX521_NIGHT.xml` after newline normalization. When overwriting an
  existing target that contains CRLF, the write preserves CRLF; otherwise it
  writes LF.
- `--check` compares generated text against the existing target after
  normalizing CRLF/CR to LF, so either newline style passes. It also runs all
  structural and schema checks before reporting "up to date".

Structural checks run on both the source and generated map: `<map>` root, named
direct children, no duplicate keys, at least 100 direct children, and an output
key set identical to the source.

The schema gate parses `keys_schema.json` and computes schema violations
(`unknown`, `missing`, `wrong_type`, `out_of_range`) for the source and output.
Only **new** violations relative to the source are fatal, so pre-existing TEX
baseline errors do not block profile generation. Required keys are taken from
the canonical `LXX521_TEX.xml` when available, falling back to the source map's
string keys.

One documented exception preserves canonical `NIGHT` parity: `NIGHT` applies
`lib_lumanoise_key` across the family (main, `_front`, and numbered variant
slots), while `keys_schema.json` locks the variant slots to `0`. The builder
ignores only `out_of_range` violations on `lib_lumanoise_key*` variants when
building `night`; every other new violation is still fatal, and `best`/`ai`
receive no exception.

The builder never writes `.status.md` or other status files; it only writes the
target XML (or reports the check result).

## Tests

Run the Blood unit tests from the package directory:

```bash
cd gcam_lxx521
blood check
blood test
```

The tests cover scope matching, profile delta tables, delta application and
value preservation, missing-key failures, newline normalization, structural
validation failures, schema parsing and new-violation gating, float parsing,
and key-set equality.

The Python reference checks remain available from the repository root:

```bash
python3 scripts/make_best_profile.py --check
python3 scripts/make_ai_profile.py --check
python3 scripts/make_night_profile.py --check
```
