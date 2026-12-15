# Firmware 2.2.0 compatibility review

**Package: 0.2.0-dev1 | Updated: 2026-12-14**

This port has its own `2.2.0` branch. The `develop` branch and its 2.0
releases remain unchanged. The starting point is Paxx commit
`1721d0f95fc73fccba9a3cbe8dbccb5b8fd2924d`, using stock firmware
`2.2.0.262`. This is a beta/rolling base, not a stable release.

## Source review

The source assessment verifies the stock container, extracts an immutable
reference and compares the relevant files with Paxx's matching rolling image.
No printer has been connected to or changed during this port.

The [source assessment](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/49438812865)
passed the stock container tests and extracted the matching stock/Paxx sources.
Stock 2.2 contains the phase stepping, calibration, DFT and scan modules.
The stock AT32 `printer.cfg` already declares the X/Y phase sections and uses
the stock accelerometer identification. These are preserved. Justin's phase
overlay, MCU rebuild, helper replacement and `71_phase.cfg` are omitted.

| Component | Finding and action |
| --- | --- |
| Independent native save | All original patch contexts match exactly. Rebase the guards onto the actual 2.2 sources; keep the atomic writer unchanged |
| Stock full save | Preserve the new maintenance-mode checks and all stock behavior outside the opt-in independent save |
| Ring probing | Preserve stock suspension/restoration and error cleanup. CFG 0.1.2 calls the stock advanced wrapper rather than the raw probe command |
| Nozzle validation | The first-nozzle comparison bug remains. The narrow removal passes all eight inherited validation checks; stock replenishment, material and volume checks remain |
| Stock motion and MCU firmware | Preserve phase modules, helper, stepper interface, stock AT32/GD32 updater payloads, descriptors and recovery copies; verify against the packed image |
| AFC | Retain the pinned provider, one warning delta and normal startup persistence; preserve current Paxx 2.2 metadata patches and AT32 enablement guard |
| multiACE 2.00 | Incompatible when activated: its bind-mounted `extruder.py` removes independent-save support and replaces the centered frame with a T0-relative frame. Block the combined profile |
| Existing CFG migration | Replace only exact packaged CFGs. Preserve customized files; require operator review of legacy phase sections and corrections |

## Automated results

The [2.2 build](https://github.com/cheeky-bastard/SnapmakerU1-Extended-Firmware-PS-ST-MS_fixed/actions/runs/49441134676)
completed successfully for both profiles, from source
`25e048f76fdc756e5efcf421a18a25d423144ea5`.

| Check | Result |
| --- | --- |
| Base and AFC full image builds | Both passed; patches applied with fuzz disabled |
| Original firmware container tests | Passed in both jobs |
| Mixed-nozzle validation | All eight inherited checks passed in each build |
| Native payload and function scope | Packed hashes and permitted AST changes verified; stock phase probing wrapper and unrelated methods preserved |
| Stock motion payload | Eleven stock files and five pinned Paxx motion/config files verified from the packed image |
| MCU payloads | AT32 mainboard/toolhead, GD32, descriptor, header and extension data remain stock byte-for-byte; recovery copies also verified |
| CFG migration | Current macro hash and old exact-default cleanup entries verified |
| AFC normal persistence | Four file-boundary tests passed; exact installer adaptation and packed startup helpers verified |
| Offline macro/source review | Three exact native patches, unchanged independent algorithms, unchanged stock maintenance branch and all 19 macro templates checked |

Artifact names are `combined-2.2-extended-6-1` and
`combined-2.2-extended-afc-6-1`. Each contains its image/checksum, build identity,
source lock, `verification.json`, payload hashes and instructions. Read the
current branch instructions for documentation corrections made after this
build; firmware payloads and source lock are unchanged.

Source review and syntax/AST checks do not establish physical calibration or
print behavior. Earlier 2.0 test counts are historical. No 2.2 printer has been
flashed or operated as part of this work.

multiACE remains in the upstream source tree for provenance and separate
use, but no combined calibration/multiACE image is produced. A provider-specific
integration and active-provider acceptance are needed before removing the guard.

## Hardware acceptance

Build and source checks do not establish printer acceptance. On an idle,
backed-up test printer, check the T0 warning, waiting-cycle abort, each selected
T1/T2/T3 save, unchanged other offsets, persistence across a normal restart,
stock full calibration and clean/validate without a save. Check stock motor
compensation and representative printing separately. AFC and multiACE hardware
need their own acceptance when installed.

Follow [the calibration work instructions](single_tool_calibration.md).
No debug or factory mode is used by this package.
