# Engine Dossier — Hard Reset (Road Hog Engine)

> One consolidated, living reference for this game's engine, filled in as the
> `PLAYBOOK.md` phases are worked. Chronological blow-by-blow belongs in the
> `dev-archive/` and `modding-notes/` folders; this file is the *distilled current
> truth*. Update it whenever a fact changes; correct false leads in place.

**Status:** M0, static recon done on both machines (2026-09-13 home, 2026-09-14 dev PC, 2026-09-14 archive + shader pass); **first launch 2026-09-14** (`/ms`, dev PC): console works, `r_stereo_enable` is live, loose-shader test set up but not yet run (`modding-notes/2026-09-14-first-launch-console-and-stereo.md`). · **VR-readiness verdict:** still one of the cheapest projects on the account, for a different reason than first thought. The stereo controls are **almost certainly NVIDIA 3D Vision** (driver-side, dead on modern hardware), but the game ships its **shaders as readable HLSL source** with the view and projection matrices uploaded **separately and by name**, a fixed module base, no protection, a real console and embedded Squirrel. Mostly `[inferred-static]`; see §9 and §11 for what the first launch confirmed and overturned.

## 1. Identity
- Game / build / version: Hard Reset, Steam build, exe `hardreset.exe` (linked 2012-04-26, the Extended Edition era rather than the later Redux).
- Platform & store; unofficial port? (extra fragility/legal notes): Steam (PC). Official release, not a fan port.
- Legitimacy: owned copy confirmed.

## 2. Engine lineage
- Family / base engine and how it was modified: Flying Wild Hog's own Road Hog Engine `[reported]`. Havok, FMOD, Bink and NVAPI are in use `[inferred-static 2026-09-13]`.
- Middleware (animation, audio, physics, megatexture, CUDA, etc.): Havok (physics, `hkxCamera`/`Tthkp*` symbols), FMOD Ex + FMOD Event (audio), Bink (video), NVAPI — all confirmed in the import table `[inferred-static 2026-09-14]`. **Scripting is Squirrel**: `Custom version based on Squirrel 2.2.2`, with `CSquirrelTreeWindow`, `CSquirrelValueTweaker`, `Squirrel tweakables` and a build step `..\tools\sqcompile.exe -r -i %s -o %s` visible in the strings.
- Distinctive file formats / build tags / symbol naming: **`data\*.bin` are ordinary ZIP archives with every file ZipCrypto-locked; the password is a plain string in `hardreset.exe`** — one hit among 20,830 exe strings, opening all 22 archives `[verified-numerically 2026-09-14, n=22]`. Recover it with `dev-archive/recon/2026-09-14-archive-and-shader-pass/unlock_archives.py`; the key itself is deliberately kept out of this public repo. Game scripts are compiled Squirrel under `data/scriptsbin/`.

## 3. Binary & memory
- 32/64-bit, size, module base, ASLR behaviour (stable base? relocations?): **32-bit** (PE32), `hardreset.exe` 7.3 MB, linked 2012-04-26. Plain sections (`.text`, `BINK`, `.rdata`, `.data`, `.rsrc`), no protection-shaped section. ⭐ **Module base `0x400000`, ASLR OFF, relocations stripped — the base never moves** `[inferred-static 2026-09-14]`, so every address found here stays valid across runs and across sessions. (Portal, by contrast, has ASLR on.) Also imports `dbghelp.dll` (`StackWalk64`, `SymFromAddr`) — it symbolises its own crashes.
- Renderer API (D3D11/12, DXGI, GL, Vulkan) with evidence: **Direct3D 9, confirmed from the import table** (not just strings): `d3d9.dll → Direct3DCreate9` `[inferred-static 2026-09-14]`. ⭐ It also imports **`d3dx9_43.dll → D3DXGetShaderConstantTable`**, so the game reflects its own shaders and knows its constants **by name** — the `flat-to-vr-RE-toolkit/tools/d3d9-ctab.py` case exactly. `D3DCompiler_43.dll` ships beside it.
- Developer console / cvar system present? how opened?: **Yes, a real one** `[inferred-static 2026-09-14]`. The binary carries `CConsole`, a `CVar` class with its own AVL-tree registry, `ListenToCVar`, the help line `Prints list of all console commands.`, and the cvars `r_draw_hud_console`, `s_console_lines_always_visible`, `s_console_commands_history`, `s_console_show_custom_logs`. **Opens with Ctrl + ~** in the retail build `[verified-live 2026-09-14, n=1]` (the shipped patch notes' "console commands removed" line is out of date). Typed commands persist in the profile `config.cfg` as `s_console_commands_history`. Some cvars are start-up only and answer "read only" (`r_shader_cache`) `[verified-live 2026-09-14, n=1]`. **User state:** `Documents\Hard Reset Extended\profiles\<name>\config.cfg` (`name "value"`, CRLF), `binds.cfg`, saves; shader cache copied to `Documents\Hard Reset Extended\cache\cache.bin` `[measured 2026-09-14]`. Full cvar list: `dev-archive/recon/2026-09-14-dev-pc-static-pass/cvar-names.txt` (891 names).

## 4. DRM / anti-debug & injection foothold
- DRM (CEG/Denuvo/GOG/none); launch-time-debugger behaviour: Steam API only; no wrapper or protection section found `[inferred-static 2026-09-13]`. Not tested live.
- Attach workflow that works: not yet tested.
- Injection vector that works (proxy DLL name / injector / framework): not yet tested.

## 5. Threading & frame structure
- Immediate context only, or deferred contexts + command lists?: D3D9, one device; no command lists.
- Which thread(s) do what; render-thread name(s): ⭐ a game thread and, with `r_render_thread` (variable `0xdd12a8`) on, a
  drawing thread made in `0x979180`, loop `0x979120` (waits for event `[0xdcca68]`, draws with `0x978ec0`, sets
  `[0xdcca6c]`). It is on in our logs. Two frames in memory: block `0xdcbec0 + 0x560 * [0xdcca58]` is the one being
  drawn `[inferred-static 2026-12-23]`.
- One-frame walkthrough: game thread builds the camera into the other frame -> end of frame `0x97c2b0`: waits for the
  drawing thread (`0x97c346`) -> swaps the frames (`0x9717a0`) -> wakes it (`0x97c426`) -> the drawing thread copies the
  camera out at one place, `0x979060 call 0x973700` (no arguments, nothing in registers), then `0x96af70` draws both
  eyes. Without the drawing thread `0x978ec0` is called straight from `0x97c49a` `[inferred-static 2026-12-23]`.
  Inside the block: view `+0x00`; projection eye 0 / eye 1 / mono `+0x40 / +0x80 / +0xc0`; view-projection
  `+0x100 / +0x140 / +0x180`; near, far, fov `+0x1c4, +0x1c8, +0x1cc`; stereo flag `+0x274`, separation and convergence
  `+0x278, +0x27c`. `0x973700` works out every inverse and the lighting eye from those by itself.

## 6. Camera & projection delivery (the crucial section)
- How the world transform reaches the GPU (shared VP buffer / per-draw MVP /
  other), with **shader-reflection / disassembly evidence**: ⭐ **shared camera constants, by name, in shipped HLSL source** (`data/shaders/common.hlsl` inside `data_10_shaders.bin`), compiled by the game at runtime (`D3DCompile` import, `r_shader_cache*` cvars) `[inferred-static 2026-09-14]`. D3D9, so these are vertex-shader float constant registers, not constant buffers.
- Exact constant-buffer slot, parameter name(s), byte offset(s), layout,
  handedness, row/column convention: VS `c0`–`c3` `mWorldToScreen` (4x4, view × projection) · `c4`–`c6` `mWorldToCamera` (4x3, view) · `c8`–`c11` `mCameraToScreen` (4x4, projection — **shares `c8` with `vShadowBiasParams`**, so it is only meaningful in some passes) · `c15` `vVSCameraPosWS` (`w` = time) · `c16`–`c18` `mObjectToWorld` · `c29` `vHUDStereoParams`. PS `c0.w` = viewport aspect, `c51` `vPSCameraPosWS`, `c44` `vPosDecodingParams` (deferred position rebuild) `[inferred-static 2026-09-14]`. **Row-vector convention**: every use is `mul( pos, M )` `[inferred-static 2026-09-14]`. ⚠️ **Almost all world geometry goes through the combined `mWorldToScreen` directly** (`compose`, `decal`, `texture`, `shadow`, `fogVolume`, `rainBox`…); only `particle_sprites` goes view-then-projection. So a per-eye override has to rewrite **`c0`–`c3`**, not just the view at `c4`. Handedness not yet read. Table: `dev-archive/recon/2026-09-14-archive-and-shader-pass/README.md` §2.
- Where projection `P` / FOV comes from: `mCameraToScreen`; FOV as a number via `r_fov` / `r_gameplay_fov` `[inferred-static 2026-09-14]`.
- The per-eye override maths (`K_eye = …`):

## 7. Constant-buffer fill mechanism
- Map/DISCARD ring / UpdateSubresource / D3D11.1 offset / **persistent map +
  memcpy** (trap):
- Can source contents be read cheaply (captured CPU pointer) or need staging
  read-back?:
- The chosen override patch point and why:

## 8. Pass inventory (by render target)
- Main scene (res/formats):
- Shadow passes (depth-only sizes):
- Post / AA chain (SMAA/TAA/motion vectors; downscale sizes):
- UI / HUD (how it's kept separate):

## 9. cvar / console cheat sheet

891 identifier-shaped names were extracted from the exe `[inferred-static 2026-09-14]`; the full list
is `dev-archive/recon/2026-09-14-dev-pc-static-pass/cvar-names.txt`. ⚠️ **Rows are strings in an executable unless marked live.** Typed so far (2026-09-14):
`_version`, `r_stereo_enable`, `r_stereo_eye_separation`, `r_shader_cache`. The prefixes are `r_` render (173),
`s_` settings (51), `g_` game (41), `p_` physics (15), `e_` editor (10), plus large `UI_` and `HK`
(Havok) groups.

| command / cvar | effect (from the game's own menu text where quoted) | use |
|---|---|---|
| `r_stereo_enable` | "Stereo enable" | **Live, no restart:** `1` blows the picture out to white/magenta with a quarter-size foreign buffer in the top-left corner; `0` restores it `[verified-live 2026-09-14, n=3 cycles]`. Built for **NVIDIA 3D Vision via NVAPI** `[inferred-static 2026-09-14]` — see §11. (The "Force stereo, need restart" text is the audio option `s_sound_forcestereo` — its reading as a render setting is `[disproved 2026-09-14]`.) |
| `r_stereo_eye_separation` | "Stereo eye separation" | 3D Vision separation `[inferred-static 2026-09-14]`. 0 vs 5 with stereo on: no visible difference, eyeballed `[verified-live 2026-09-14, n=1]` |
| `r_stereo_convergence` | "Stereo convergence" | 3D Vision convergence `[inferred-static 2026-09-14]` |
| `r_stereo_separation` | — | a second separation knob; relationship to the above unknown |
| `SetStereoDist`, `SetStereoDepthCrosshair` | script-side stereo helpers | a crosshair at correct depth is a stereo-only need |
| `r_fov`, `r_gameplay_fov` | field of view, gameplay FOV separately | FOV as a number |
| `r_nearZ`, `r_farZ` | "Camera near z" / "Camera far z" | near-plane work |
| `r_show_cam_pos` | "Show camera position coordinates" | the camera's numbers on screen, free |
| `r_draw_weapon`, `r_draw_hud`, `r_draw_hud_refraction` | draw toggles | switch off what breaks in stereo, one at a time |
| `r_shader_cache_save_asm`, `r_shader_list_save` | write out shader assembly / shader list | ⭐ shader register conventions with **nothing attached** |
| `r_render_thread` | rendering on its own thread | decides how any hook must be written |
| `r_win_width`, `r_win_height`, `r_win_pos_x/y`, `r_windowed_fixed_backbuffer`, `r_fullscreen` | window control | windowed test runs without editing a config |
| `r_wireframe`, `r_debug_render_mode`, `r_dump_render_lists`, `r_dump_buffers` | the game's own render debugging | pass inventory for free |
| (Squirrel) | "Run external squirrel file (by default in data/scripts/debug directory)." | ⭐ **script execution from a folder, no injection** — if it survived into the retail build |

## Inbox folds, 2026-10-08 (`/lm`, dev PC)

Folded and deleted: `2026-10-07-gr-steamvr-has-a-32-bit-openxr-runtime.md`, `2026-10-08-pd-nvapi-stand-in-eye-labels.md`.

- **Home-PC runtime:** SteamVR 2.17+ (stable 2026-09-10) ships a 32-bit OpenXR runtime, `...\SteamVR\steamxr_win32.json`,
  so `runtime_json=` can point there on the home PC; Virtual Desktop's VDXR is the fallback `[reported]`. Not tried on
  our machines. Source: `external-research/topics/2026-10-07-steamvr-2-17-ships-a-32-bit-openxr-runtime.md`.
- **nvapi stand-in log labels:** `staging/hard-reset-vr/proxy-nvapi/src/nvapi_proxy.c` still has `EYE_LEFT 1`,
  `EYE_RIGHT 2`; NVIDIA's `NV_StereoActiveEye` is RIGHT = 1, LEFT = 2 `[reported]`. Only the stand-in's own log names
  are crossed; pictures are right (the d3d9 proxy passes the raw number through). Swap the two defines when next built.

## ⭐ 2026-10-08 (`/lm`): ONE UNIT IS A METRE; HEAD POSITION WORKS IN THE SIMULATOR

Note `modding-notes/2026-10-08-lm-units-are-metres-and-head-position-works.md`; evidence `dev-archive/recon/2026-10-08-units-and-hud/`.

- **World z is up**; `camera at` in the log is a world position `[verified-live 2026-10-08, n=3 walks]`.
- **Units = metres:** walk ~7 units/s live vs the player template's Speed 6.6; capsule height 2.0, radius 0.5,
  eye 1.65 above the feet (`scriptsbin/main/gameSystem/player/user.nut` CAMERA_POS; `.../base_templates/player/player.nut`),
  Jump 6.6, no crouch `[inferred-static 2026-10-08]` + `[verified-live 2026-10-08, n=3]`. Scripts are compiled
  Squirrel; the reader's disassembler is not in a repo yet.
- **`[xr] units_per_metre=1.0`, `head_position=1`** (read at start-up): sideways and forward head moves give
  correct parallax on the held gun; back to 0 restores exactly `[verified-live 2026-10-08, n=1 each]`; maths
  checked numerically, no bug `[verified-numerically 2026-10-08, n=1]`. Gap: the game's own eye position
  (lighting/fog constants c15/c51) is not moved `[disproved 2026-10-08]`: c15/c51 and light sorting read the inverse of the published (already head-moved) view at `0xdccde0`, and fog uses depth and height only; live, head leaned +0.3 m, the renderer's eye = our moved eye to 0.000 m `[verified-live 2026-10-08, n=1]` (log-only build `f413b2778afe`).
- **The HUD dial is a 3D object on the gun**, not a flat overlay: it shows head parallax like the gun, and
  the panel test (`d3d9_hud.txt`) placed only ~1 draw per frame with no visible change `[verified-live 2026-10-08, n=1]`.
  The orthographic-HUD idea is wrong for the dial `[disproved 2026-10-08]`; it may still hold for text.

## 2026-10-08 evening (`/lm`): THE HUD PANEL LIVE, PARTLY

Note `modding-notes/2026-10-08-lm-the-panel-takes-the-menu-but-not-its-frames.md`. With `d3d9_hud.txt` on and stereo
on, the pause menu's words and fills land on the panel exactly where a screen 2 m ahead belongs in each eye (centre x
402 / 237 against 402 / 238 by the lens maths, 640 px per eye) `[measured 2026-10-08, n=1]`; placed 2,100/s in the
menu, ~550/s in gameplay. The menu's outline frames are NOT placed: same image position in both eyes (wrong depth,
divergent) `[measured 2026-10-08, n=1]`. Panel off: the menu is whole again. Next: find the frame-line shader.

## 10. Autonomous harness recipe (this game)
- **2026-10-17 (VR Bench run, dev PC):** `hardreset.exe` started directly from its folder (no Steam run, so no
  DirectX installer and no admin prompt) → Enter ×4 → main menu, "Resume game" click at 0.497, 0.322 (often needs a
  second click) → ~90 s loading → Space `[verified-live 2026-10-17, n=2]`. **Start with `d3d9_aim.off`**: with the aim
  on, clicks never land (it moves the mouse 100+ times a second). Quit: console `quit` (the ~ key can leave a stray
  character; Backspace first). **Music:** `s_sound_musicvolume "0"` in the profile `config.cfg`. **The game never asks
  for a pad** (`XInputGetState` 0 calls a second while playing) `[measured 2026-10-17, n=2]`. Full list: control
  profile `routes/hard-reset/KNOWN.md`.
- Launch to a known scene (commands used): `steam://run/98400` → Escape/Enter through the films → the main menu
  answers absolute mouse clicks ("Resume game" at client 636,288 in 1280x720) → ~70 s of loading and comic panels →
  any key (Space) → gameplay `[verified-live 2026-10-07, n=1]`; about 4 Enters at the intro (more opens NEW GAME → New campaign). Console: Ctrl+~, then type (SendInput unicode). Stereo: `r_stereo_enable 1` every launch. Close: console `quit` `[verified-live 2026-10-08, n=2]`.
- In-process input / camera drive method that worked:
- Frame-capture method; where images land:

## 11. Dead ends & false leads (save future time)
- **The "built-in stereo renderer" is very probably NVIDIA 3D Vision, not the game's own doubling** `[inferred-static 2026-09-14]`. Evidence: the exe loads `nvapi.dll` / `nvapi_QueryInterface` (⚠️ by `LoadLibrary` at run time, `0x6bd0c0`, not the import table — corrected 2026-10-01) (how a game sets 3D Vision separation and convergence); and across ~40 shipped HLSL sources the **only** per-eye code is `vHUDStereoParams.x` added to x position in the three HUD/text shaders (`font`, `font_out`, `animatix`) — no world shader does anything per eye. That is the 3D Vision pattern: driver doubles the world, the game places its own HUD at a depth. ~~NVIDIA dropped 3D Vision in 2019, so expect `r_stereo_enable 1` to do nothing~~ — **that prediction was wrong** `[disproved 2026-09-14]`: it visibly changes rendering (§9). What it does looks like a render-target mix-up (wrong buffer composed, a buffer shown in a corner), and eye separation 0 vs 5 changed nothing visible, so **game-side doubling is still unshown** `[hypothesis]`. Patch 1.2 notes: "Full Nvidia 3dVision support" `[reported]`. **Separating step, no game needed:** follow the `r_stereo_enable` cvar in the exe (fixed base `0x400000`) and read what it switches — render targets, NVAPI calls, or a second camera upload. Supersedes the §12 hope recorded earlier the same day.
- "Force stereo, need restart" is **audio** (`s_sound_forcestereo`), not a render option `[disproved 2026-09-14]`.

## 12. Open risks toward the North Star
- Nothing blocking seen yet. A small, unprotected 32-bit Direct3D 9 exe with a fixed module base is the friendliest starting point of this batch.
- ~~The game appears to ship its own stereo renderer~~ — **probably not**: the controls drive NVIDIA 3D Vision (§11) `[inferred-static 2026-09-14]`. One flat launch confirms.
- ⭐ **What replaces that hope:** shaders are compiled at runtime from shipped HLSL source, with view and projection uploaded separately by name (§6). **Open question worth a flat run: will the game compile a loose, edited `data\shaders\*.hlsl` from disk in preference to the archive copy** (with `r_shader_cache 0`)? If yes, a first per-eye camera test needs no injected code at all `[hypothesis]`. If no, the archive can be rebuilt with the recovered key, or the constants set from a D3D9 hook at the known slots.
- The HUD already knows how to be pushed to a per-eye depth (`vHUDStereoParams`) — useful later for a readable VR HUD `[inferred-static 2026-09-14]`.
- ⚠️ **Debug-only console commands are routinely compiled out of retail builds while their strings survive.** That applies to the Squirrel run-a-file command and to much of the `r_show_*` family. A string is not a command.
- **Nothing has been run.** The whole entry above is static reading.

## Inbox folds, 2026-09-29

**⭐ 2026-10-01 (`/pd`): THE GAME'S OWN TWO-EYE LOOP, TRACED** `[inferred-static 2026-10-01]`. Start-up `0x973694`:
NvAPI Initialize → `SetDriverMode(2)` (direct) → IsEnabled/Enable. Every frame `0x973700`: eye count `[0xdccfe8]` =
1 + (cvar byte `[eax+0xdcc134]` ≠ 0, very probably `r_stereo_enable`); driver stereo is activated (`0x9731a0`) only if
the driver reports it enabled and `[0xbc1bb8] == 120`. The eye loop (`0x976336`, `0x8a6b60` per eye) runs from the
cvar alone; before each eye `SetActiveEye(handle, idx 0 → 2, 1 → 1)` (`0x976d4f`, `0x96b036`); per-eye ± constant at
`0x96f14b` = `vHUDStereoParams` (c29.x = −1 / +1): the game shifts only the **HUD** per eye; the world shift was the
driver's. This explains the 2026-09-14 blown-out picture (both eyes into one screen). **VR route:** a stand-in
`nvapi.dll` beside the exe (the game `LoadLibrary`s it by name) that reports stereo on and uses `SetActiveEye` as the
per-eye signal to switch render target and projection `[hypothesis]`. Note
`modding-notes/2026-10-01-pd-the-game-draws-two-eyes-from-a-console-setting.md`.

**Hard Reset is listed as a 3D Vision DIRECT MODE game (`/gr` 2026-09-29).** wiz3D lists it among games that render both eyes themselves and choose the eye with `SetActiveEye`; its maintainer reports it working after a September 2026 fix, in which the game's start-up `Stereo_Deactivate` is a handshake, not an off-switch `[reported]`. §11's "no per-eye code in any world shader" is also what Direct Mode looks like, and the 2026-09-14 live result fits "the stereo path started but the driver never said stereo was active" `[hypothesis]`. Separating step, static: find the NVAPI stereo call order in the exe (Deactivate → IsActivated → Activate → SetActiveEye per frame); if present, a logging `nvapi.dll` of our own that answers "active" is the lever. Topic: `external-research/topics/2026-09-29-hard-reset-is-a-3d-vision-direct-mode-game.md`.


## Inbox folds and live results, 2026-10-07 (`/lm`, dev PC)

Folded and deleted: `2026-10-04-gr-fake-stereo-answers-not-activated.md`, `2026-10-07-pd-fake-stereo-flag.md`.
Evidence: `dev-archive/recon/2026-10-07-two-eyes-and-loose-shaders/`.

- ⭐⭐⭐ **The game draws both eyes itself** `[verified-live 2026-10-07, n=1]`: `r_stereo_enable 1` from the console,
  our nvapi.dll in PASS-THROUGH: SetActiveEye LEFT/RIGHT ~119/s each, mono 0. So the eye loop runs on this PC's real
  driver (it answers IsActivated with status -140 but activated=1); `/gr`'s worry that a "not activated" answer stops
  it did not arise here. **But the window stops updating** in stereo mode (last frame frozen, the game keeps running):
  the eye pictures are not reaching the window. Next: a d3d9 proxy that captures each eye (reader building it).
- ⭐⭐ **Loose shaders are compiled** `[verified-live 2026-10-07, n=1]`: `data\shaders\<name>.hlsl` plus
  `r_shader_cache "0"` replaced the shipped tone-mapping shader (the world turned red, the HUD did not). A
  no-injection route for per-eye shader edits.
- How the game decides on driver stereo (function `0x9731a0`) `[inferred-static 2026-10-07]`: it forces "want" off
  unless [0xbc1daa] ≠ 0, [0xbc1bec] ≠ 0 and the DWORD [0xbc1bb8] == 120; then Activate/Deactivate if the answer
  differs; an IsActivated "no" does not stop the eye loop there.
- Fake mode now remembers Activate (ignores a Deactivate before the first Activate; `nvapi_fake_always_activated.txt`
  forces yes), and a read-only watch logs [0xbc1bb8] once a second: staging `15efcc6`, `cfd70f900faf`
  `[compile-verified 2026-10-07]`, not installed (pass-through was enough).

## ⭐⭐⭐ 2026-10-07 (later, `/lm`): STEREO SIDE BY SIDE IN THE WINDOW, WITH REAL DEPTH

Folded and deleted: inbox `2026-10-07-pd-eye-capture-proxy.md`, `-stereo-clear-fails.md`, `-stereo-gates.md`,
`-separation.md`. Evidence: `dev-archive/recon/2026-10-07-side-by-side-first-light/`.

- **Working recipe** `[verified-live 2026-10-07, n=1]`: our `nvapi.dll` (`1921f0ddd086`) in FAKE mode
  (`nvapi_fake_stereo.txt`) + our `d3d9.dll` (`4fdd7e04b0b4`) with `d3d9_sbs.txt`; load in, then type
  `r_stereo_enable 1` (the game resets it at device set-up). The window shows left | right, 60 fps, HUD in both,
  far scenery 32 px apart, the gun ~3 px `[measured 2026-10-07]`. Halves possibly swapped (eye 0 is RIGHT)
  `[hypothesis]`. Menus are doubled too while it is on (clicks must go to the left half, or switch sbs off).
- **Three gates** `[inferred-static 2026-10-07]`, each confirmed by a live run:
  (A) [0xbc1daa] "driver says stereo is enabled", set at start-up only after SetDriverMode(DIRECT) succeeds; without
  it the second eye's surfaces are never built and every eye-1 Clear fails (D3DERR_INVALIDCALL), frames smear.
  (B) [0xbc1bec] = `r_fullscreen`, (C) [0xbc1bb8] = the `r_fullscreen_refreshes` number, must be 120. Every frame
  `0x9731a0` asks IsActivated; if that SUCCEEDS the game forces its wish off unless A, B and C pass and writes it back
  into `r_stereo_enable` (→ one eye when windowed). So fake mode answers IsActivated with an error (-140), and the
  console setting alone keeps both eyes.
- **Eye shift is the game's own** (supersedes the 2026-10-01 note that it was the driver's job): per eye,
  clip.x += sign·S·(w − convergence), S = `r_stereo_separation` × `r_stereo_eye_separation`, taken at device set-up
  from GetSeparation×0.01 and GetEyeSeparation; convergence is the game's own `r_stereo_convergence` (0.35). Our
  fake answers 50 % and 0.1 (settable in `nvapi_stereo.ini`).
- **d3d9 capture**: at each SetActiveEye (handed over from our nvapi), the back buffer is copied into that eye's half
  of a double-width surface; at Present it is stretched back over the back buffer. Switch files are re-read each
  second.
- UAC at every launch: Steam re-runs the DirectX installer (`HKLM\SOFTWARE\WOW6432Node\Valve\Steam\Apps\98400` has
  `vcredist` but no `directx`).

## 🏆 2026-10-07 (evening, `/lm`): IN THE OPENXR HEADSET SIMULATOR

Folded and deleted: inbox `2026-10-07-pd-openxr-bridge.md`. Evidence: `dev-archive/recon/2026-10-07-in-the-headset-simulator/`.

- **Eye numbers** (supersedes "eye 0 is RIGHT"): NVAPI's `NV_StereoActiveEye` is RIGHT = 1, LEFT = 2 `[reported]`; our
  proxies had them backwards. Fixed in d3d9 `ae49c7b1b487`; live, far scenery now sits 32 px further left in the left
  half `[measured 2026-10-07]`. `d3d9_swap_eyes.txt` crosses them if ever needed. (The nvapi log still prints the old
  names; behaviour is right.)
- **OpenXR bridge in the d3d9 proxy** `[verified-live 2026-10-07, n=1]`: `d3d9_openxr.txt` on, `d3d9_vr.ini`
  `runtime_json=` (32-bit runtime; the dev PC uses `openxr_simulator-32.json`), 32-bit `openxr_loader.dll`
  `fb1e06de9653` beside the exe. Own D3D11 device + session on a headset thread, projection layers. Handover by CPU:
  each Present copies the two-eye surface into a ring of 3 GPU copies, reads the oldest finished one back
  (GetRenderTargetData) into a 3-slot CPU frame; the headset thread uploads it. Live: ~14 ms per readback, ~40 new
  frames/s reach the headset, 60 headset frames/s submitted. Speeding this up is the next job.
- The game pauses itself when its window loses focus.
- **Hand-over speed** `[verified-live 2026-10-07, n=1]` (folded from inbox `2026-10-07-pd-faster-handover.md`, which
  supersedes "the WAIT readback is never waited for"): the 14 ms was LockRect waiting for GetRenderTargetData's queued
  copy. ASYNC readback (own system-memory surface per ring slot, locked only after its event query lands;
  `d3d9_readback_async.txt`) costs 1.1 ms and hands over every frame. The game creates 18 MANAGED textures, so D3D9Ex
  would need them re-pooled.

## 🏆 2026-10-07 (late, `/lm`): HEAD TRACKING AND THE HEADSET'S LENS, IN THE SIMULATOR

Folded and deleted: inbox `2026-10-07-pd-headset-fov-and-tracking.md`. Evidence: `dev-archive/recon/2026-10-07-head-tracking-simulator/`.

- **Camera** `[inferred-static 2026-10-07]`: class vtable `0xa8df64`; slot 25 `0x9a9770` per-frame update writes fov
  `+0x2c`, near/far `+0x34/+0x38`, view `+0x40` (fresh from the scene node each frame), eye-0/eye-1/mono projections
  `+0x200/+0x240/+0x280`, products `+0x2c0..`, inverses `+0x80..`/`+0x140..`; slot 26 `0x9a9dd0` publishes into the
  render frame at `0xdcbec0 + 0x560·([0xdcca58]^[0xdcca60])`. Row vectors, right-handed, −z forward = OpenXR's frame.
- **Our wrap of slots 25/26** (vtable patch, checks the exe first) `[verified-live 2026-10-07, n=1]`: headset lens per
  eye (replaces the game's own S/convergence shift), wider culling lens, head rotation into the view before culling,
  pose carried with each picture to the headset layer. Yaw/pitch/roll all follow; the horizon stays level in the
  headset. Head position off until units per metre is measured (camera position is logged).

## 2026-10-07 (`/pd`): THE HUD ON A PANEL AT A SET DISTANCE (built, not yet run in the game)

- Only `font`, `font_out` and `animatix` are per eye: `clip = pos * mWorldToScreen (c0..c3)`, then `clip.x +=
  vHUDStereoParams.x (c29) * factor` `[inferred-static 2026-10-07]` (shader sources). The device is PURE (`0x454`), so
  no constant can be read back; our stand-in copies them as they are set.
- `d3d9_hud.txt` (d3d9 `172eb78aa4ca`, staging `972fcee`): HUD-shader draws with an orthographic `c0..c3` get
  `mWorldToScreen * A_eye`, `c29.x = 0`; `A_eye` puts the screen on a panel `hud_distance_m` ahead (2.0),
  `hud_width_deg` wide (50), through each eye's lens, depth pinned in front of everything `[verified-numerically
  2026-10-07, n=1]` (simulator device test, within 2 px). The game's own packing ("by columns" expected) and its
  HUD matrix being orthographic are `[hypothesis]` until the `hud per s` log line, live. Note
  `modding-notes/2026-10-07-pd-hud-on-a-panel.md`.

## The HUD is 3D on purpose (2026-10-08, `/pd`, static)

`[inferred-static 2026-10-08]`: the HUD item `data/items/hud/hud.rhs` (script `base_templates/item/hud.nut`) spawns two
animatix screens attached to the player: `animatix_hud_3d_stats` at `arm02_attachment` (radar, health, shield, ammo)
and `animatix_hud_3d_bars` at `main_attachment` (bars). They draw in world space, already correct in stereo; leave
them. The flat `animatix_hud_2d` template is referenced by nothing. Screen-space draws are crosshairs, damage
indicators, blood, menus, loading and briefing: those are what the panel (`d3d9_hud.txt`) is for. Note
`modding-notes/2026-10-08-pd-the-hud-is-built-in-3d.md`.

## 🏆 2026-10-16: THE GUN AIMED BY THE CONTROLLER (live, simulator)

The game obeys **SendInput relative mouse** as look input while its window is in front `[verified-live 2026-10-16,
n=1]`: −5.0 counts per degree both axes at this install's sensitivity, mouse right = turn right, down = look down.
Steering the game camera to the controller's aim pose that way (in the camera update, slot 25) turns gun, HUD dial
and aim together; drawing the picture from a body frame locked at switch-on keeps the world still `[verified-live
2026-10-16, n=1]`. Steps reached in ~0.2 s, a moving target followed within ~2°. Whether shots leave along the new
aim is not yet checked. Code `staging/hard-reset-vr/proxy-d3d9/src/hr_aim*.c`, switch `d3d9_aim.txt`.

## 2026-10-16: input for the motion controllers

The exe imports XINPUT9_1_0.dll XInputGetState / XInputSetState (IAT 0xA4105C / 0xA41058) [inferred-static], plus
raw input and GetAsyncKeyState. Keys and mouse bindings live in the player's binds.cfg (Documents, Hard Reset
Extended, profiles); the pad's button layout is not stored there (s_pad_layout_buttons / _sticks pick a built-in
layout). Pad aim assist: s_pad_autoaim (always / when firing / never), radius, speed. Our controls press the
binds.cfg keys with SendInput and walk through a virtual pad on that import [compile-verified 2026-10-16]; whether the
game takes a pad stick and the mouse together is not yet known [hypothesis]. Note:
modding-notes/2026-10-16-pd-the-motion-controllers-play-the-game.md.

## 🏆 2026-10-17 (`/lm`, dev PC): THE GAME'S OWN GUN MOVED TO THE CONTROLLER (live, simulator)

- The held gun is a **skinned** model: its bones arrive as VS `c28` onward (`float4x3 mSkinning[76]`, three
  registers per bone, one column each, place in each register's last number), already in **world space**, about
  0.5 m from the game's eye. Moving only `c16..c18` (`mObjectToWorld`) moved the HUD dial on the gun, not the gun.
  `[verified-live 2026-10-17, n=1]`
- The view model's object matrix sits exactly at the game camera's eye (0.00 m): the game builds the held gun around
  the eye. `[measured 2026-10-17]`
- Shifting every object and every bone within 0.9 m of the eye by one per-frame move (from the game's hold spot to
  the controller) carried the gun left, up and nearer with the hand. `[verified-live 2026-10-17, n=1]`
- ~~Open: the dial lands wrong; the hold spot is a guess.~~ Both answered the same evening, next section.
- `c28`/`c29` are also `vPPAnimatixUV` / `vHUDStereoParams` in the HUD shaders, so the bone path only accepts calls
  that start on a whole bone (`(start-28) % 3 == 0`) and only moves bones near the eye.
  Notes: `modding-notes/2026-10-17-pd-the-gun-at-the-controller.md`.

## 🏆 2026-10-17 evening (`/lm`, dev PC): THE DIAL, THE GRIP, AND NO FOCUS (live, simulator; reader notes folded)

**The dial.** The HUD item is its own skinned model (skeleton Root, main, arm_pivot, arm01, arm02, arm_end; 5 bones,
the 15-register c28 uploads), and its numbers and arcs are two animatix screens on 1x1 quads (`hud\hud3d.aix`)
`[inferred-static 2026-10-17]`. Near the camera, with `r_animatix_pp_enable` on, they go through a post-process route:
`animatix.hlsl` (RENDER_TO_TEXTURE, reads only `mWorldToScreen`) draws into `#rtAnimatixTarget`, then
`ppAnimatix.hlsl` draws the quad and samples that target at a rectangle the CPU works out from where the GAME thinks
the dial is (0x96c6e0; `vPPAnimatixUV` uploaded alone at c28 by 0x96e83d), with alpha inverted, so a moved quad
samples an empty patch and shows as a black slab `[inferred-static 2026-10-17]`. With `r_animatix_pp_enable "0"` the
direct route draws it (c16..c18 plus a per-eye shift in c29): live, the dial keeps its numbers and moves with the
gun `[verified-live 2026-10-17, n=1]` (pictures). The pp route exists for distortion, colour fringing and
desaturation, which the VR screen-effects rule switches off anyway. Set in the profile's `config.cfg`.

**The grip.** The gun skeleton's root sits at (0.23, -0.37, -0.23) m in the game camera's frame (x right, y up, -z
ahead) and the dial set at (-0.31, -0.35, -0.25) `[measured 2026-10-17]`. `d3d9_vr.ini [gun] grip = 0.23, -0.37,
-0.23` puts the handle in the hand in the headset pictures `[verified-live 2026-10-17, n=1]` (by eye).

**Risks in the gun mover (reader)** `[inferred-static 2026-10-17]`: the bone path takes any c28+ upload of 3+
registers on a bone boundary, and `decal.hlsl` uses c28 (`mProjection`) and c31 (`mTBN`); the "within 0.9 m" test
reads where the model origin lands under a bone, not the bone itself. Neither seen live yet (bones held = bones
every second) `[measured 2026-10-17]`. Fix when needed: classify vertex shaders by what they read
(`staging/hard-reset-vr/reader/hr_vs_kinds.c`, right on 6 of 6 of the game's own shaders
`[verified-numerically 2026-10-17, n=6]`) and move at draw time by role.

**Input and focus** `[inferred-static 2026-10-17]` unless tagged. No DirectInput. Imports `RegisterRawInputDevices`,
`GetRawInputData`, `GetAsyncKeyState`, `GetCursorPos`, `SetCursorPos`, `ClipCursor`, XInput 9_1_0; none of
`GetForegroundWindow`/`GetActiveWindow`/`GetFocus`. Window procedure 0x99ee20: keys go into an event ring (0xbafa48)
and a pressed table (0xbaf92c[vk]); every frame 0x992550 asks `GetAsyncKeyState` for each held key and releases it
if Windows says it is up, so a posted key-down alone lasts one frame. The mouse is read only while the "active" byte
0xdcd570 is set: raw (`s_mouse_raw_input`, 0xdd4c28) through `WM_INPUT` -> `GetRawInputData`, else `WM_MOUSEMOVE`
-> `GetCursorPos` minus the centre (0xdcd574/0xdcd578); raw is registered without `RIDEV_INPUTSINK`. Only
`WM_ACTIVATE` is handled (0x992f90: sets the active bytes, frees the mouse, and with `g_autopause_enabled`
(0xdd6ee0) pauses). XInput IAT slots are 0xA4135C (Get) and 0xA41358 (Set), not the 0xA4105C/0xA41058 written on
2026-10-16.

**No focus, built** (`hr_focus.c`): our d3d9 file subclasses the window and drops `WM_ACTIVATE(WA_INACTIVE)`, hooks
the exe's `GetAsyncKeyState` (ORs in our held keys), `GetRawInputData`, `GetCursorPos`, `SetCursorPos`, `ClipCursor`
(the desktop cursor is left alone while the game is not in front), and posts keys, buttons and mouse moves to the
game's window. Live: with another window in front the aim turned the camera to its target
`[verified-live 2026-10-17, n=1]`, in PLAIN mouse mode. ⚠️ With raw mouse on, the game never called
`GetRawInputData` for our posted `WM_INPUT` (0 answers in ~30 s) `[measured 2026-10-17]`, so `s_mouse_raw_input "0"`
is set in `config.cfg`. Why the raw route ignores it is open. Keys through it: wired, not yet tried live.

**Closing the game.** `WM_CLOSE` posted to the window destroys the window but the game keeps running without one
(only a force-close ends it) `[verified-live 2026-10-17, n=1]`: close with the console `quit` instead.

Notes: `modding-notes/2026-10-17-lm-dial-grip-and-no-focus.md`.

## 2026-10-17 late (`/lm`, dev PC): RAW MOUSE FIXED, THE GUN MOVER BY SHADER ROLE, THE JITTER WAS THE TEST (live, simulator; reader notes folded)

**Raw mouse.** The game's message pump (0x99c500) has no filters and no `GetRawInputBuffer`; the window procedure
sends `WM_INPUT` to 0x9642f0 when 0xdd4c28 is set, which calls `GetRawInputData` (IAT slot 0xa412e0, no cached
pointer) only while the window is active (0xdcd570) AND in relative mouse mode (0xdcd57c; off in menus and the
console) `[inferred-static 2026-10-17]`. The 0-answers result was OUR bug: `hr_focus.c` cleared its one-post-in-flight
flag only inside the `GetRawInputData` hook, so one post the game skipped (likely while the console was open) froze
it for good. Reproduced with a stand-in window at the game's addresses: old code 2 of 7 checks, fixed 7 of 7
`[verified-numerically 2026-10-17, n=1]`. Fix: the subclassed window clears the flag whenever our message passes, a
skipped move is dropped (no jump after the console), a post lost 250 ms is re-sent, and after 40 re-sends never seen
it writes 0 to the cvar (plain mode). Live: raw mode on, the game answered every post (5 of 5) and the camera
reached its target, in front and with another window in front `[verified-live 2026-10-17, n=1 each]`. Both mouse
modes now work for VR.

**Gun mover by shader role** (`hr_vs_roles.c`, `[gun] by_role=1`, default on). Each vertex shader is classified at
`CreateVertexShader` from its constant table (bones at c28 / object matrix c16..c18 / neither / unknown) in a
lock-free table (the device is MULTITHREADED); c28+ uploads are moved only while a bones shader is set, c16..c18
only while an object shader is set; unknown shaders keep the old register rule. The main draw path binds the
shader before uploading constants (0x96e710: 0x8a9a80 -> 0x8a97c0, then the constant loop at 0x96ea80)
`[inferred-static 2026-10-17]`; other draw paths unread. Live: 1226 shaders known, per second ~6800 uploads under
bones shaders, ~13600 under object shaders, ~240 unknown, ~120 bone-like and ~120 object-like uploads left alone,
and the gun and dial still follow the hand `[verified-live 2026-10-17, n=1]`. Test `hr_vs_roles_test.c` 21 of 21 (it
fails when the gate or the classifier is broken on purpose).

**Jitter.** A slow turn by the simulator's own pose sweep (renewed every frame): JITTER in 2 of 35 turning seconds,
both on the sweep's start and stop `[verified-live 2026-10-17, n=1]`; the same turn by 20 head commands a second:
20 of 20 `[measured 2026-10-17, n=1]`. Hand-made head paths step; use the simulator's sweep for jitter checks.

**No-focus keys.** With another window in front the left stick (keys) walked the player 13.5 m backwards in 3 s
`[verified-live 2026-10-17, n=1]`.

Notes: `modding-notes/2026-10-17-lm-raw-mouse-roles-and-smooth-sweep.md`.

## 2026-10-17 night (`/lm`, dev PC): GHOST HAND RECORDS THE HOLDS; THE OFF HAND ON THE FORE-GRIP (live, simulator; reader notes folded)

**Ghost Hand BeG0nE** (lanes rule: a mod with two-handed aim carries it). `src/ghosthand.h` is a C twin of the plugin's
`ghosthand.lua` (same lines, same filer; now also shipped in the plugin's `begone/ghost-hand/`). `hr_ghost.c`: the
headset thread logs each controller (with its tracked flag) every headset frame (`hxr.c locate_hands`); once per
PRESENTED picture (from Present, `ghost_on_present`, using the pose and matrices that picture was built with) the
drawn hands, the hold (0 none, 1 stacked, 2 front), the aim target and the off hand's grip, then the frame mark.
Each two-handed hold is one gesture: "done" when let go with both controllers tracked, "fail" when it ends on a
lost controller. ⚠️ First wiring marked frames from `patch_camera`, which runs ~13 times a game frame: 795 "frames"
a second and a 17.8 MB log in 2 minutes `[measured 2026-10-17, n=1]`; from Present it is 60 a second. Live: stacked
1 of 1 and front 1 of 1 finished, the drawn left hand 1 frame (23 ms) behind its controller
`[verified-live 2026-10-17, n=1]`; the jumps it counts are VR Bench teleporting the hands between poses. Gaps: no
`_need` distance for holds, no weapon parts logged.

**The off hand on the fore-grip** (`[hands] foregrip=1`, `foregrip_ahead_m` 0.30, `foregrip_up_m` 0.04, read when the
hands switch on). The bone dump cannot give a fore-grip point: the logged positions are skinning-matrix
translations (where the model origin lands under each bone), bones 0-3 and 16-26 sit on the grip, 4-13 near
(0.25, 0.02, -0.11), 14-15 behind the camera, and the log line stops at bone 26 `[inferred-static 2026-10-17]`. So
the spot is a fixed offset from the grip along the gun's forward and up, which are the game camera's own axes (the
gun mover shifts, never turns) `[hypothesis]` for the numbers, tuned by eye. `gm_gun_in_local` (hr_gun_math.c) gives
the grip, forward and up in the headset's space through the gun mover's own chain. While the presented picture has
a hold, the off hand is drawn there with its own rotation (the blocky hand has no fingers to wrap a barrel). Live:
in both holds the left hand sits ahead of the right on the gun, and returns to its controller on release
`[verified-live 2026-10-17, n=1, pictures]`. Tests: fore-grip 17/17, Ghost Hand 14/14 (each fails when broken on purpose).

Notes: `modding-notes/2026-10-17-lm-ghost-hand-and-foregrip.md`.

**Smooth turn** (`[controls] turn=smooth`, `smooth_deg_per_s` 120, snap stays the default). Right stick past a 0.20
deadzone, squared curve (half push = a quarter of the rate), by real elapsed time once per presented picture
(`pad_frame_mark` after Present; a gap over 0.25 s only restarts the clock), applied at the START of the camera
update so all ~13 camera updates of a frame share one body turn (snap stays at the end). Test 34/34, fails when the
once-per-frame guard or the direction is broken. Live: "smooth turn 115-121 deg in 39-58 frames" a second at full
push, and the view turned left `[verified-live 2026-10-17, n=1]`. Untested: whether a stick turn reads as smooth to
BeG0nE (it measures head turns).

## 2026-10-17 night (`/lm`, dev PC): THE PAUSE MENU'S FRAMES ARE ONE SHADER; PLACED, THEY COME OUT TOO SMALL (live, simulator; reader note folded)

**Candidates read from the shipped shader sources** (unpacked outside every repo, nothing committed): besides font,
font_out and animatix, three families draw with c0..c3 and no per-eye HUD shift: `texture.hlsl` (mWorldToScreen,
position + COLOR, VERTEX_COLOR / WORLD_SPACE variants), `hudGamma.hlsl` (mWorldToScreen + texture + gamma) and the
assembled `color.vs` (mViewProj at c0..c3, no constant table) `[inferred-static 2026-10-17]`.

**Census build** (`d3d9.dll 1fc47c0b4b51`, staging commit "HUD census and the switch for other flat 2D draws"):
`d3d9_hud_census.txt` logs, each second, every HUD / flat-screen / fixed-function draw grouped by shader + primitive
with what was done to it. `d3d9_hud_more.txt` (off by default) puts other flat c0..c3 draws on the panel (c0..c3 only,
c29 untouched), only after a HUD draw in that eye (`2` as first character: always). Test 31/31.

**Live census** (gameplay 20:24:58-20:25:07, menu 20:25:09-20:25:15): one row exists only in the menu: vertex shader
`0ECC3D20`, kind "c0-3" (it HAS a constant table, so it is not the assembled color.vs), triangles AND lines, ~840 draws
per eye a second, all after the HUD began, all to the screen, flat-screen, all left alone. Its c0..c3 has the same w
parts as the font HUD shaders (-1 -0.9972 0.5 1). The fixed-function draws (fvf 0x42) and the other rows are the same
in menu and gameplay `[verified-live 2026-10-17, n=1]`. So the frames are the reader's first case.

**With `d3d9_hud_more.txt` = 1**: every 0ECC3D20 draw is "placed plain", and the frames move off their flat spot, but
the result is wrong: the menu's fills sit right (centre x 402 / 238 in each 640-px eye, as the lens maths says), while
the frames shrink to a thin column of ticks ~1% of the eye wide inside the fill, at its left edge in the left eye and
its right edge in the right eye (so still not at the panel's depth) `[verified-live 2026-10-17, n=1, pictures]`. Same
matrix in, different result out: the frame shader most likely does not use c0..c3 the way the font shader does
`[hypothesis]`. The reader then found the real cause (next paragraph).

⚠️ The simulator's preview window had been squashed to 1691x235; pictures from it then look flattened. Resized to
1300x760 before the pictures above.

**The cause was the game's scissor rectangle, not the shader** (reader, folded). The placed square sat exactly where
the maths puts the menu (predicted x 373..432 / y 265..325 in the 640-px left eye, measured 374..431 / 265..326) and
the visible strip's edges were exactly the flat list's edges (left eye ticks end at 380 = the flat buttons' right
edge; right eye start at 260 = their left edge) `[measured 2026-10-17, n=1]`: everything outside the list's FLAT
rectangle was cut, at the same pixels in both eyes. The game clips with SetScissorRect: its render-state applier sets
D3DRS_SCISSORTESTENABLE at 0x8a9926 and calls SetScissorRect at 0x8a9959 (the exe's only call; no clip planes)
`[inferred-static 2026-10-17]`. Side fact: the shader cache (`default_cache.bin` inside `data_10_shaders.bin`) holds
478 vertex shaders as plain SM3 bytecode with tables, readable with d3dcompiler_47's D3DDisassemble; 0ECC3D20 is most
likely texture.hlsl WORLD_SPACE + VERTEX_COLOR, a plain `pos * c0..c3` `[hypothesis]`.

**Fix** (`d3d9.dll 377990d19f6a`, staging "move the game's clipping box with the HUD panel"): `hm_hud_scissor` puts
the game's rectangle's corners through the same per-eye panel matrix (bounding box +1 px, clamped; whole picture if a
corner is behind the eye); `hr_hud.c` keeps its own copy of the rectangle (forgotten on SetRenderTarget(0), Reset and
device creation), sets the moved one around each placed draw to the back buffer and puts the game's back after.
`d3d9_hud_scissor.off` leaves it alone. Log line `hud scissor per s:`. Test 38/38 (planted faults caught). Live: the
whole pause menu (frames, buttons, words, and the "quit?" box) shows on the panel, the same in both eyes; with
`d3d9_hud_scissor.off` the boxes go empty again `[verified-live 2026-10-17, n=1]`. ~10,500 placed draws a second had
the scissor test on. Installed with `d3d9_hud.txt` and `d3d9_hud_more.txt` ON (the panel is now the default here).

Menu note: Esc inside the pause menu opens the "quit to main menu?" box, not play; Esc on that box closes it.

## 2026-11-24 (`/lm`, Build PC): CYBORG HANDS FROM BLENDER, FINGERS THAT MOVE (live, simulator; inbox folded)

- **Our hand model format** (`hr_hands_math.c`, `hr_hands_rig.c`): OBJ, metres, the add-on's grip frame (fingers -Z,
  back +Y, thumb +X, left hand; the right is mirrored). `v`, `vn`, `f` in any of the usual forms, n-gons to 64 corners,
  at most 40,000 triangles; one colour (`[hands] colour=`), CPU-lit by one light. Parts named
  `<thumb|index|middle|ring|pinky>_<1..3>[suffix]` move with their segment; `pivot <segment> x y z ax ay az max_deg`
  lines (sidecar `hand_left.pivots`, or `# pivot` in the OBJ) set the joints; positive turn = toward the palm
  (`palm` line, default 0 -1 0); rest pose = open hand. Index follows the trigger, the rest the grip; gun hand: a fixed
  hold `[compile-verified 2026-11-24]`, free-hand curl `[verified-live 2026-11-24, n=1]`. Own depth surface for the
  hands when a rig is loaded. The OBJ parser overran its array on quads without normals before 2026-11-24 (fixed).
- **The cyborg hand** is built by `dev-archive/blender/cyborg_hand.py` (headless Blender), which writes the OBJs per
  pose and the pivots file. Live: 5,876 triangles, 53 moving parts, 15 pivots a hand `[verified-live 2026-11-24, n=1]`.
- **Dock gap:** the game's gun, moved to the controller, sits ~0.1-0.15 m above and ahead of the hand drawn at the
  same controller (pictures) `[verified-live 2026-11-24, n=1]`.
- **Open: which way up.** The OpenXR grip frame (as recalled, not checked here) has +X normal to the palm and -Z
  through the fist, so a held controller would show our palm-down hand rolled ~90 degrees `[hypothesis]`. One look in
  the headset settles it; the rig takes `palm 1 0 0` for that frame.
- **Folded inbox notes:** (1) 2026-10-27 /gr: the Build PC's profile config lacked the dev PC's settings — set on
  2026-11-24 (music 0, raw mouse 0, 1280x720 incl. `r_fullscreen_modes`, `r_animatix_pp_enable 0`). (2) 2026-11-01
  /gd: the jitter recorder's camera-write call fires 2-170 times a picture, so "camera held" seconds cannot be told
  from repeated writes; proposed: write once a picture, at the last write before the eye draws (board row).
  (3) 2026-10-23 /gs: OPEN block stale — re-dated 2026-11-24.
- **Finger rig settings** (`[hands]`, read when the hands switch on): `fingers=0` off; `gun_pose=0` no fixed hold;
  `depth=0|1` (unset = on only with a rig); `curl_test=0..1` for pictures; hold values `gun_grip` 0.80 (middle, ring,
  pinky), `gun_thumb` 0.65, `gun_index` 0.30 to `gun_index_pull` 0.60 with the trigger, `finger_relax` 0.12 minimum.
  Free hand: index = trigger, the rest = grip. The off hand on the fore-grip: every finger at `gun_grip`. The gun hold
  needs the frame to know where the gun is (`gun_local_valid`), so menus always show the free hand. Max degrees by
  default: fingers 80/95/65, thumb 35/45/60. `d3d9_controls_test.txt` does not reach the fingers. Controller values:
  `HrPose.in` trigger/squeeze/stick/buttons from `hxb_read` (hxr.c); no touch sensors read.

## 2026-11-27 (`/lm`, Build PC): WHICH MORPH IS IN HAND, UNLOCK-ALL, A HOLD PER MORPH (live, simulator; reader note folded)

Tefa asked for "different poses for each morph on each weapon", then said the guns "were not meant to be held in the
flat game and have no clear triggers and such, handles", and sent two Meshy handle models (grip, trigger, stock) to
blend into the back of each gun.

- **The ten morphs, key order** `[inferred-static 2026-11-27]`, names seen live on the dial for RIFLE, PLASMA,
  SHOTGUN: CLN (W1) 1 assault rifle, 2 shotgun, 3 grenade launcher, 4 rocket launcher, 5 sticky mine launcher;
  NRG (W2) 1 plasma rifle, 2 shock blaster, 3 electric mortar, 4 particle cannon (railgun), 5 smartgun. Each has an
  alt fire and an "upgrade" variant.
- **Where the game keeps them: Squirrel members, no C++ field** `[verified-live 2026-11-27, n=1 per gun]`:
  `HSQUIRRELVM*` at `[0xADDEDC]` -> root table -> `q_World.qm_User.qm_PC` (int id) -> `q_World.qm_Objects[id]` = the
  player: `.qm_CurrentWeaponSlot` "W1"/"W2", `.qm_oidWeapon` -> `qm_Objects[oid].qm_WeaponMode` 1..5 (1-based, set
  the moment a switch is accepted, before the morph animation). `qm_User.qm_DesiredWeapon` differs from the slot
  during a gun swap. Read from outside and from the add-on (`hr_weapon.c`); a gun switch both ways was followed.
  This build's Squirrel layout (object = {type, value}; table nodes 20 bytes at +0x14, count +0x18; string chars
  +0x1C; instance class +0x10, fields from +0x20 by 8; class members table +0x0C; a member value with bit 0x02000000
  is a field index) `[inferred-static]`, confirmed by every live walk.
- **Locked or not:** `player.qm_Template.Upgrades["kin_M_C" | "el_M_C" | "misc_M_C"].Active` (bool), read live on
  every mode select. Key order -> id: CLN `kin_0, kin_1, kin_3, kin_2, kin_4`; NRG `el_0, el_1, el_3, el_2, el_4`;
  suffix `_0` the mode, `_1` alt fire, `_2` upgrade. **Unlock-all = write Active 1 on the 28 kin/el flags**
  `[verified-live 2026-11-27, n=2]`: all 10 morphs selectable at once, no reload, and the morph pieces show (pictures
  of all 10, side-on: `dev-archive/recon/2026-11-27-morph-poses/`). Built into the add-on as the testing switch
  `d3d9_unlock_all.txt` (once per player object; "misc" in the file also sets player upgrades, without their stat
  effects). Untried second route: console `sqrun <file>` running the game's own `BuyUpgrade` (staging
  `tools/unlockall.nut`). Console `imbad` = immortal `[inferred-static]`. Saves hold the upgrade table, so a save
  made after unlocking keeps it: test on a copy, never on Tefa's own saves.
- **A hold per morph** (`hr_hands_rig.c`, `hr_hands.c`): `d3d9_vr.ini` sections `[pose.cln1]` .. `[pose.nrg5]` with
  `gun` (five curls), `index_pull`, `off` (the other hand on the fore-grip), `foregrip_ahead_m/up_m`, and in
  `hr_gun.c` `gun_grip = x y z` (where that gun's back meets the hand). The fingers blend over `[hands]
  morph_blend_s` when the morph changes; a mode change lands before the gun finishes morphing (CLN clips swap parts
  at "0.9"), so 0.5-1 s suits. Bridge: `pose cln3` forces a morph's hold for pictures, `pose auto`, `pose reload`.
  Live: the add-on read every morph and switched holds by itself `[verified-live 2026-11-27, n=1]`; whether the
  drafts look right is Tefa's call.
- **Handles:** `gun_handle_<morph>.obj` or `gun_handle.obj` beside the exe, drawn in the gun hand while it holds the
  gun, with per-point colours from Blender ("v x y z r g b"). Tefa's two Meshy models slimmed from 382k / 469k to 6k
  triangles each, 42 cm long, muzzle -Z, the back end at the origin
  (`dev-archive/blender/handle_from_glb.py`); pistol grip about 0.27 m (A) / 0.25 m (B) ahead of the back end.
- **Menus with the HUD panel on:** clicks did not reach the main menu; `switch hud off`, `switch aim off`, game in
  front, a real click at 0.497, 0.322 worked (control profile KNOWN.md).
- **Dead ends:** no C++ field holds the mode (all weapon logic is script); hooking the input dispatch of
  `PCSelectWeaponMode` would miss mouse-wheel, scripted and initial modes.
- **The gun ripper and the game's skinning** (reader, from the shipped `compose.hlsl` / `shadow.hlsl` /
  `common.hlsl`) `[inferred-static 2026-11-27]`: skinned verts carry BLENDWEIGHT float4 + BLENDINDICES int4, paired
  crosswise as shipped: `M = bone[ind.w]*w.w + bone[ind.z]*w.x + bone[ind.y]*w.y + bone[ind.x]*w.z`; `mSkinning[76]`
  at c28, float4x3 column-packed (each register one column, .w translation); normal = NORMAL.xyz*2-1 (PACKED_TANGENT),
  vertex colour in the .w's. Stages: s0 diffuse, s2 specular, s4 normal, s6 emissive. Every VB and IB the game makes
  is DEFAULT-pool, so the ripper (`hr_rip.c`, bridge `rip <label>`) keeps CPU copies at Unlock when `d3d9_rip.txt` is
  present (lock-free since the first version hung a level load; `nocopy` reads with Lock(READONLY) instead). Output
  `rips/<label>/gun.obj` in the game camera's frame. **Ripped guns are the game's models: they stay in the game folder,
  never in a repo.**

## 2026-12-17 (`/pd`, Build PC): AMMO AND "RELOAD" ARE SCRIPT OBJECTS; THE COMPILED SCRIPTS CAN BE READ (static)

- `dev-archive/recon/nut_dis.py` lists a compiled script (`.nut`, Squirrel 2.2 stream) as steps with names. This
  build's file format: 16-bit object type tags (1 int, 2 float, 4 string), one byte each for a function's
  "generator" and "variable arguments" `[inferred-static 2026-12-17]`.
- Ammo: `PC.qm_Stats.qm_Tab[weapon.qm_Template.AmmoType]`, a float (`EP1` for the W1 / CLN gun); one
  `SubFrom(AmmoType, EP_cost)` per shot. No C++ field `[inferred-static 2026-12-17]`.
- The game's "reload" is the pause between shots: `weapon.qm_Reloading` holds the time (root `CurrentTime`) from
  which the gun may fire again; `qm_ReloadTime` the pause. Writing a later time there would make the game refuse
  shots by itself (not done).
- Runtime float objects: type `0x00050002` `[inferred-static 2026-12-17]`.
- The game has a sprint (duration, cooldown) and no dash; sprint blur switch: `g_disable_sprint_effects`.
- The add-on reads the ammo chain in `hr_weapon.c` and gates fire with its own magazine (`hr_mag.c`). Detail:
  `modding-notes/2026-12-17-pd-the-ammo-counter-found-and-the-magazine-built.md`.

## 2026-12-17 second (`/pd`, Build PC, Opus): NO USE KEY; GUN AND MODE KEYS; PARTS THROUGH BORROWED BONE SLOTS (static)

- **No use key** `[inferred-static 2026-12-17]`: the binding list has none; `user.nut PCFire(1)` = `SetUse(true)` and,
  with `qm_User.qm_Usable != -1`, no shot. `HandleUseAction` (every update) picks the nearest usable thing a trace from
  the camera reaches (1.5-unit search) into `qm_Usable` (-1 = none). The add-on reads it (`weapon_usable()`).
- **Switching** `[inferred-static 2026-12-17]`: Q / E = `select_weapon 1 / 2` (CLN / NRG), 1..5 = `weapon_mode 1..5`
  of the gun in hand; a mode asked for too soon after a change is queued (`qm_QueueSelectWeaponMode`).
- **Speed**: `SetPlayerSpeed` multiplies `qm_PlayerSpeed` entries into the engine's `PC.SetSpeed`; `SetSpeed` and
  `SetVelocity` are engine names in the exe (a dash route, not followed yet).
- **Parts that move** (HRG3): our draw borrows bone slots of the palette (VS c28 + 3 x slot, 76 bones) and puts the
  game's values back right after; the PURE device means the add-on keeps its own copy of the constants as sent.
- **Inbox 2026-11-28 folded**: a Virtual Desktop 32-bit runtime crash ended Tefa's first Meshy-gun look (not ours,
  n=1); Camera Jitter: the camera trails the head by one frame (85% of pictures carry the pose from before last), on
  the board. Detail: `modding-notes/2026-12-17-pd-moving-parts-free-left-hand-and-the-wheel.md`.

## 2026-12-23 (`/pd`, Build PC, Opus): WHERE THE HEAD POSE AND THE PICTURE GET OLD (static; fixes built, not run)

- The camera is built before the game thread waits for the last picture, so the pose in it ages by that wait. The last
  moment to change it for both eyes is the call at `0x979060` (section 5) `[inferred-static 2026-12-23]`.
  `head_on_frame_start` (first eye change) is already too late: the camera has been copied out by then.
- Our non-waiting readback handed every picture over one Present late by design; `rb_poll` now looks between Presents
  `[measured 2026-12-23]` in a test program, not in the game.
- ⚠️ Camera Jitter's "pose from before last" share says nothing about this game: the pose read and the picture-out line
  come from one thread, the camera from another, and a log with no lag gets 0.32 to 1.00 `[verified-numerically
  2026-12-23]` (F-520). HR-021 was opened on that verdict.
- Detail and the run: `modding-notes/2026-12-23-pd-the-head-pose-and-the-picture-both-came-late.md`.
- **The game can shove the player** (static, for the dash, HR-019): `agent.ApplyForce(CForceInfo(1, x, y, 0), true,
  ignoreCurrentSpeed)`; 250 is what a boss throws you off with. Native: `CBehaviorCreature` virtual `+0x84`, thunk
  `0x515d40`. `SetMovementSpeed` is on the same class; `SetVelocity` is for loose objects only `[inferred-static
  2026-12-23]`. `modding-notes/2026-12-23-pd-the-dash-push-found.md`.

**Model files, read straight from the archives** `[measured 2026-12-30, n=1 model]`: `.rhs` = 32-byte points (half-float
position, tangent, binormal, normal, half-float texture spot, 4 weights, 4 bones), then 16-bit triangles, then 12 bytes; no
header, no names. The matching `.hkx` (Havok 6.6, 32-bit) has the part names, counts, picture set and the bones' rest pose.
Tools: `dev-archive/blender/robots/`; note `modding-notes/2026-12-30-the-games-model-files-can-be-read-small-robots-exported.md`.

## 2026-12-31 (`/pd`, Build PC, Fable): REDUX: RULES GO IN AS TEXT; THE ENGINE'S OWN TWO-EYE LOOP IS STILL THERE ON DIRECT3D 11 (static; inbox folded)

Notes: `modding-notes/2026-12-31-redux-new-rules-go-in-as-text.md`, `2026-12-31-redux-the-plan-for-the-picture-side-FOR-TEFAS-YES.md`. Nothing run. Addresses: `hr.x64.exe`,
base 0x140000000. `[inferred-static 2026-12-31]` unless said.

- **Scripts:** Squirrel 2.2.2 with 64 bit numbers (marks and lengths 8 bytes, floats 4, steps 8, Hard Reset's 16 bit type tag). `nut_dis.py --check` reads all 4,888
  compiled files of `scriptsbin64` to the last byte `[verified-numerically]`. One loader, 0x14003C510: `fa fa` = compiled (reader 0x1400155D0, its only caller), else text,
  compiled by the game. The game itself ships two TEXT files in its compiled folder (`main/common/const.nut`, `cppconst.nut`) `[measured]`.
- **Settings:** `s_scripts_compiled_use` (value 0x140D5FC60) decides `SCRIPT_BINARY` and `SCRIPT_PATH` in 0x14042D8D0; also `s_scripts_dir`, `s_scripts_compiled_dir64`,
  `s_scripts_compiled_file`, `s_custom_modes_dir` (`data/mods/` = the scripts' `MODS_PATH`); a start option `-autoexec:`. Settings files: lines `name "value"`.
- **Picture:** imports `D3D11CreateDevice`, `CreateDXGIFactory1`, `XInputGetState/SetState` only. The frame routine 0x1401484D0 walks an eye range (renderer + 0x12820C8 ..
  + 0x12820CC, set in 0x1401449F0 and 0x140148CC0), calls the driver's "next eye" (0x14076F790) before each when there are two, per-eye camera records of 0xA80 bytes from
  renderer + 0x127F93A. "Is two-eye mode active" and on / off: 0x14013CE10. The driver library: bare name `nvapi64.dll` at 0x14075AFF9, through `nvapi_QueryInterface`.
  `r_stereo_enable / _separation / _convergence / _eye_separation` are all present.
- **Shaders:** sources ship (`data/shaders/`, 75 files, `pc_arch_level2.bin`). One shared block `GlobalCB`, slot b0: `mWorldToScreen`, `mCameraToScreen`, `mWorldToCamera`,
  `vGlobalWind`, `vHUDStereoParams`, `vClipPlaneWS`, `vCameraPosWS`, `vViewportScaleOffset`, `vRenderTargetScale`, `vRenderTargetOffset`, `vPosDecodingParams`,
  `vFogColorMirrorEnabled` (w: 3.0 left eye, 1.0 right eye), fog values `[measured: the files]`. HUD and fonts are shifted per eye in the shader (`animatix.hlsl`, `font.hlsl`).
- **Another maker's VR mod for Redux** (folded from the inbox, /gr 2026-12-23) `[reported 2026-12-23]`: Dimobox, "Dimobox HR Recompilated", VR since 2026-12-17, Steam's
  64 bit Redux only; its second eye is rebuilt from the depth picture. Topic: `external-research/topics/2026-12-23-dimobox-another-hard-reset-redux-vr-mod.md`.
  Tefa 2026-12-23: "hard reset, we keep ours" (on the board).
- **One eye or two (read later the same day)** `[inferred-static 2026-12-31]`: a game-side camera's two-eye mark (camera + 0x9BF) = `r_stereo_enable` not 0 (value 0x140D57510;
  its variable 0x140D574A0) AND |convergence| above a small number (0x140D57484), set in 0x1401D3B80 with the separation (+ 0x9C0 = 0x140D573F4 x 0x140D57364) and the
  convergence (+ 0x9C4). 0x1401D41C0 copies the camera into the frame's view record (0xA80 bytes, two of them taken in turn: table 0x141FEF710 = renderer + 0x127F250; mark at
  + 0x7A8, the two numbers at + 0x7AC / + 0x7B0). 0x1401449F0: eye range = 0 .. 1 + mark, then 0x14013CE10 asks the driver; only a SUCCESSFUL answer can write the setting
  back to off. No "full screen" and no "120" gate as in the 2011 game.
- **Each eye's camera** `[inferred-static 2026-12-31]`: 0x14013A770 works out a set of matrices once a frame (object at renderer + 0x1280AE0; 0x40 bytes each; 0x1401468F0
  picks one by view x 14 + eye from renderer + 0x1280C60). For each eye 0x140146000 builds the shared block (0x260 bytes at renderer + 0x1282500: its + 0xB0 gets -1 for the
  first eye and +1 for the second when two eyes are on, the HUD's shift sign) and sends it with 0x14034F450. Which matrix is which: not read.
