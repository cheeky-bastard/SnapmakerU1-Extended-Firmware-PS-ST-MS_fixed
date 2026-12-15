# Maintaining the 2.2.0 branch

**Package: 0.2.0-dev1 | Updated: 2026-12-14**

This branch is separate from `develop` and its 2.0 images. Fetch Paxx read-only,
review the delta from the pinned commit, and update only `2.2.0`. Never push to
Paxx or Justin. No upstream PR is part of this project stage.

## Updating the base

1. Pin the Paxx source and official stock image SHA-256. Extract an immutable
   reference with `./dev.sh make extract`; prepare edits separately.
2. Review native calibration, probing, print-task and motor-compensation changes.
   Regenerate patches only from exact reviewed contexts. Update baseline and
   modified guards together. Retain stock phase suspend/resume, maintenance
   behavior and unrelated fixes.
3. Keep stock MCU images, recovery copies, phase modules and C helper. Verify
   source-lock hashes against the packed image, not only the build directory.
   Do not restore the 2.0 Justin overlay or its `71_phase.cfg`.
4. Run container tests, source-scope checks, nozzle validation and affected
   full builds. AFC also needs persistence/collision tests, its pinned source,
   installer hash and AT32 UI guard. Never enable debug persistence.
5. Record exact build commits, artifacts and remaining hardware acceptance.
   Do not carry 2.0 test counts forward as proof of a 2.2 image.

## Macro updates and migration

Version/date the CFG and update its checksum in both the source lock and build
guard. Retain prior exact-default hashes in the cleanup list. Preserve custom
files and calibration data. New CFGs must keep the stock advanced probing
wrapper, manual confirmation flow and no-save validation behavior.

## multiACE limitation

Paxx 2.2 pins multiACE 2.00. Its activation bind-mounts `extruder_ace.py` over
`extruder.py`, removes the shared-center method and uses a T0-relative frame.
It does not implement `PRESERVE_REFERENCE`. A successful disabled-provider
build cannot establish compatibility. The calibration pre-script rejects
`-multiace` combinations until a provider-specific integration preserves both
the offset frame and calibration API through activation and reboot.

Do not remove that guard merely to get CI green. Review all provider module
mounts and include active-provider tests in any future acceptance.
