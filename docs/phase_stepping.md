---
title: Stock motor compensation on 2.2.0
---

# Stock motor compensation on 2.2.0

**Package: 0.2.0-dev1 | Updated: 2026-12-14**

Stock 2.2.0.262 includes Snapmaker's `phase_stepping.py`,
`phase_stepping_calibrate.py`, `phase_stepping_dft.py` and
`phase_stepping_scan.py`. The stock AT32 `printer.cfg` defines the X/Y phase
sections and a `phase_stepping_calibrate` section using the stock T0
accelerometer identification. The separate GD32 configuration is retained as
upstream provides it; do not add AT32 phase sections to it.

This branch leaves those modules, their settings, helper interfaces and all
MCU payloads intact. Follow Snapmaker's **Settings → Device Calibration →
Motor Vibration Compensation** workflow. Its existing enablement and saved
table behavior are unchanged; this package does not force compensation off
or on or perform motor calibration at boot.

There is no Justin phase overlay, bundled `71_phase.cfg`, `PHASE_CALIBRATE_XY`
macro, replacement C helper or rebuilt mainboard/toolhead MCU in these images.
Those belong to the separate 2.0 package. See
[the historical guide](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/develop/docs/phase_stepping.md)
for that implementation only.

Before upgrading from it, preserve a verified backup and remove or consolidate
Justin-only configuration, including customized phase CFGs and saved phase
sections. They share names with stock sections but use different options and
correction formats. No automatic coefficient conversion is provided. Only the
exact unmodified packaged `71_phase.cfg` is eligible for checksum cleanup.

The calibration macros use `PROBE_XYZ_OFFSET_CALIBRATE_ADVANCED`, retaining the
stock wrapper's compensation suspension and restoration, probe status and
cleanup on errors. `UPDATE_CONFIG=1 SAVE_INFO=0` publishes only transient ring
results. Independent persistence is performed later by the selected save;
clean/validate never saves offsets or motor tables.

The firmware image checks verify the stock phase modules and MCU/recovery
payloads byte-for-byte. Physical motor calibration, motion, probing and print
quality still require acceptance on the target printer.
