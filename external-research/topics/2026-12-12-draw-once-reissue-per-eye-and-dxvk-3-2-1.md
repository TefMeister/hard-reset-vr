# Halving the doubled draws: let the game draw once and repeat each draw for the second eye ourselves; and DXVK 3.2.1 changes things on RTX 50 cards

**Status:** 🆕 new · **Priority:** high. Bears on the board's frame-rate row ("the game's own two-eye processor work is
the wall", 2026-11-29; note `modding-notes/2026-11-28-pd-where-the-frames-go.md`): about 2.6-2.9 microseconds per draw
call, ~3,000 draws an eye on the street, the game's Direct Mode stereo drawing the whole scene once per eye; 61 fps,
68 with DXVK 3.2 and the 4 GB flag; Tefa: 48 fps "is not acceptable".

A correction to the brief this pass started from: this game is **Direct3D 9**, 32-bit (dossier §3), not DX11. Every
idea below is for D3D9.

## What is public

Read online on 2026-12-12. Nothing was downloaded, nothing copied. All `[reported 2026-12-12]` unless tagged otherwise.

1. **Two ways of getting two eyes out of one game, and what each repeats.**
   - The game's own way (3D Vision **Direct Mode**, what Hard Reset does): the game renders the scene once per eye
     and tells the driver which eye it is drawing. Everything the game does per frame for the scene (deciding what is
     visible, sorting, building constants, issuing the calls) runs twice. (Our own dossier and the wiz3D topic of
     2026-09-29.)
   - NVIDIA's **3D Vision Automatic**: the game renders once; the driver "replaces individual draw calls with two draw
     calls, one per each eye", and a one-line footer on every vertex shader shifts the picture in clip space by
     separation x (depth - convergence). Only the calls are repeated, not the game's own scene work (NVIDIA's archived
     GameWorks page). Our cross-engine library already covers the footer in detail.
   - Unity's old **Single-Pass (double-wide)** stereo is the same split seen from an engine: "both eyes share the work
     required by culling and shadow computation", the scene is walked once, and each object is still drawn with two
     calls, one per eye (Unity manual 2019.1).
2. **One call for both eyes (instanced stereo)** needs array render targets and per-instance target selection, which
   Unity lists as a Direct3D 11 feature; no public example of it on D3D9 was found (one search) `[reported; negative
   n=1]`.
3. **DXVK 3.2.1 (2026-12-08)**, one release after the 3.2 we measured with: "temporarily disabled descriptor heaps on
   Blackwell GPUs (RTX 50 series) to work around a driver issue causing GPU hangs" (issue #6067: hangs on RTX 5060 to
   5070 Ti with descriptor heaps on, the maintainer calls it a driver fault; mostly Linux reports), and "fixed a
   regression that would lead to the shader compiler locking up". The 3.2 notes also say switching descriptor heaps
   off "will considerably regress CPU-bound performance" on AMD cards; for NVIDIA no number is given. `dxvk.conf`
   has `dxvk.enableDescriptorHeap` (Auto / True / False) to set it by hand. `d3d9.deviceLossOnFocusLoss` defaults to
   False, so DXVK does not report a lost device on focus loss unless asked to.
4. **wiz3D moved** to the Stereopticon-Org organisation; its README row for Hard Reset now reads "Game must be set to
   120Hz" (2026-10-19) for its Direct Mode path. Nothing else for this game in ~300 commits since 2026-09-20 (its new
   work is Vulkan and DX11).
5. **No Hard Reset VR mod by anyone else** found (one search); the watch stays as it is.

## What it means for us

- **The question that decides the next big lever is a split of the 2.6 microseconds.** Part is the game's own work
  per draw (run twice in Direct Mode), part is the D3D9 runtime and driver (the part DXVK made cheaper: 61 -> 68).
  Our add-on already sees every call, so timing the forwarded draw calls themselves against the frame gives the split
  with no new tools `[hypothesis on method]`.
- **If most of it is the game's:** switch the game's stereo off (`r_stereo_enable 0`, one eye) and repeat each scene
  draw for the second eye inside the add-on, the 3D Vision Automatic way. The game's own per-eye work then runs once;
  only the call is paid twice. This game makes the camera route easy instead of the footer: it uploads
  `mWorldToScreen` (VS c0-c3) by name (dossier §6), so the add-on can set the second eye's matrix before repeating
  the call `[hypothesis]`. The hard part is choosing which draws to repeat: shadow maps, the HUD (already handled per
  eye by our panel), the screen-effect passes and the eye copy must not be doubled or shifted; NVIDIA's own heuristics
  key on the render target and depth buffer `[reported, cross-engine library]`. Size of the win: at most the game's
  share of one eye's ~3,000 draws `[hypothesis]`.
- **A smaller first cut of the same idea:** count the game's draws per eye by render target. If its shadow-map
  passes are repeated for the second eye, letting the second eye reuse the first eye's shadow maps (skip those
  calls) is the cheapest saving, the thing Unity's double-wide mode shares `[hypothesis]`.
- **DXVK:** before the next DXVK run, read our `hardreset_d3d9.log` for the line that says whether descriptor heaps
  were on. If they were, 3.2.1 will turn them off on the RTX 5080: one A/B (3.2.1 as is, then
  `dxvk.enableDescriptorHeap = True`) says whether the 68 fps leaned on them; the hang risk is the other side of it.
  The ~2 s shader stalls are worth one re-test on 3.2.1 for the compiler lock-up fix `[hypothesis]`. The self-pause
  behind other windows is not DXVK's device-loss option (off by default) `[reported]`; the game's own focus check
  remains the suspect `[hypothesis]`.

## Next step it unlocks

`[PD]` add a per-call timer to the forwarded draws (a switch file, off by default) and a per-eye, per-render-target
draw count; then `[FLAT]` one reading at the street spot. Both numbers decide between "repeat the calls ourselves",
"share the shadow maps" and "DXVK tuning only". `MODEL: FABLE` for the design if the split favours repeating.

## Sources

- NVIDIA, 3D Vision Automatic, background (archived GameWorks docs): https://archive.docs.nvidia.com/gameworks/content/technologies/desktop/nv3dva_background.htm
- Unity manual 2019.1, Single-Pass Stereo rendering (double-wide): https://docs.unity3d.com/2019.1/Documentation/Manual/SinglePassStereoRendering.html
- Unity manual 2019.1, Single-Pass Instanced rendering: https://docs.unity3d.com/2019.1/Documentation/Manual/SinglePassInstancing.html
- doitsujin and contributors, DXVK releases v3.2 and v3.2.1, `dxvk.conf`, issue #6067 (Djabx, with reports by
  dwunsch47, GuillaumeQuenneville, marco-kretz, friesencr, mati865) and PR #6099: https://github.com/doitsujin/dxvk/releases ·
  https://github.com/doitsujin/dxvk/issues/6067 · https://github.com/doitsujin/dxvk/pull/6099
- effcol and contributors, wiz3D (now Stereopticon-Org), README Hard Reset row: https://github.com/Stereopticon-Org/wiz3D
- This account's cross-engine library, "The clip-space stereo footer" section: https://github.com/TefMeister/flat-to-vr-cross-engine-research/blob/main/docs/techniques/README.md
