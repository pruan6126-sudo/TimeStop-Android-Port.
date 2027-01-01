# Godot Android neutral prototype

This is an independent, neutral gameplay sandbox built in Godot 4.4.1 to test an Android-first route that does not require a Unity license.

## Included in this prototype

- First-person CharacterBody3D movement and gravity.
- Left-side touch movement region and right-side camera-look region.
- Jump, raycast interaction, focus zoom, time-stop simulation toggle, and pause overlay.
- ARM64 Android export preset.

## Build

The GitHub Actions workflow downloads the official Godot editor and export templates, configures Android SDK/JDK, runs a headless project import/parse, and exports a debug APK.

This project is an independent neutral prototype. It does not contain or reconstruct the original Windows game's scenes, assets, story, or explicit content. It is not yet a complete port. Device testing is required.

## Controls

- Touch and drag on the left half to move.
- Touch and drag on the right half to look.
- Buttons on the right side to jump, interact, toggle focus, stop/resume world simulation, and pause.
- Desktop editor testing: WASD and right mouse drag for movement/look.
