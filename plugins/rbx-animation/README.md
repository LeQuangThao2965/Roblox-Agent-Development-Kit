# Roblox Animation & Procedural Motion (`rbx-animation`)

General-purpose Roblox animation plugin covering locomotion, idles, emotes, interactions, cutscenes, and combat (`Reference (in-chat Sprite Sheet / Mocap) -> Real KeyframeSequence saved in ServerStorage.RADK_Animations -> Ready for Animation Clip Editor`, with no code dumps in chat):

- **`rbx-animation-reference-workflow`**: Reference-first planning via **Path 1 (Motion Capture / `generate_animation`)** or **Path 2 (4–8 frame Keyframe Sprite Sheet)**, sending visual references **directly in chat** for frame-by-frame review (with a clean text-table + local Viewer fallback on **OpenCode**).
- **`rbx-keyframe-pacing`**: Expressive R6/R15 keyframe pacing (`CubicV2`, weight shift, anticipation/overshoot/settle, overlapping recovery, R6 smear offsets vs R15 whip-chains, and safe playback).
- **`rbx-procedural-motion-juice`**: Analytical `Spring` physics layered via `RunService.PreSimulation` + `joint.Transform` (supporting both R6 `Motor6D` and R15 `AnimationConstraint`), banking, hitstop, and camera juice.
