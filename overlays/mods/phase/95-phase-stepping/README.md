# Experimental U1 phase stepping

Build profile: `extended-phase` (also combinable, e.g. `extended-multiace-phase`),
based on paxx12 `1e702da` and stock 2.0.0.205. The source is pinned to `justinh-rahb/u1-klipper` commit
`d41714fe0527348d5bcfdb2019eef4f0718d3994`; the fork's main branch is unused.

The mod enables the mainboard's 20 kHz backend, with coil writes sent by DMA
on every bus each tick, and installs matching host modules, a rebuilt aarch64 C helper, recovery copies and metadata. It
preserves the stock host and existing paxx patches. The helper must load in
the target image's Python/libc before packaging succeeds.

The stock updater uses one version descriptor for all MCUs. Accordingly both
AT32 images are built from the pinned source with one USB build ID. Toolhead
control remains stock (phase support disabled). The package and recovery
copies/MD5s are updated together. This image targets AT32 U1 mainboards.

Phase stepping stays OFF until the sample at
`/usr/local/share/phase-stepping/sample.cfg` is deliberately included by the
user. No config is installed into auto-included printer directories.

The MCU images need GNU Arm 10.3-2021.10, the stock U1 compiler. Set
`MCU_CROSS_PREFIX` to use one from the build image; otherwise the build fetches
ARM's aarch64 or x86_64 release into the download cache and checks its SHA-256.
Validated on a U1 (homing, motors off, tool changes, emergency stop, prints).
No flashing command is part of this mod.

## Combined-fork pin update — 2026-11-30

The combined fork pins Justin's merged Y phase-calibration polarity fix ([PR #7](https://github.com/justinh-rahb/u1-klipper/pull/7)). The upstream delta changes only phase_calibrate.py and its regression tests. The builder retains its paired-MCU/version mechanism; a new pin regenerates the USB identifiers even though the MCU control code is unchanged. The separate `96-bundled-config` overlay supplies the disabled-by-default 71_phase.cfg in this combined package. Normal/debug-free operation and 2.0 separation remain unchanged.
