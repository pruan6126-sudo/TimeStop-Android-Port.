# Android build prerequisites and feasibility

This document records what must exist before an Android build can be produced. It does not claim that the original Windows player can be converted directly into an APK.

## What the supplied archive establishes

- The archive is a Windows Unity player build, not the original Unity project.
- The identified Unity player version is 2022.1.23f1.
- The managed assemblies and serialized asset files are present in the archive.
- At least one native plugin is Windows x86-64-specific.
- The archive does not include the editable source project structure (for example, the original Unity project settings, editable scene files, and source asset hierarchy).

## Required build environment

A reproducible Android build needs:

1. Unity Editor matching the identified project/player generation, with Android Build Support installed.
2. Android SDK and NDK versions supported by that Unity Editor release.
3. A compatible JDK.
4. A recovered or legitimately supplied Unity project that opens in the Editor.
5. Android-compatible versions or replacements for every native plugin.
6. A device or emulator for install, launch, input, rendering, audio, and stability tests.

Exact SDK/NDK/JDK versions should be taken from the documentation for the selected Unity Editor installation. Do not guess versions or combine arbitrary toolchain releases.

## Native plugin audit

Every file under the original build's native plugin directories must be classified by:

- operating system;
- CPU architecture;
- whether an Android ARM64 build exists;
- whether the plugin is required at runtime;
- whether a supported source build is available.

A Windows PE/DLL is not an Android shared library. It cannot be copied into an APK as a substitute for an Android ARM64 shared object. A plugin should only be removed after confirming that no required runtime path depends on it.

## Input and display work

Once a valid Android project exists, verify the Input System action map and implement touch controls for the non-sensitive, general gameplay actions that are actually present in the recovered project. Test aspect-ratio handling, safe areas, touch conflicts, and optional physical-controller support.

## Validation gates

Do not call the port complete until all of these are evidenced:

- Unity project opens without fatal import errors.
- Android ARM64 build completes successfully.
- APK installs on a real device.
- App launches and loads intended non-sensitive gameplay scenes.
- Touch input works without a keyboard or mouse.
- Rendering, audio, memory use, and thermal behavior are tested on target hardware.

## Current blocker

The supplied archive alone does not provide a ready-to-build Unity project. Recovery and manual validation are required before a meaningful Android build can be attempted. No APK is currently available.

## Scope note

This repository can track platform compatibility, build tooling, and neutral gameplay/input work. It should not be used to package or distribute explicit sexual material.
