# Source repositories

## v1.1.0 binary builds

Both platform archives use the following matched source revisions. The engine tree records its submodule revisions. The OpenXR loader uses Khronos OpenXR SDK 1.1.63.

- [Engine and OpenXR renderer at `47739dba`](https://github.com/ObeseCatLord/xash3d-fwgs/tree/47739dba4b4c4ff7e68d689042221280693b4cee)
- [Half-Life game code at `21c9ce1f`](https://github.com/ObeseCatLord/hlsdk-portable/tree/21c9ce1fc3814831497b8c4d9f8784616966d6f5)
- [Blue Shift game code at `abb6d987`](https://github.com/ObeseCatLord/hlsdk-portable/tree/abb6d987c3f6d1989b7757184cd5bb9b88a74c4a)
- [Opposing Force game code at `d9873c92`](https://github.com/ObeseCatLord/hlsdk-portable/tree/d9873c9230237457cb8291b0e327f89cba96302c)
- [OpenXR loader](https://github.com/KhronosGroup/OpenXR-SDK/tree/release-1.1.63)
- [SDL2 for Windows](https://github.com/libsdl-org/SDL/tree/release-2.32.10)

The desktop port is maintained as small, reviewable forks rather than a new
engine/gameplay rewrite. These public branches are the source inputs for the
current Linux handoff:

| Component | Public source | Branch | Recorded commit |
| --- | --- | --- | --- |
| Xash3D FWGS engine/OpenXR host | <https://github.com/ObeseCatLord/xash3d-fwgs> | `pc-openxr-lambda-parity` | `c9f3ec56` |
| Base Half-Life VR game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-lambda-parity` | `ccff5db9` |
| Blue Shift VR game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-bshift` | `c61372aa` |
| Opposing Force VR game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-opfor` | `861b4cc2` |
| They Hunger VR game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-theyhunger` | `db11ca05` |
| Sven/SevenKewp VR game code | <https://github.com/ObeseCatLord/SevenKewp> | `pc-openxr-lambda-parity` | `469eefa1` |
| Bundled 32-bit OpenXR loader | <https://github.com/KhronosGroup/OpenXR-SDK> | checkout | `5d33a1f` |

The Linux/SteamVR installer (`scripts/install-linux-steamvr.sh`, via `scripts/build-linux-steamvr.sh`) builds
these branches by default (each can be overridden, see `--help`):

| Component | Source | Branch |
| --- | --- | --- |
| Xash3D FWGS engine/OpenXR host | <https://github.com/ObeseCatLord/xash3d-fwgs> | `pc-openxr-lambda-parity` |
| Menu with the VR settings pages (engine submodule `3rdparty/mainui`) | <https://github.com/marnovdm/mainui_cpp> | `steamvr-linux` |
| Half-Life game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-lambda-parity` |
| Blue Shift game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-bshift` |
| Opposing Force game code | <https://github.com/ObeseCatLord/hlsdk-portable> | `pc-openxr-opfor` |
| 32-bit OpenXR loader | <https://github.com/KhronosGroup/OpenXR-SDK> | tag `release-1.1.63` |

Engine and game code must come from matching commits: the VR usercmd sidecar the engine sends to the game code is
version 2 there (game code without the `VR_UsercmdSidecarVersion` export gets version 1).

The desktop engine adapts Team Beef’s shared-stick weapon selection filter and OpenXR view validation.
[Team Beef change](https://github.com/Team-Beef-Studios/Lambda1VR/commit/99a0d62ebb051151929c9655a2fdab3977ee8a33) · [Desktop port](https://github.com/ObeseCatLord/xash3d-fwgs/commit/e36f9e03037efdf813cc37e6289c6a7e25e66fae)

Behavioral references retained during the port:

- <https://github.com/Team-Beef-Studios/Lambda1VR>
- <https://github.com/Team-Beef-Studios/xash3d-fwgs>
- <https://github.com/Team-Beef-Studios/hlsdk-xash3d>
- <https://github.com/Team-Beef-Studios/hlsdk-xash3d-opfor>
- <https://github.com/Team-Beef-Studios/hlsdk-xash3d_theyhunger>
- <https://github.com/Team-Beef-Studios/hlsdk-xash3d_aomdc>

Each source fork retains its upstream history and license. The Half-Life SDK
forks remain subject to Valve's SDK license. This packaging repository's own
scripts and documentation are MIT licensed. Game data, Lambda1VR model assets,
and Sven content are not covered by that MIT license and are not redistributed
by the public repository.
