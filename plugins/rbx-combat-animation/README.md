# Roblox Combat & Procedural Animation (`rbx-combat-animation`)

Focused plugin for battlegrounds-grade Roblox character animation and runtime procedural motion:

- **`rbx-keyframe-combat-pacing`**: Asymmetric 4-phase combat timing (`Anticipation -> 1-3 frame Snap/Overshoot -> Impact Settle -> Overlapping Recovery`), `Enum.PoseEasingStyle.CubicV2`, R6 `Pose.CFrame` smear translation offsets vs R15 whip-chain lag, and safe one-shot playback.
- **`rbx-procedural-motion-juice`**: Analytical `Spring` physics, `RunService.PreSimulation` `joint.Transform` layering (supporting both R6 `Motor6D` and modern R15 `AnimationConstraint`), 4-way directional dash banking, track-speed hitstop, and camera recoil/FOV punch.
