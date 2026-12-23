# 2026-12-23 (`/pd`, Build PC, Opus): the push for the dash (HR-019) is the game's own

**The game was not launched. Nothing was built for this.** Everything below is `[inferred-static 2026-12-23]`: read from
the game's compiled scripts (`dev-archive/recon/nut_dis.py`) and hardreset.exe on disk.

- The game already shoves the player: when a boss throws you off its back (`behavior_flick_pc_off_back.ai`) and when the
  Atlas boss catches you (`catchPlayerBossAtlas.nut`). Both build `CForceInfo(1, x, y, z)` (the second one adds a point)
  and call `ApplyForce` on the player's agent. The first pushes flat (z = 0) with strength **250**.
- `agent.nut`: `ApplyForce(forceInfo, bApplyToNonPCtoo, bIgnoreCurrentVelocity, forcePriority)` passes it to
  `GetMoveAgent().GetCreatureBehavior().ApplyForce(forceInfo, bIgnoreCurrentVelocity, forcePriority)`. The boss's call
  has "ignore current velocity" on: the push replaces the walking speed instead of adding to it, which a dash wants too.
- Native end: `CBehaviorCreature`'s `ApplyForce` is thunk `0x515d40`, a jump to the behaviour's virtual function at
  `+0x84`. `SetMovementSpeed` (speed, second value) sits on the same class, and is how the game sets walking and sprint.
- `SetVelocity` (`0xa777a0`, `0xa77d34`) belongs to physics objects and `CEntity`, not to the player's mover. The way
  the board named (SetVelocity) is not the one to use.

## Not established
- What `CForceInfo` looks like in memory (its constructor's first number, 1, is probably the kind of force), what 250
  comes to in metres, and whether friction eats a flat push on the ground before it feels like Jill's dodge.
- Whether the push works in the air, in water or during the sprint.

## Next, after the waiting run
1. The player's agent is reachable as `PC` (`hr_weapon.c` already walks from there); find its move agent's behaviour
   pointer the same way, or have the game's own script engine make the call on the game thread.
2. Right-stick click: direction = the left stick turned by the body frame, z = 0; one push per click, a pause between.
3. The way arrow (R) moves to the left thumb rest touched + right stick up. `hxr_buttons.c` does not read the thumb rest
   yet: Touch controllers have it as `left/input/thumbrest/touch` `[reported]`.
4. A steady comfort check with Tefa: a fast push in VR is the kind of thing that makes people sick.
