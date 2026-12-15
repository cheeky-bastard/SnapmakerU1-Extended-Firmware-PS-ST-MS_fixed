# Independent calibration: firmware 2.2.0 port

Native revision 0.2.1-dev1; CFG/nozzle revision 0.1.2; updated 2026-12-14.
Uses Snapmaker's stock phase probing wrapper. Retains stock maintenance/save
behavior outside the independent opt-in path. No debug mode is enabled.
multiACE 2.00 is blocked because its active provider replaces the native
extruder implementation and offset frame. Full current instructions and
verification scope are in docs/combined_package.md and docs/compatibility_2_2_0.md.

## Historical source and test record

The following section records earlier 1.4.1/2.0 implementation and tests;
it does not establish acceptance of this 2.2 image.

# Source attribution

**Calibration native: 0.2.0-dev1 | CFG: 0.1.1 | Nozzle workaround: 0.1.0 | Updated: 2026-10-28**

The 2026-10-18 macro revision starts secondary-tool calibration directly by default. Backup acknowledgement is optional; native source changes are unchanged.

This usermod is distributed under GPL-3.0. The complete license is available in
the [standalone project](https://github.com/cheeky-bastard/Snapmaker-U1-Single-Tool-Calibration/blob/main/LICENSE).
Original copyright, license and warranty notices in upstream sources are retained.

The calibration project modifies `klippy/kinematics/extruder.py` for opt-in
independent saving, shared-reference centering and active-tool origin refresh;
`klippy/extras/extruder_config_bak.py` for validated reference metadata and atomic
selected/batched saves; and `klippy/extras/probe_inductance_coil.py` for compatible
stock batch saving and reference retirement. It adds the macro CFG and build guards.
Original and modified source fixtures, manifests and regression tests accompany
the standalone project. The patch is matched to the reviewed source hashes.

Upstream source projects:

- [Snapmaker U1 Klipper](https://github.com/Snapmaker/U1-klipper)
- [Klipper](https://github.com/Klipper3d/klipper)
- [Paxx Snapmaker U1 Extended Firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware)

Thanks to Paxx and contributors for the firmware builder, numbered overlays and
documentation conventions. This optional mod is independently maintained;
affiliation with or endorsement by the upstream projects is not implied.

## Mixed-nozzle modification â€” 2026-10-28

The additional `03-mixed-nozzle` stage modifies
`klippy/extras/print_task_config.py` by removing only the faulty first-nozzle
diameter check in `cmd_SET_PRINT_TASK_PARAMETERS`. Its original GPLv3 notice and
the rest of its code are retained. The stage adds exact source/modified hashes
and isolated validation tests. The calibration native patch and CFG are unchanged.
This workaround is included only when composing this personal usermod image.

## Restoration â€” 2026-11-14

Restored under `cheeky-bastard` on 2026-11-14. Historical source banners, copyright notices and exact native/CFG payload hashes are retained. Old account URLs in source comments and historical records identify provenance; current project links use the new account. The stable `cheeky_b52` mod namespace is retained for compatibility. No upstream PR is authorized.
