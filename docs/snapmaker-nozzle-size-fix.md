# U1 print-start nozzle-diameter validation issue

**Document version: 1.0 | Updated: 2026-12-15**

## Observed defect

In the reviewed stock 2.2.0.262 source, retained in the matching Paxx Extended
baseline, `PrintTaskConfig.cmd_SET_PRINT_TASK_PARAMETERS()` in
`klippy/extras/print_task_config.py` contains this comparison:

```python
abs(tmp_print_task_config_2['nozzle_diameter'][0]
    - actual_nozzle_diameter[i]) > 0.001
```

The loop iterates over used **physical** extruders, but its requested diameter
always comes from entry **0**. The error message likewise labels the physical
index while printing the first requested diameter. The surrounding code already
uses `extruder_map_table` to map logical job entries to physical tools.

This finding is tied to the reviewed source. Check the current native branch
and slicer parameter contract before implementing a correction.

## Example

With identity tool mapping and all four tools used:

| Tool | Requested diameter | Installed/configured diameter | Desired result |
| --- | --- | --- | --- |
| T0 | 0.4 mm | 0.4 mm | Pass |
| T1 | 0.4 mm | 0.4 mm | Pass |
| T2 | 0.8 mm | 0.8 mm | Pass |
| T3 | 0.8 mm | 0.8 mm | Pass |

The faulty loop compares 0.4 mm with T2's actual 0.8 mm and reports a mismatch
despite the matching requested and installed sizes. The inherited validation
check reproduces `nozzle diameter mismatch:f2_0.4 != e2_0.8`.

## What the community workaround does

The [reference patch](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/overlays/mods/cheeky_b52/03-mixed-nozzle/patches/home/lava/klipper/01_disable_nozzle_diameter_check.patch)
removes only the faulty diameter-validation block. It leaves job parsing,
tool-use/mapping data, actual nozzle sizes, nozzle-volume validation,
material/nozzle compatibility checks and unrelated print-task behavior intact.

This is a **workaround**, not a corrected diameter validator. Genuine
file-versus-hardware diameter mismatches are no longer rejected by that removed
block. Remaining material/volume checks do not replace diameter validation.
Correct nozzle settings in both slicer and printer are still required.

## Preferred native correction

Retain diameter validation, but compare the correct logical/physical pair.
After confirming that the job array is indexed by logical tool, the intended
algorithm is:

```text
if the job supplies nozzle-diameter requirements:
    for each logical job tool that is actually used:
        physical = validated extruder_map_table[logical]
        requested = validated job_nozzle_diameter[logical]
        installed = validated actual_nozzle_diameter[physical]
        if abs(requested - installed) > the diameter tolerance:
            reject with logical tool, physical tool, requested and installed sizes
```

This is proposed pseudocode, not code already implemented or tested by our
patch. Replacing `[0]` with `[i]` inside the old physical-tool loop is
insufficient when logical tools are remapped. Validate mapping bounds, data
availability and finite positive sizes. Define any legacy scalar/broadcast
semantics from the producer contract rather than assuming entry 0 applies to
every tool. Multiple used logical tools mapped to one physical nozzle must
each have compatible requirements.

Keep the reviewed 0.001 mm numerical comparison tolerance unless the native
data contract calls for a different value. This is unrelated to the 0.05 mm
default XYZ tolerance used by offset validation.

## Native acceptance cases

1. Matching uniform and matching mixed sizes pass, with actual sizes unchanged.
2. A genuine requested/installed mismatch fails and names the correct pair.
3. A non-identity mapping checks the mapped physical tool, not the same index.
4. Unused logical tools do not cause false rejections.
5. Multiple logical tools mapped to one physical tool are checked consistently.
6. Missing, malformed, non-finite and out-of-range data follow an explicit
   error/legacy policy; they do not silently authorize a mismatch.
7. Existing material compatibility, volume-type and eligible high-flow rules
   retain their intended behavior.

The current [eight-check reference script](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/blob/8f33f905a56cfd4d7ab75a4d32cbf50e2e58057f/overlays/mods/cheeky_b52/03-mixed-nozzle/tests/check_nozzle_validation.py)
proves the false rejection and narrow scope of the removal, plus retained
uniform-size, material, volume, high-flow and unused-tool behavior. It does
**not** establish a corrected mapped validator: that implementation and the
additional mapping/mismatch cases above remain work for native adoption.

This fix can be developed and released independently of single-tool calibration.
See the [engineering/agent brief](snapmaker-implementation-brief.md) for the
combined feature specification and source references.
