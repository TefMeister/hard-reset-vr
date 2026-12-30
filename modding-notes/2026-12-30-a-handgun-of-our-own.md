# 2026-12-30: a handgun of our own, the KD-9 (HR-049 to HR-052)

It takes the place of the sticky mine launcher in Hard Reset Redux. Only a model so far; nothing of it has run in the game.

- **Made from nothing** in the look of a pistol Tefa liked: dark bolted armour with vents, a heat-blued barrel, a notched muzzle, a slanted hand guard, amber
  windows on the rounds, a round counter on the back of the slide.
- **Moving parts of their own:** slide, barrel (stays still), recoil spring, trigger, slide stop, magazine release, magazine with rounds, an empty case, the counter.
- **Attachments of their own:** a longer magazine (HR-050), a tracker under the muzzle (HR-051), a slide lock with two claws that hook to the frame (HR-052).
- **Movements:** `Fire`, `Fire_Locked` (the slide stands still), `Rack`, `Slide_Open`, `Magazine_Out`.
- **Checked** `[measured 2026-12-30]`: every movement in steps, counting the triangles that touch only because something moved. The rough build had three faults no
  picture showed: the slide ran into the recoil spring (the spring now shortens with it), the trigger's top ran into the frame, and one could look through the vents. All
  gone in the final build.
- **Size:** 58,620 triangles and 70 MB: the master. The game needs a light copy first.

**The game's own lock-on, for the tracker** `[inferred-static 2026-12-30]`: a flying shot in the rules (`proj_homing.nut`) reads the weapon's private value `TargetEntity` and
turns towards that enemy at 20 to 40 metres a second. No rule file sets the value, so the marking happens inside the weapon's own program. Ordinary bullets do not steer.
