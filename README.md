<p align="center"><img src="src/main/resources/META-INF/pluginIcon.svg" width="96" alt="perINKpheral"></p>

# perINKpheral for CLion

CLion plugin for [perINKpheral](https://perinkpheral.dev) applications: toolchain
setup, builds, device access and a bundled simulator.

[Plugin documentation](https://perinkpheral.dev/sdk#clion) -
[Developer documentation](https://perinkpheral.dev/sdk)

Application guide (PDF):
[English](https://github.com/Perinkpheral/perinkpheral-os/releases/latest/download/perinkpheral-app-guide.pdf),
[Russian](https://github.com/Perinkpheral/perinkpheral-os/releases/latest/download/perinkpheral-app-guide.ru.pdf).

## Requirements

- CLion 2026.2 or later.
- git on `PATH`. Set Up Toolchain downloads the SDK and wasi-sdk.
- For button injection and development uploads: firmware built with
  `APP_DEV_CONSOLE`. Screen capture, status, logs and firmware updates also work with
  release firmware.
- The bundled simulator runs on macOS and Linux.

## Setup

1. Install the plugin from the [latest release](https://github.com/Perinkpheral/perinkpheral-clion-plugin/releases/latest):
   Settings - Plugins - Install Plugin from Disk.
2. Run Tools - perINKpheral - Set Up Toolchain.
3. Set the device address in Settings - Tools - perINKpheral.
4. Open an application folder and accept the CMake setup.
5. Select the device or simulator run configuration and run it.

- Upload to Device is also in the project and editor context menus.
- A USB firmware upload checks the board's partition table before writing. After the
  upload, press BACK (Exit recovery) on the device to start the image.
- Generated headers are kept separately for each application checkout.

## Build

Requirements: Java 21, Make and a `../perinkpheral-os` checkout beside this one for
`tools/core`. `-PperinkpheralPath=<checkout>` selects another checkout;
`-PclionPath=<installation>` selects an installed CLion.

```sh
./gradlew buildPlugin test
```

The archive is written to `build/distributions/`. Commit hooks: `pre-commit install`
once per clone; they run ktlint (`.editorconfig`: IntelliJ IDEA style, 120 columns) and
whitespace and syntax checks. CI runs the hooks, builds and tests every push.
Each successful push to `main` releases the plugin archive.

Shared tool behaviour belongs in `tools/core` of perinkpheral-os, not in a second
implementation here.

## Bundled simulators

The simulator binaries in `src/main/resources/simulator/` are built from the latest
perinkpheral-os release, and CI tests the plugin against that release. `build.properties`
records the hashes of their inputs and of each binary.

- The provenance hash covers `tools/simulator/Makefile`, `sim.c`, the firmware and SDK
  sources it compiles, their local includes, wasm3, font headers, SDK headers and the
  generators of embedded data. Each path and content is prefixed by its 8-byte
  big-endian length.
- `SimulatorSourceProvenance.kt` lists the sources and includes. A test expands the
  Makefile's `SOURCES` and `WASM3_SOURCES` and fails if a compiled source is missing
  from the list.
- `BundledSimulatorTest` compares the recorded hashes with the checkout and the
  binaries.
- Firmware commits that do not touch the inputs need no rebuild.

After each release perinkpheral-os starts `.github/workflows/simulators.yml` here with
the release's tag. It cross-builds all three with zig on the project's runners - macOS as
two thin slices that `.github/scripts/universal.py` joins - records the provenance and, when the inputs changed, commits to `main` and starts
CI there, which releases the plugin. It can be started by hand; an empty tag takes the
latest release.

By hand, after the inputs change:

1. Build the three platforms with `tools/simulator/Makefile` in the perinkpheral-os
   checkout and copy the executables into the resource folders.
2. Immediately run `./gradlew recordSimulatorProvenance -PperinkpheralPath=<checkout>`.
3. Run `./gradlew test -PperinkpheralPath=<checkout>` with the same checkout.
4. When the Makefile's source lists change, update `SimulatorSourceProvenance.kt`.

## Repository

- `src/main/kotlin/dev/perinkpheral/clion/` - IDE actions, settings, run
  configurations, device tools.
- `src/main/resources/simulator/` - bundled simulator binaries.
- `src/main/resources/schemas/` - application manifest schema.
- `gradle.properties` - plugin version and CLion compatibility.

## Related repositories

- [perinkpheral-os](https://github.com/Perinkpheral/perinkpheral-os) - contract,
  application builder and device client used by this plugin.
- [perinkpheral-apps](https://github.com/Perinkpheral/perinkpheral-apps) - example
  applications and their tests.
- [perinkpheral-dev-portal](https://github.com/Perinkpheral/perinkpheral-dev-portal) -
  the SDK pages linked above.

## License

[MIT](LICENSE).
