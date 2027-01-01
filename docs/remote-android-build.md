# Remote Android build

The repository includes a manually dispatched workflow at
`.github/workflows/build-android-prototype.yml`. It uses GameCI to run Unity
2022.1.23f1 on a hosted Linux runner, generate the neutral test scene, apply
Android Player settings, and build an APK.

## Required one-time setup

A Unity Personal license must be activated once using Unity Hub on a machine
that can run Unity Hub. The license file itself can then be stored as a GitHub
Actions secret; the user does not need to install Unity Editor on the phone.

Create these repository secrets under **Settings → Secrets and variables →
Actions**:

- `UNITY_LICENSE`: the complete contents of the activated Unity Personal
  `.ulf` license file.
- `UNITY_EMAIL`: the email address for the Unity account.
- `UNITY_PASSWORD`: the Unity account password.

Do not put credentials or license contents in repository files, issues, or chat.
The workflow checks that all three secrets exist before invoking GameCI.

GameCI's documented Personal-license process requires an activated `.ulf`
file and the Unity account credentials. If no eligible computer is available
to activate the Personal license, this Unity build route remains blocked until
that one-time license setup can be completed.

## Run

After configuring the secrets, open **Actions → Build neutral Android
prototype → Run workflow**. The APK is uploaded as the artifact
`timestop-neutral-android-prototype` and is retained for 14 days.

## Scope and limitations

This workflow builds only the standalone neutral touch-control sandbox in
`prototype/`. It does not reconstruct the original Windows game's Unity
scenes, assets, or runtime, and it is not the original game port. A successful
workflow would prove the remote Unity/Android toolchain and the prototype APK
only; physical-device testing is still required.
