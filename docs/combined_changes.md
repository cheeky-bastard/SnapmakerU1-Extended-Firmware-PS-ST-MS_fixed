# Changes on the 2.2.0 branch

**Package: 0.2.0-dev1 | Updated: 2026-12-14**

| File or area | Change |
| --- | --- |
| Paxx tree and `vars.mk` | Start from `1721d0f95fc73fccba9a3cbe8dbccb5b8fd2924d`, stock 2.2.0.262; retain upstream fixes and GD32 handling |
| `01-native/.../01_independent_tool_offsets.patch` | Rebase the three calibration files; preserve stock phase probing cleanup and maintenance-mode save checks |
| Native pre/post scripts | Pin the actual 2.2 baseline/output hashes and block the incompatible multiACE combination |
| `70_tool_offsets.cfg` | Revision 0.1.2 uses stock advanced ring probing for compensation suspend/resume; same manual workflow and sampling counts |
| Macro migration script | Retire only exact unmodified CFG 0.1.1; customized CFGs remain preserved |
| `03-mixed-nozzle/` | Rebase the narrow diameter-check removal; preserve 2.2 replenishment, material and volume validation |
| Stock phase modules, MCU images and C helper | Preserve unchanged; omit Justin's overlay, replacement binaries and `71_phase.cfg` |
| `force-cleanup.sha256` | Retain the old exact phase-default hash for migration away from the 2.0 bundle |
| AFC clone, installer adapter and startup hook | Retain pinned source and normal persistence; preserve current Paxx metadata patches and GD32 guard |
| multiACE | Preserve upstream 2.00 files but block combination with this calibration mod: activation replaces the native implementation and offset frame |
| Version/logo scripts | Retain feature-based boot labels |
| CI and `tools/verify_combined_22.py` | Build base/AFC images, verify packed native scope and stock motion/MCU payloads; no upstream deployment |
| Documentation/source lock | Separate branch policy, stock-compensation instructions, migration and explicit compatibility limits |

No printer was connected to or changed during this port. No old firmware
binaries, device data, images or credentials are committed.

## Historical 2.0 record

The following record belongs to the separate 2.0 package. Its phase source,
tests, four-way split and release results are not evidence for 2.2 compatibility.

# Combined package change record

## 0.1.0-dev4 â€” 2026-11-30

- Advance only the phase-source pin from `8825a2c` to `d41714f`, Justin's merged PR #7, fixing Y calibration measurement and correction-table polarity. Stock 2.0.0.205, the packaging source base, AFC pin and other mods remain unchanged.
- Add the 107-test upstream phase suite as a required pre-build job, including the two electrical-polarity cases. Publish phase-test-results.json and check the corrected phase_calibrate.py SHA-256 from all three packed phase images.
- Update source-policy/cache/verification pins and modification notices. Preserve both CFG bytes, calibration/nozzle files and their guards, four variants, feature labels, off-by-default phase behavior and no-debug AFC persistence.
- The fix itself is host-only. Existing build mechanics regenerate both AT32 payloads with matching USB identifiers/recovery hashes when the source pin changes; retain and rerun those integrity checks. Updated image and new calibration coefficients require their own hardware acceptance.

The [Y-calibration-fix build](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/46512109835) passed **all 107 upstream phase tests**, including both electrical-polarity regressions. Each of the four variants also passed **64 calibration regressions, eight nozzle checks, eight bundled-CFG/upgrade checks and six packed native/config hashes**, plus its applicable phase/stock-MCU, AFC, multiACE and container checks. The exact corrected `phase_calibrate.py` hash was verified in all three phase images. Both CFG bytes and our tool-offset/nozzle payloads are unchanged.

[Download the Y-calibration-fix release](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/releases/tag/ST-MS-2.0-four-5-1). Its **23 assets** include the four images/checksums, both CFGs, per-variant verification bundles and `phase-test-results.json`. Firmware source: `d09c8c8ff6cea412c52e5871b20a7fd1b95d8b42`; phase source: `d41714fe0527348d5bcfdb2019eef4f0718d3994`. Public checksums and source records are verified. Actual hardware acceptance remains pending; no printer was changed.

## 0.1.0-dev3 â€” 2026-11-19

- Bundle the supplied `71_phase.cfg` in the three phase-capable images, using a separate `phase/96-bundled-config` overlay; the native phase source and original build mod remain unchanged. Keep both `auto_enable` values False and include PHASE_CALIBRATE_XY without an automatic save.
- Add an init guard that preserves existing active phase sections and custom 71_phase.cfg files. Use the stock hash cleanup to refresh/remove only the exact packaged default, including when returning to the non-phase variant.
- Update the credited guide to skip hand-creating the CFG and macro. Retain Justin's motion tests, source pins, behavior and historical results. Document the T0 accelerometer setting, duplicate-section handling and custom/SAVE_CONFIG rollback steps.
- Include the CFG as a release asset, check its actual packed hash in phase builds and its absence in the non-phase build, and test disabled defaults, macro rendering and existing-config preservation. Native calibration/nozzle payloads, phase algorithms, naming and AFC guards remain unchanged.

The [bundled-config four-build CI run](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/44659719706) passed **64 calibration regressions, eight nozzle checks, six packed native/config checks and eight bundled-CFG/default/upgrade checks per variant**, plus original-container round trips and the applicable phase, stock-MCU, AFC and multiACE checks. The three phase builds contain the exact disabled `71_phase.cfg`; the non-phase build excludes it. Public image checksums, CFG asset and per-variant records are verified.

[Download the four-variant release with bundled 71_phase.cfg](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/releases/tag/ST-MS-2.0-four-3-1). It includes **22 assets**, including the standalone CFG and both instruction sets. Build source: `80992cb1ed2ffd4994af778e0be4fa4124ec5564`. Actual printer acceptance remains pending; no printer was changed by this work.

## 0.1.0-dev2 â€” 2026-11-19

- Mirror Justin's four feature variants: Extended without phase, Extended + phase, multiACE + phase, and AFC + phase. Our calibration/nozzle fixes are present in every variant.
- Use a four-job CI matrix, preserving calibration and exact native/CFG checks per image. Publish only after all four pass; provide four checksum pairs and per-variant verification ZIPs in one release.
- Preserve stock AT32 images/descriptor and omit phase host support in the non-phase image. Retain phase helper/MCU pairing verification for the other three.
- Permit AFC's existing one-line invalid-extruder-name error-to-warning patch only in the AFC variant, as authorized. Check its exact final `extruder.py` hash and full-file delta while retaining all calibration methods unchanged. Original native/mod source guards remain in force before AFC is applied.
- Pin AFCProject source to `5ea84ea6fab75b9b49db090f309154d1e52272bb` rather than following mutable main. Retain all upstream setup/activation defaults and Justin's phase guide unchanged. The multiACE provider remains pinned by Paxx's package definition.
- Update the README feature table, combined instructions and source lock. 2.0 remains separate from 2.1. Hardware acceptance remains pending for each combination.

AFC normal persistence: the pinned upstream installer normally writes a debug flag. This fork replaces only that function with a guarded no-op and uses Paxx's Klipper startup-hook mechanism to restore AFC module links while its saved config include is active. Debug mode remains disabled. The installer adaptation and link restore are checked separately from the native calibration code.

Visible naming: boot artwork, `/etc/BUILD_PROFILE`, version strings and download filenames use feature-based names (`extended-PhaseStep-STC-MS`, with optional multiACE/AFC). Internal legacy overlay paths remain stable for compatibility. Packed-image checks verify all four displayed identities.

All four variants passed the [four-build CI run](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/44652785752): **64 calibration regressions, eight nozzle checks and six packed native/config checks per variant**, original-container round trips, phase host/MCU/recovery checks for the three phase builds, and stock-MCU preservation/phase-absence checks for the non-phase build. The AFC normal-persistence tests and multiACE configuration sanitizer also passed. Public image checksums, source identities and all per-variant verification bundles are verified.

[Download the four-variant experimental release](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/releases/tag/ST-MS-2.0-four-2-1). Build source: `b000441fa09d9bc90eb647a01dbcb44440869cfa`. Each image still requires its own hardware acceptance; no printer was changed by this work.

## 0.1.0-dev1 â€” 2026-11-19

- Imported Justin's `feat/u1-phase-stepping` at `e64c63669b8f6802871147561f4a1d9d7c94ab10`, rather than the old 1.5.2 `develop` initially copied by GitHub. His six phase-specific files, including `docs/phase_stepping.md`, are retained unchanged.
- Merged our maintained 2.0 calibration build at `3953fdb6748fa80b278f42ff1456de18abe379c4`, including the six later Paxx 2.0 commits missing from Justin's source base. Stock firmware remains 2.0.0.205.
- Retained all eleven files of `overlays/mods/cheeky_b52/` unchanged: native persistence patch and guards, macro CFG and verification, mixed-nozzle patch/guards/eight validation checks, README and notices.
- Composed `PROFILE=extended-cheeky_b52-phase`: the native/nozzle overlays run before the phase overlay. Phase host changes affect `toolhead.py` and C-helper declarations; calibration/nozzle changes affect different Python files. No native algorithms, source hashes, defaults or phase source pins were loosened.
- Added this fork's README, source lock, combined installation/test/rollback instructions, calibration work instructions reused from the maintained project, maintenance policy and modification notice. Preserved upstream and Justin attribution and license.
- Added a dedicated owner-scoped combined build/release workflow. Restricted upstream rolling-release and Cloudflare workflows to their upstream repository so the personal fork does not publish unrelated builds or attempt upstream deployment.

The [first combined CI run](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/44648222176) passed all 64 calibration regressions, eight nozzle checks, six packed native/config checks, original-container round trips, target-image phase helper loading and packed phase MCU/host/recovery verification. Its [experimental release](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/releases/tag/phase-ST-MS-2.0-test-1-1) contains 13 assets, including both instruction sets and source/payload records.

Build source: `c9674669031cd2392bbaeccdcac6d9d1d153d42c`. Image SHA-256: `0ed19c8f00ea369e57fbe6d9be85f107b1f1df243e2c7d580a6071a44ecb0fd2`.

Automated build results belong to that exact source commit and its attached records. Justin's earlier phase tests and our earlier calibration tests are retained as historical evidence; combined-image hardware acceptance is pending. No printer was changed during this integration.
