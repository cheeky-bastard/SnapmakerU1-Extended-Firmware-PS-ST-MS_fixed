# Native U1 implementation brief: selective calibration, verification and nozzle validation

**Document version: 1.0 | Updated: 2026-12-15**

This document is a functional specification and source map for a Snapmaker
engineer or a coding agent working in Snapmaker's native Klipper/software
repositories. The complete text can be supplied as an implementation task.
It separates existing prototype behavior from recommended production work.

## 1. Objective and scope

Implement three independently reviewable changes:

1. Calibrate physical T1, T2 or T3 against an unchanged reference and persist
   only that tool's correction, without changing any other tool's saved base
   position or applied offset.
2. Clean all four tools and verify their relative offsets against configurable
   XYZ tolerances, without saving calibration.
3. Correct print-start nozzle-diameter validation so matching mixed sizes pass
   and genuine mismatches still fail through the correct tool mapping.

Retain stock full Multi-Toolhead Calibration, its default save behavior,
existing geometry, wiping/material handling and stock motor compensation.
T0 independent calibration is disabled in the proposed user workflow. The
initial native UI can use T0 as the only reference, as in the default prototype.

The reference is delivered through Paxx overlays, but native adoption does not
require Paxx firmware, its installer, AFC, multiACE, custom boot labels or
Justin's separate phase implementation. Do not import those unrelated changes.

## 2. Reviewed source and evidence

| Item | Reference |
| --- | --- |
| Community branch | [2.2.0](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/tree/2.2.0) |
| Frozen reference snapshot | `8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f` |
| Paxx source base | `1721d0f95fc73fccba9a3cbe8dbccb5b8fd2924d` |
| Stock firmware examined | `2.2.0.262`, image SHA-256 `6e892f47564f5b08a43d0ba4c90fa380e43f283fbfa12d1a2767418252dcdcb5` |
| Reference revisions | Native `0.2.1-dev1`; macro CFG `0.1.2`; nozzle workaround `0.1.2` |
| Built firmware source | `25e048f76fdc756e5efcf421a18a25d423144ea5`; subsequent snapshot changes are documentation only |
| Source/hash record | [combined-source-lock.json](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/combined-source-lock.json) |
| Build and packed-image results | [CI run 49441134676](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/49441134676) |

Inspect the actual target branch first. These paths and findings describe the
reviewed version; do not assume later releases have identical code or APIs.
The changes below may be independently implemented using a different internal
representation if the functional invariants and compatibility are preserved.

## 3. Why updating one saved position can change other tools

Use these definitions for each axis:

```text
B_i = saved raw base position for physical tool i
F   = shared offset origin used to turn base positions into applied offsets
O_i = B_i - F, the tool's applied offset
R_i = newly measured ring-center position for tool i
```

In the reviewed stock `PrinterExtruder.get_center_base_position()`:

```text
F_x = (min(B_i.x) + max(B_i.x)) / 2
F_y = (min(B_i.y) + max(B_i.y)) / 2
F_z = T0's saved base Z, for a complete four-tool calibration
```

The XY origin is a midpoint of extremes, not an arithmetic mean of all tools.
If a changed tool becomes an extreme, recomputing `F` changes other applied
offsets even though their raw `B_i` values are unchanged.

Synthetic X-axis example: saved bases `[0.0, -0.2, 0.1, 0.2]` have origin `0.0`.
Changing only T2 to `0.4` would recenter the origin to `0.1`; T0, T1 and T3
would each acquire a `-0.1` change in applied X offset. Pinning the old origin
at `0.0` preserves those three offsets and changes only T2 by `+0.3`.

This is not exclusively a T2/T3 issue: the relevant property is whether the
updated tool affects an extreme. Protect every supported independent save.

## 4. Required invariants

- After a successful independent save, every unselected tool's raw base and
  applied XYZ offset equal their values before the cycle.
- The selected tool changes only by the measured relative correction. Its
  physical reference tool is unchanged.
- The same results are restored after a normal restart or power cycle.
- A rejected or failed independent persistence operation does not publish a
  successful save or change its in-memory base/reference.
- Validation writes no saved offset, reference metadata or motor table.
- Stock full calibration remains available and returns to ordinary stock
  centering, retiring any pinned reference in the same calibration transaction.
- A T0 button displays an information prompt rather than creating an
  independent T0 save or an expected-use printer anomaly.

Compare per-tool values and unrelated JSON fields semantically: the atomic
writer may reformat the containing file. Do not require identical whole-file
bytes after a legitimate selected-tool save.

## 5. Measurement and correction

At cycle start, snapshot all four applied offsets and saved bases. Clean and
probe reference `r` and selected target `t` under the same stock conditions.
T0 is the default reference. With the reviewed coordinate/sign conventions:

```text
delta = (R_t - R_r) - (O_t_before - O_r_before)
B_t_after = B_t_before + delta
F_after = F_before
B_i_after = B_i_before for every i != t
```

For a `+0.30 mm` increase in measured target-minus-reference X separation,
relative to the saved separation, the target base X increases by `+0.30 mm`.
Check this sign against the target fork's actual ring coordinate and offset
application conventions before coding.

The prototype rejects an independent correction greater than **2.0 mm on any
axis**. It requires four complete existing physical calibrations and finite
three-coordinate vectors. It blocks if the saved/runtime baseline changed
during the cycle. A saved T0 anchor can detect a changed saved T0 value; it
cannot prove that the physical T0 nozzle or hotend has remained unchanged.

An advanced alternate reference is present in the prototype, but should not
relax T0 anchoring or hardware-validity requirements. Native UI exposure is an
optional product decision, not a requirement for initial adoption.

## 6. Persistence and startup

The reference adds an opt-in `PRESERVE_REFERENCE=1` path to
`SET_EXTRUDER_BASE_POSITION`. The default remains `0`, with legacy semantics.
The independent path is limited to `extruder1`, `extruder2` and `extruder3`.

Reference schema fragment, using synthetic coordinates:

```json
{
  "_offset_reference": {
    "version": 1,
    "position": [0.0, 0.0, -2.0],
    "t0_base_position": [0.0, 0.0, -2.0]
  }
}
```

This metadata is stored alongside existing tool entries in
`extruder_base_position.json`. It does not replace them. An independent save:

1. Resolves the existing shared origin, or reuses an already pinned origin.
2. Reads and validates the existing JSON, reference version, T0 anchor and all
   required positions. Rejects non-finite values, wrong shapes and stale data.
3. Confirms that disk positions and reference still match the expected runtime
   snapshot. Preserves unrelated tool fields and unknown JSON keys.
4. Updates only the selected tool's base and stores the shared origin plus T0
   anchor in the same data object.
5. Uses the stock synchronous atomic writer, with flush/safe-write enabled.
6. Publishes the in-memory frame/base only after that write succeeds.
7. Recalculates runtime offsets, verifies the expected target delta and the
   preserved unselected offsets, and synchronizes only the active tool's G-code
   origin without motion.

The existing writer is `queuefile.sync_write_file(..., flush=True,
safe_write=True)` via `ExtruderConfigBak._save_config_atomically()`.
The reference does not replace `queuefile.py`.

On startup, files without `_offset_reference` retain stock dynamic centering.
For a pinned frame, validate version `1`, finite XYZ coordinates, equality of
the saved T0 anchor and actual saved T0 base, and equality of frame Z and
anchor Z. The reference rejects invalid metadata with a configuration error
instead of silently recentering. Production software should provide an
explicit recovery path; do not silently delete invalid metadata.

The expected-table check is an optimistic stale-data check, **not a complete
compare-and-swap transaction against concurrent external writers**. Native
adoption should serialize all calibration writers and protect read/check/write
with the actual storage API's lock or revision mechanism. Atomic replacement
alone prevents a partial file, not every lost-update race.

## 7. Stock compatibility and native capability

For stock full calibration, collect the completed results and persist their
positions plus removal of `_offset_reference` together, then update runtime
state. Preserve stock completion checks, explicit force-save semantics,
maintenance checks and the existing configuration fallback where applicable.
The custom independent path requires the JSON backend; it must not fall back
to `SAVE_CONFIG` and lose the reference contract.

The prototype advertises `preserve_reference_supported` and `offset_reference`
through `ExtruderConfigBak.get_status()`. Macros check support before starting
and before saving. This matters because older handlers can ignore an unknown
G-code parameter: supplying `PRESERVE_REFERENCE=1` alone is not a capability
test.

Native adoption should expose capability on the actual active save API, with
an appropriate version. Third-party replacements must not leave a capability
flag advertising functionality their tool handler no longer implements.
The current multiACE 2.00 combination is blocked for precisely this class of
conflict: its active replacement changes both the handler and offset frame.
It is outside this stock implementation task.

The reviewed change to `_update_extruder_offset()` recalculates each tool's
offset but only applies the active tool's origin. It avoids a refresh event
repeatedly applying inactive tools' offsets to the current G-code frame.

## 8. Cleaning, operator states and native UI

Prototype flow:

```text
idle -> starting -> heat/wipe -> manual cleaning confirmation -> cooling
     -> repeat for required tools -> plate-removal confirmation -> probing
     -> selected save OR validation report -> stock cleanup -> idle
```

Selective mode orders `[T0, target]` by default. Validation orders
`[T0, T1, T2, T3]`. The existing stock preheat, home, wiping, manual-presentation,
cooling, plate detection and exit components are reused. Soft-filament handling
and actual nozzle diameter are passed to stock cleaning behavior.

Current prototype defaults, to be reviewed for the native product:

| Parameter | Reference behavior |
| --- | --- |
| Cleaning temperature | 200 C default; per-tool overrides; accepted input from 170 C to below 300 C |
| Probe nozzle temperature | 130 C |
| Bed target before probing | 55 C |
| Single calibration XY ring points | 10 |
| Validation XY ring points | 6 |
| XY sampling | `SAMPLES=3`; stock multi-pass Z measurement is retained |
| Validation limits | 0.05 mm on X, Y and Z by default; individually configurable |
| Maximum independent correction | 2.0 mm per axis |

These are reference settings, not universal material or hardware limits.
Native software should use supported machine geometry and material/temperature
policies rather than copying one model's coordinates or PLA default blindly.
Six XY points do not mean six total sensor triggers. Preserve stock probing
quality and benchmark any sampling reduction separately.

Mainsail/Fluidd currently expose `CALIBRATE_TOOL_0` through
`CALIBRATE_TOOL_3`, `CLEAN_AND_VALIDATE_OFFSETS`, `OFFSET_CONTINUE` and
`OFFSET_ABORT`. The prototype uses web-console confirmations and a common web
prompt for T0. A native touchscreen/App integration should bind equivalent
states to existing product UI APIs; their implementation is not supplied by
the community macros.

T0's expected-use explanation must return as information. The current OK
button only dismisses it; it does not start full calibration. A new native
action to start full calibration requires explicit operator confirmation.

The current abort handles waiting cycles; it is not a guaranteed immediate
interrupt of queued probing/motion and cannot undo a completed save. Native
integration should define cancellation for every stage, inhibit any later
save from a cancelled cycle, and report whether commit already happened.
Use a cycle identifier/cancellation token and freshness marker for measurements;
the prototype's stage/order/shape checks are not a native freshness protocol.

An optional prototype backup acknowledgement is disabled by default. It is
only an acknowledgement, not a backup mechanism. Native button use should
not require users to enter a console arming command.

## 9. Motor compensation and probe cleanup

Stock 2.2 includes Snapmaker's phase compensation and calibration modules.
Retain them, their saved settings, the stock MCU payloads and helper interface.
No Justin phase overlay, replacement MCU image or `71_phase.cfg` is required.

The 2.2 macro calls `PROBE_XYZ_OFFSET_CALIBRATE_ADVANCED`, not the raw
`PROBE_XYZ_OFFSET_CALIBRATE`. Its stock wrapper suspends compensation before
measurement and restores it in cleanup, including error paths. Preserve this
wrapper or an equivalent native `try/finally` contract, without changing the
user's persistent motor-compensation configuration.

The reference passes `UPDATE_CONFIG=1 SAVE_INFO=0` to publish transient ring
results for later evaluation. In this path, that flag name does not mean a
saved base-position commit. Verify actual semantics in the target branch;
validation must not accidentally invoke a persistence or stock auto-save path.

## 10. Read-only offset verification

After cleaning and probing all four physical tools, compute for every pair:

```text
residual_ij = (R_i - R_j) - (O_i_before - O_j_before)
pair_pass = abs(residual_ij.axis) <= tolerance.axis for all XYZ axes
overall_pass = every one of the six pairs passes
```

Use positive finite tolerances, expressed in millimetres. Equality at the
threshold passes. Reject incomplete/non-finite measurements, changed saved
baselines and failed/aborted probes rather than reporting a pass. Report pair
names, signed XYZ residuals, tolerances and the overall result.

No failed result should trigger an automatic calibration/save. Correlated
failures can implicate multiple tools; do not claim the pairs uniquely locate
a faulty nozzle. A common displacement of every tool cancels out of this
comparison. This does not establish absolute bed height or overall print quality.

## 11. Nozzle-size issue and preferred native implementation

The reviewed `PrintTaskConfig.cmd_SET_PRINT_TASK_PARAMETERS()` loops over used
physical tools but compares each with `nozzle_diameter[0]` from the job.
For identity mapping, requested and installed `[0.4, 0.4, 0.8, 0.8]` therefore
produce a false mismatch on T2.

The community patch removes only that block; it does not repair diameter
validation. Consequently it also removes that block's genuine mismatch
rejection. It leaves actual sizes, logical tool data, material compatibility,
volume/high-flow rules and unrelated stock behavior intact.

For native adoption, retain a correct validator instead of adopting the bypass:

```text
when nozzle requirements are supplied:
    for each used logical tool l:
        p = validated logical_to_physical_map[l]
        required = validated job_diameter[l]
        actual = validated physical_diameter[p]
        if abs(required - actual) > diameter_tolerance:
            report mismatch(l, p, required, actual)
            reject according to the existing native error policy
```

This is a proposal, not a tested replacement in the reference patch. Confirm
array indexing and legacy scalar semantics against Snapmaker's actual slicer
and mapping contract. Do not simply substitute `[i]` inside the physical loop.
Validate bounds, missing entries and positive finite sizes. Check each used
logical requirement if several map to the same physical tool. Preserve actual
settings and existing material/volume checks. The reviewed diameter tolerance
is 0.001 mm, distinct from the XYZ registration tolerance.

See [the standalone nozzle issue report](snapmaker-nozzle-size-fix.md) for the
reproduction, limitations and native acceptance cases.

## 12. Native source map

| Native area | Responsibility |
| --- | --- |
| `klippy/kinematics/extruder.py` | Shared origin, applied offsets, opt-in independent save and active-origin refresh |
| `klippy/extras/extruder_config_bak.py` | Existing JSON persistence, reference schema/loading, validation and atomic updates |
| `klippy/extras/probe_inductance_coil.py` | Existing ring probing; stock full-save transaction retires pinned reference; retain motor-compensation and maintenance logic |
| `klippy/queuefile.py` | Reuse the existing atomic writer; the reference leaves it unchanged |
| `70_tool_offsets.cfg` | Reference operator state machine, cleaning, delta calculation, pair verification and post-save checks |
| `klippy/extras/print_task_config.py` | Independent nozzle-diameter validation correction |
| Native UI/controller repository | Product integration to locate and implement; not included in the macro prototype |

Pinned reference code:

- [Native three-file patch](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/overlays/mods/cheeky_b52/01-native/patches/home/lava/klipper/01_independent_tool_offsets.patch).
- [Macro state machine](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/overlays/mods/cheeky_b52/02-macros/root/usr/local/share/firmware-config/extended/klipper/70_tool_offsets.cfg).
- [Narrow nozzle workaround and checks](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/tree/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/overlays/mods/cheeky_b52/03-mixed-nozzle).
- [Packed-image verification tool](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/tools/verify_combined_22.py).

## 13. Acceptance plan

Treat the following as native implementation acceptance requirements, not a
claim that the prototype has passed all of them on stock 2.2 hardware:

| Scenario | Required outcome |
| --- | --- |
| Each independent T1/T2/T3 save | Correct selected XYZ delta; unselected raw bases and applied offsets preserved |
| Updated tool becomes a new XY minimum/maximum | No shared-frame movement and no change to the other tools |
| Repeated saves, different targets, restart/power cycle | Original pinned origin retained consistently |
| Stock full calibration after independent saves | Normal full-calibration values and UI completion; reference retired atomically |
| Legacy data without reference metadata | Ordinary stock behavior until independent mode is explicitly used |
| Non-finite/partial data, stale saved/runtime table, changed T0 anchor, missing backend | Save rejected before publishing new independent state |
| Write failure or competing writer | Defined transaction outcome; no false success, torn file or lost unrelated fields |
| T0 button | Informational prompt; no independent save, automatic full cycle or expected-use anomaly |
| Printing, paused, active virtual-SD, unknown state, another calibration | New calibration operations blocked |
| Validation within/outside/exactly on tolerance | Correct six-pair result; saved calibration remains unchanged |
| Probe error or cancellation at each stage | No stale result accepted, no later save; defined cleanup and compensation restoration |
| Completion and restart | Expected active G-code origin, no unintended origin-sync motion, correct heater/session state |
| Existing motor compensation enabled/disabled or absent on a supported variant | Correct stock behavior retained through homing, probing, completion and failure |
| Uniform/mixed nozzle sizes and non-identity mapping | Correct pairs pass; genuine mismatches fail with accurate messages |
| Unused/malformed/duplicate-mapped logical requirements | Explicit policy, no incorrect blanket diameter authorization |
| Materials, nozzle volume/high flow, stock print startup | Existing compatibility and unrelated behavior preserved |

Use isolated tests for data validation, file transactions, mapping and UI-state
contracts where boundaries allow. Do not create simulated Klipper/hardware
internals merely to report green tests. Use supported integration tests and
approved real-printer tests for motion, heating, probing and physical accuracy.

## 14. Evidence limits

The earlier PR760 native revision with its then-live CFG recorded physical
T1/T2/T3 independent saves, other-tool preservation, restart persistence, stock
full calibration, clean/validate and T0 prompts in Mainsail/Fluidd. See the
[historical manifest](https://github.com/cheeky-bastard/Snapmaker-U1-Single-Tool-Calibration/blob/a8efd8f02ccc2911a2eb7ca5d3b09b59837d28a8/profiles/paxx-2.0-pr760/manifest.json).
Later CFG revisions are distinct from that original live-tested artifact.

The 2.2 base/AFC CI run passed both full builds, fuzz-disabled patches, native
hash/AST-scope checks, stock phase/helper/MCU preservation and eight nozzle
checks per build. Offline review also checked all 19 macro templates and the
unchanged independent-save algorithms. These do not establish native UI or
physical acceptance of the 2.2 port. The corrected mapped nozzle validator is
proposed work; the existing tests exercise the narrow bypass.

## 15. Coding-agent task and delivery contract

Use this whole document as the specification. The following prompt can be
placed above it when handing work to Claude, Codex or a human-assisted agent:

```text
Implement the attached U1 native-software specification in the actual target
repositories. Inspect local contributor instructions and current source first.
Use the pinned community patches as design references, not blind patches for
an unknown firmware version. Keep a short traceability list of target files
and any behavior that differs from the reference.

Implement independent T1/T2/T3 saves with preserved shared origin, a read-only
clean/verify cycle, and a mapping-correct nozzle-diameter validator. Retain T0
full-calibration policy, legacy/default behavior and stock motor compensation.
Add product UI integration only through the existing native UI/controller
architecture. Identify missing repositories/APIs rather than inventing them.
Separate implementation from recommendations not yet demonstrated by the
prototype: cancellation/freshness, writer serialization and mapped validation.
Keep changes limited to this feature and preserve existing notices.

Do not enable debug or factory mode. Do not contact upstream maintainers,
submit a PR, flash, operate or modify a printer automatically. Hardware work
requires an explicit owner request. Check live print state before each printer
interaction; printing, paused, active virtual-SD or unverifiable state permits
read-only work only. Before persistent printer changes, obtain and verify a
timestamped local backup of relevant configuration/calibration and native
files outside the config root. Keep originals immutable and review a separate
working-copy diff before applying it. Never log credentials or private data.

Deliver focused diffs, UI/API/schema notes, acceptance evidence, migration
and recovery behavior, and explicit untested cases. Do not equate a successful
build or mocked device with physical validation. Draft review text for a human;
the human decides whether and where to submit it.
```

Suggested review order is persistence/API invariants, cleaning/measurement
state flow and native UI, then the independent nozzle-validator correction.
The nozzle fix can ship separately. Preserve the repository's applicable
license and attribution notices when reusing reference code.
