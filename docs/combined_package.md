# Calibration package 2.2.0: installation and acceptance

**Package: 0.2.0-dev1 | Updated: 2026-12-14**

This branch uses stock 2.2.0.262 beta plus Paxx's pinned Extended overlays.
Read [the calibration instructions](single_tool_calibration.md),
[stock motor compensation notes](phase_stepping.md) and
[compatibility review](compatibility_2_2_0.md).

## Before installing

With the printer idle and no paused or active virtual-SD job, obtain and
verify a timestamped local backup of configuration, saved tool calibration,
motor-compensation data and relevant native files outside the config root.
Keep originals immutable. Have the previous working firmware and backup
available for rollback. Use normal operation without debug or factory mode.

When coming from the 2.0 Justin phase package, review and remove its phase-only
configuration and saved phase sections before startup on 2.2. The exact
unmodified packaged `71_phase.cfg` is cleaned up automatically. Custom files
and corrections are preserved and require explicit review; they are not
compatible Snapmaker calibration tables. No conversion is attempted.

## Choose and verify the image

| Build profile | Image |
| --- | --- |
| `extended-cheeky_b52` | `U1_extended-STC-MS_2.2.0_upgrade.bin` |
| `extended-cheeky_b52-afc` | `U1_extended-AFC-STC-MS_2.2.0_upgrade.bin` |

Download a successful build's artifact, extract it and verify its image against
the included `.sha256`. Keep `build-info.txt`, `combined-source-lock.json` and
`verification.json` with the image. The version/boot label names the features,
not a user account. Flash through the normal local-update procedure in the
[upstream install guide](install.md).

Every MCU image and descriptor remains stock. These images retain the stock
motor implementation and its existing enablement settings; no custom phase
commands or automatic calibration are added.

## Check configuration after the update

The packaged calibration CFG is **0.1.2**. Its buttons work in Mainsail/Fluidd;
add the seven main buttons to a **Tool Calibration** group in Mainsail.
Paxx refreshes the exact unmodified CFG 0.1.1 to this revision. Customized CFGs
survive with a `.default` copy: compare and incorporate the stock 2.2 probing
wrapper before testing. Check that each section is defined only once.

Keep actual nozzle sizes correct in both printer and slicer. The nozzle fix
retains material and volume-type checks. It does not change nozzle settings.

## Printer acceptance

1. Verify startup, firmware identity, MCU connections and retained offsets.
2. Check the T0 information prompt closes normally in the web UI, with no
   touchscreen anomaly. Check `OFFSET_ABORT` during a waiting custom cycle.
3. With T0 unchanged since full calibration, test each T1/T2/T3 calibration.
   Follow the cleaning and plate-removal prompts. Compare the saved table and
   applied offsets: only the selected tool may change. Verify after restart.
4. Check stock full calibration completes normally and retires a frozen
   reference. `CLEAN_AND_VALIDATE_OFFSETS` must leave saved data unchanged.
5. Follow stock Motor Vibration Compensation calibration, then check ring
   probing restores its prior enabled state. Test tool changes, mixed-nozzle
   print start and representative printing. These are separate from CI checks.

`OFFSET_ABORT` exits a waiting cycle; it does not undo a save or guarantee an
immediate interruption of queued motion. Validation retains the reviewed
sampling counts. Faster validation is still a separate change.

## AFC and multiACE

The AFC image bundles source pinned in `combined-source-lock.json`, leaves
AFC disabled by default and preserves Paxx's AT32-only enablement guard.
Follow [upstream setup](development.md#experimental-afc-mod) with suitable
hardware. The pinned installer has only its debug-persistence function
replaced by a guarded no-op; normal startup hooks restore its module links.
Independent-save files remain protected. Real AFC hardware needs its own test.

multiACE 2.00 replaces physical extruder handling and the offset frame when
enabled. It is blocked in combination with this calibration mod. There is no
combined multiACE image on this branch until that provider-specific port is
reviewed and accepted. Installing an older provider is not a workaround.
