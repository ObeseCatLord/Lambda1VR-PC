# Lambda1VR-PC v1.1.0

Use an x86-64 PC running Windows or Linux. Both archives provide 32-bit game binaries. Install your own copy of Half-Life and any expansions through Steam. The archives contain the engine and game code. Game data and the optional Lambda1VR model and sound pack come from their original providers.

## Linux

1. Extract the Linux archive. The extracted folder contains the installer and compiled `out` directory.
2. Run `./scripts/install-linux-steamvr.sh --no-build --skip-deps --work "$PWD"` from that folder. The installer locates your Steam game, copies the data into a separate game folder, and installs the launcher. Pass `--half-life /path/to/Half-Life` if Steam data is in a custom location.
3. Start SteamVR with the headset on, then open **Half-Life VR** in Steam or run `lambda1vr-pc`.

The [Linux player guide](linux-steamvr.md) covers configuration, optional assets, and building from source. Install Bash, rsync, curl, unzip, and the runtime libraries listed in the Linux guide. This build needs working 32-bit OpenGL/GLX and the 32-bit libraries used by Xash3D.

## Windows

1. Create a separate game folder. Copy the `valve` directory from your Steam Half-Life install into it. Copy `bshift` and `gearbox` too if you have the expansions.
2. Extract the Windows ZIP over that separate folder. Allow the supplied DLLs to replace matching DLLs in the copy. Keep the original Steam installation available for updates.
3. Set a runtime with 32-bit OpenXR and OpenGL support active in Windows, then start it with the headset on. From Command Prompt in the separate game folder, run `xash3d.exe -game valve +set vr_enable 1`. Use `-game bshift` or `-game gearbox` for the expansions.
4. For the Team Beef models and sounds, run the supplied `scripts/install-lambda-assets.sh` in WSL with Bash, rsync, curl, and unzip. Pass `--root /mnt/c/path/to/your/separate/game --base valve` and add `--bshift bshift` or `--opfor gearbox` for installed expansions. The script verifies the official APK checksum and preserves the model pack’s credits.

Windows binaries were built using i686 MinGW. Native Windows headset validation is pending. The Linux build was smoke-tested with a simulated Monado OpenXR headset.

## Source and credits

See [SOURCES.md](../SOURCES.md) for the exact engine and gameplay sources, build inputs, and upstream licenses. The VR port builds on Team Beef’s Lambda1VR, Xash3D FWGS and the Half-Life SDK. The SteamVR work was contributed by marnovdm. OpenAI Codex assisted with integration, build fixes, and validation.
