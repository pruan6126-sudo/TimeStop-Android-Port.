# Godot Android build route

The repository now contains an independent Godot 4.4.1 neutral prototype and a
GitHub Actions workflow that exports an ARM64 Android debug APK. Godot is
open-source and this route does not require a Unity Personal license.

## Workflow

Open **Actions → Build Godot Android prototype → Run workflow**. The runner:

1. Installs Java 17 and Android SDK platform/build tools.
2. Downloads the official Godot 4.4.1 editor and matching export templates.
3. Imports/parses the project headlessly.
4. Exports an ARM64 Android debug APK and uploads it as
   `timestop-neutral-godot-android`.

No Unity account or license secrets are required.

## Scope

This is an independent neutral sandbox: first-person movement, touch look,
jump, raycast interaction, focus zoom, time simulation toggle, and pause UI.
It does not restore the original Unity scenes/assets and is not yet a complete
port. A successful CI export still needs installation and testing on the Moto
G54. If the first export exposes a preset or SDK mismatch, fix the workflow
from the recorded logs before treating the APK as ready.
