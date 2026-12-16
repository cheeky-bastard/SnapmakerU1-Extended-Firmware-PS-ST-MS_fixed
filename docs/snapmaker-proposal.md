# Proposal: selective tool calibration and offset verification for Snapmaker U1

**Document version: 1.0 | Updated: 2026-12-15**

## Request

Would Snapmaker consider adding **single-tool offset calibration** and a
**clean-and-verify offsets** cycle to the U1's stock software? A community
implementation already reuses the stock cleaning and calibration-ring routines.
The aim is to make routine hotend maintenance easier while preserving the
calibration of tools that have not changed.

There is also a separate mixed-nozzle print-start validation issue that could
be corrected independently of the calibration feature.

Reference implementation: [our Paxx-based 2.2.0 branch](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/tree/2.2.0).
For implementation details or a coding-agent handoff, see the
[native implementation brief](snapmaker-implementation-brief.md) and the
[nozzle-size issue report](snapmaker-nozzle-size-fix.md).

## The maintenance problem

Replacing or reinstalling one hotend can require a new XYZ offset for that
tool, even when the other three tools are still printing correctly. The stock
Multi-Toolhead Calibration workflow calibrates all four tools.

The requested workflow is: select the changed tool, clean and measure it
against an unchanged reference, and save its correction without altering the
other three tools' saved positions or applied offsets.

Simply saving one raw tool position is insufficient. In the reviewed firmware,
the shared XY offset origin depends on the minimum and maximum saved tool
positions. Changing an extreme value can move that shared origin and therefore
change the applied offsets of otherwise untouched tools. Our native change
preserves that origin during an independent save and retains it across restart.

## Proposed stock functions

| Function | Operator experience | Saved result |
| --- | --- | --- |
| Calibrate T1, T2 or T3 | Select one tool; the routine cleans and measures T0 plus the selected tool, using the existing calibration ring | Only the selected tool changes; the shared reference and other three tools are preserved |
| Calibrate T0 | Show an informational explanation directing the operator to full Multi-Toolhead Calibration | No independent T0 save |
| Clean and verify offsets | Heat, wipe and present all four nozzles for manual cleaning, then measure the ring and report whether relative offsets are within tolerance | No calibration or motor-compensation data is saved |
| Continue / cancel | Confirm nozzle cleaning and PEI plate removal, or leave a waiting cycle | Cancelling does not undo a save that already completed |

The T1/T2/T3 buttons start directly. They do not require users to assemble
console commands. T0 is the default reference and must have unchanged hardware
and a trustworthy previous calibration. If T0 has changed, the appropriate
workflow remains full calibration of all four tools.

## How the selective cycle works

1. Check that the printer is idle, all four tools have valid existing
   calibration, and no other calibration cycle is active.
2. Heat and wipe the reference nozzle, present it for manual cleaning and wait
   for confirmation. Repeat for the selected tool.
3. Ask the operator to remove the PEI plate and clear the calibration ring.
4. Measure the reference and selected tool through the stock ring routine.
5. Calculate the change in their relative position, save only the selected
   correction and verify that the other tools' applied offsets were preserved.
6. Exit using the normal cleanup path and turn off the calibration heaters.

The prototype requires an unchanged reference; it cannot determine from saved
numbers alone whether a hotend has physically been moved or replaced.

## Clean and verify

This cycle cleans all four tools and compares all **six tool pairs** against
their saved relative offsets. It reports XYZ residuals for each pair and an
overall pass/fail result. The current defaults are **0.05 mm per axis**, with
separate X, Y and Z tolerances available.

A failed result asks the operator to inspect the affected tools and perform
the appropriate calibration. It never silently recalibrates or saves a new
offset. Pair results help investigation but do not always identify one faulty
tool uniquely. A common shift of all four tools is outside a relative check.

The prototype uses fewer XY ring points for validation than for calibration.
Further speed improvements are a separate measurement/accuracy task; we have
not established a guaranteed cycle-time saving or a shorter validated sampling
schedule for stock adoption.

## Native user interface

Our current implementation exposes macro buttons through Mainsail/Fluidd and
uses console messages for manual confirmations. It does not add a stock
touchscreen wizard. For stock integration, the same workflow could use native
touchscreen progress, cleaning prompts, plate confirmation and result screens.

The T0 explanation should be informational rather than a printer fault. An
earlier command-error approach produced a touchscreen system anomaly; a normal
information prompt avoided that behavior. A proposed stock UI could offer an
explicit action to start full calibration after confirmation.

The 2.2 port retains Snapmaker's stock motor compensation. Its probing wrapper
suspends and restores compensation around ring measurement. Justin's separate
phase implementation and its configuration are outside this proposal.

## Separate nozzle-size correction

The reviewed print-start validator compares the **first nozzle-diameter entry
from the job** against every used physical nozzle. With correctly matched
0.4 mm and 0.8 mm tools, this can produce a false mismatch on the 0.8 mm tools.

Our current workaround removes only that faulty comparison. It preserves the
stored nozzle sizes and the remaining material and nozzle-volume checks, but
it also removes that diameter-mismatch gate. The preferred stock fix is to
validate each used logical tool's requested diameter against its **mapped
physical tool**, retaining rejection of genuine mismatches. The
[issue report](snapmaker-nozzle-size-fix.md) provides the example and test cases.

## Evidence and remaining work

Earlier 2.0/PR760 development recorded physical T1/T2/T3 saves, preservation of
other offsets, restart persistence, stock full calibration, validation and the
T0 prompt in Mainsail and Fluidd. These are prototype results on a limited
setup, not a fleet qualification or acceptance of every later revision.

The [2.2 base and AFC builds](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/49441134676)
passed their full builds, packed native/hash checks and stock motion/MCU
preservation checks. Each passed eight nozzle-validation checks. **Physical
acceptance of the 2.2 port remains pending.** A native stock implementation
would need its own testing across supported hardware and user interfaces.

Snapmaker could implement these functions directly in its own Klipper fork
and native UI, using the reference project as an engineering example. The
reference preserves Snapmaker/Klipper notices and credits Paxx's firmware
infrastructure. Other optional add-ons are outside the requested stock feature.
