# Snapmaker U1 Extended Firmware — calibration package 2.2.0

**Package: 0.2.0-dev1 | Updated: 2026-12-14 | Status: experimental port**

This `2.2.0` branch combines Paxx Extended Firmware with independent tool
calibration and the mixed-nozzle print-start fix. It starts from Paxx
`1721d0f95fc73fccba9a3cbe8dbccb5b8fd2924d` and stock **2.2.0.262 beta**.
The existing [`develop` branch](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/tree/develop) and its 2.0 releases stay separate.

**Snapmaker's stock motor compensation is retained.** This branch does not
install Justin's phase implementation, rebuild MCU binaries, bundle
`71_phase.cfg`, or add `PHASE_CALIBRATE_XY`. Use the stock touchscreen's
**Settings → Device Calibration → Motor Vibration Compensation** routine.

## Features

| Macro button | Behavior |
| --- | --- |
| `CALIBRATE_TOOL_1`, `CALIBRATE_TOOL_2`, `CALIBRATE_TOOL_3` | Clean the reference and selected tool, measure their correction and save only the selected tool |
| `CALIBRATE_TOOL_0` | Show a web UI warning directing the operator to stock full calibration |
| `CLEAN_AND_VALIDATE_OFFSETS` | Clean all four tools, measure the ring and compare all six pairs against configurable XYZ tolerances; save nothing |
| `OFFSET_CONTINUE` | Advance after manual nozzle cleaning or PEI plate removal |
| `OFFSET_ABORT` | Exit a waiting custom cycle; cannot undo a completed save |

These are macro buttons in Mainsail/Fluidd. In Mainsail, add the seven buttons
to a **Tool Calibration** macro group with **Standby** visibility. Follow the
[work instructions](docs/single_tool_calibration.md), including each manual confirmation.

Independent saves retain the shared reference. Stock full calibration retires
that reference and restores normal centering. The mixed-nozzle fix removes only
the faulty print-start diameter comparison; actual nozzle sizes and remaining
material/volume checks are retained. CFG 0.1.2 uses stock 2.2's advanced ring
probe wrapper to suspend and restore motor compensation around probing.

## Builds

| Image | Contents |
| --- | --- |
| `U1_extended-STC-MS_2.2.0_upgrade.bin` | Extended + independent calibration + mixed-nozzle fix; stock motor compensation |
| `U1_extended-AFC-STC-MS_2.2.0_upgrade.bin` | Same, with the pinned optional AFC add-on and normal reboot persistence |

Builds and verification records are available from the successful runs of
[the 2.2 workflow](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/workflows/combined-firmware.yaml?query=branch%3A2.2.0).
An image passing CI still needs printer acceptance. Read the
[installation and acceptance procedure](docs/combined_package.md) first.

The [verified 2.2 build](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/49441134676)
passed both full builds, container tests, eight nozzle checks per image,
native hash/scope checks and stock motion/MCU preservation checks. AFC also
passed its four persistence/collision checks. Its artifacts are
`combined-2.2-extended-6-1` and `combined-2.2-extended-afc-6-1`, built from
`25e048f76fdc756e5efcf421a18a25d423144ea5`. Firmware payloads and the source lock
are unchanged by subsequent documentation corrections. Physical 2.2 acceptance
is pending; no printer has been modified during this port.

**multiACE 2.00 is not compatible with this calibration mod as supplied.**
Enabling it mounts its own `extruder.py`, removes independent-save support and
uses a different offset frame. This branch blocks that combined build instead
of publishing an image that loses the mod when multiACE is enabled. The
upstream multiACE files remain available separately; no combined multiACE image
is offered. See the [compatibility review](docs/compatibility_2_2_0.md).

## Upgrading from the 2.0 phase package

Back up configuration, native files and calibration data first. Review and
remove Justin-only phase sections/configuration before using this branch.
The exact unmodified packaged `71_phase.cfg` is retired through Paxx's checksum
cleanup. Customized files and `SAVE_CONFIG` corrections are preserved, so the
operator must review those explicitly. Justin's corrections are not converted
to Snapmaker's table format. Use stock motor calibration after the update.

The exact unmodified calibration CFG 0.1.1 is refreshed to 0.1.2. Customized
calibration CFGs survive and receive a `.default` copy; compare and update them
before testing. Keep a verified backup and the previous working firmware for rollback.

## Proposal for native Snapmaker software

The [plain-language proposal](docs/snapmaker-proposal.md) explains selective
tool calibration and clean/verify behavior. The
[engineering and coding-agent brief](docs/snapmaker-implementation-brief.md)
specifies the offset/persistence contracts, UI integration and acceptance work.
A separate [nozzle-size issue report](docs/snapmaker-nozzle-size-fix.md)
distinguishes our current workaround from the preferred native mapped validator.
These are prepared for review; no submission to Snapmaker is made by this repository.

## Maintenance and attribution

See [the source lock](combined-source-lock.json), [changed files](docs/combined_changes.md)
and [maintenance instructions](docs/combined_maintenance.md). Only this branch
tracks the reviewed 2.2 base. No printer or upstream repository is modified by
the build workflow. Debug and factory modes are not used.

Based on [Paxx Extended Firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware),
Snapmaker U1 Klipper and the project's earlier independent-calibration work.
Justin's phase work remains credited and available on our 2.0 branch; it is not
installed by this branch. The current [upstream README](README.upstream.md),
[GPL-3.0 license](LICENSE) and [modification notices](NOTICE.combined.md) are retained.
Independent maintenance does not imply endorsement by upstream authors.
