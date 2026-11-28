# 2026-11-28 late (Build PC, Opus, /pd, no game running): where Hard Reset's VR frames go

Tefa: "48 fps is not acceptable unfortunately, can you do work PD with no game running and see where this can be
stuck, because this is an old game and even in VR, should run very well."

## What the kept logs say `[measured 2026-11-27/28, the add-on's own counters, n = 14 runs]`

`dev-archive/perf_from_logs.py` over every kept run (`D:\Lanes Gold Digger\hard-reset-vr\logs`), seconds in play only:

| where / size | draws a frame (both eyes) | frames a second | ms a frame | eye copy ms |
| --- | --- | --- | --- | --- |
| 11-27 save spot (camera -1, 49, 10), 1280x720 | 3,600-3,700 | 82-94 | 10.6-12.2 | 1.6 |
| 11-28 save spot (camera -7, 103, 3, the street), 1280x720 | 6,000-6,100 | 62-69 | 14.5-16.1 | 1.6-1.8 |
| the same, 1920x1080 | 6,000 | 48-53 | 18.9-20.8 | 3.8 |

- The frame time follows the draw count: about 2.6-2.9 microseconds per draw call, whatever the spot. The RTX 5080
  was 40% busy at 1920x1080. **The game is limited by one processor core issuing draw calls**, and VR doubles them
  (the game's own stereo draws the whole scene once per eye: ~3,000 draws an eye on the street).
- On the same core, inside every frame, our add-on copied both eye pictures into the headset hand-over:
  1.6 ms at 1280x720, 3.8 ms at 1920x1080 (that is most of the 1280 -> 1920 loss besides the GPU work).
- Our per-call hooks are light: shader roles by hash table, HUD shaders a short list, the gun mover's matrix checks
  (~4,900 constant uploads and ~12,700 bone matrices a frame: well under a millisecond). The device's MULTITHREADED
  flag is the game's own (passed through), not ours. The ripper hooks nothing without `d3d9_rip.txt`.

## Built, compile-verified, installed SWITCHED OFF `[compile-verified 2026-11-28]`

1. **The eye copy on its own thread** (`d3d9_readback.c`): the game thread locks the landed memory surface and a copy
   thread does the memcpy + hand-over; the surface is unlocked at a later Present (waited for only if the ring comes
   round first). Log line says which, and counts waits and skips. `d3d9_vr.ini [xr] readback_copy_thread=1` turns it
   on (installed as 0). Expected: -1.6 ms a frame at 1280x720 (63 -> ~70 fps), -3.8 ms at 1920x1080 (48 -> ~58).
2. **DXVK under the add-on** (`d3d9_proxy.c`): with `d3d9_dxvk.txt` AND `d3d9_dxvk.dll` beside the exe, DXVK's D3D9
   (v3.2, 2026-11-26, x32 `d3d9.dll` renamed; sha256 6db168cd...) is loaded as the "real" d3d9 instead of Windows'
   own. DXVK does the driver work on its own thread, the usual cure for draw-call-bound DX9 games `[hypothesis]` for
   this game: the game's NVAPI stereo goes through our nvapi stand-in, not the driver, so it should not care.
   `d3d9_dxvk.dll` is in the game folder; the switch file is NOT.
- Game folder backup: `_backup-2026-11-28-before-copy-thread` (the old d3d9.dll and ini). Self-tests: 21 pass;
  `d3d9_hud_selftest` fails 4 HUD checks on the code from BEFORE this change too (a stale test, on FAULTS.md); it
  never reaches the headset copy, so it proves nothing about change 1.

## Game settings that can cut draws (names from the exe, untried)

`r_shadows` (0/1), `r_shadows_directional`, `r_shadows_point`, `r_shadows_spot`, `r_shadows_caster_cull_size`
(skip small shadow casters), `r_lights_min_size`, `r_offscreen_min_distance`, `r_draw_decals`, `r_particle_quality`.
Shadow maps are very probably drawn once per eye by the game's stereo; how many of the 6,000 draws they are is the
first thing to measure (`r_shadows 0` live through the console, then back).

## The next run (simulator, behind Tefa's windows), each step measured on the street spot

1. baseline; 2. `readback_copy_thread=1`; 3. + `d3d9_dxvk.txt`; 4. console `r_shadows 0` (only to measure the
share), then `r_shadows_caster_cull_size` up. Then the same at 1920x1080. The game is back on 1280x720 now.

## 23:30-23:50, measured on the simulator at the street spot, 1280x720 (Tefa's yes) `[measured 2026-11-28, n=1 each, 10 s]`

| step | frames a second (median) | draws a frame | eye copy |
| --- | --- | --- | --- |
| A as before | 61 | 6,046 | 1.63 ms on the game thread |
| A + console `r_shadows 0` | 62 | 5,495 | |
| B the copy on its own thread | 63 | 6,047 | 1.71 ms on its own thread; every frame handed over, 0 waits, 0 skips |
| C B + DXVK 3.2 | the level never finished loading | | |

- Shadows are ~550 of the ~6,000 draws and worth ~1 frame a second: not the lever. The copy thread works but gives
  only ~2 (expected ~6): the frame is not one simple sum.
- **DXVK**: `hardreset_d3d9.log` "DxvkMemoryAllocator: Memory allocation failed, size 6668960" with the graphics card's
  memory almost empty: the game ran out of its own address space. `hardreset.exe` is 32-bit WITHOUT the
  large-address-aware flag (characteristics 0x103): 2 GB in all. The load hung on its loading screen (bar not moving,
  console `quit` ignored); the save was untouched (fingerprint acc930ad...).
- Our own share of the 2 GB: the 10 graft files (~23 MB each, kept whole) plus their textures' copies in the managed
  pool, ~450 MB, though only 4 files differ (cln3-5 the same, nrg1-5 the same). `hr_graft.c` now loads a file that is
  byte for byte the same as an earlier morph's only once and shares it `[compile-verified]`, saving ~270 MB.
  Not yet installed (the hung game holds d3d9.dll).
- Left on: `readback_copy_thread=1`, `d3d9_dxvk.txt` present (take it away before Tefa's next run unless DXVK is
  made to fit).

## 23:50-00:06, the 4 GB flag and DXVK (Tefa: "6 quit it 7 yes please"; "7 yep") `[measured 2026-11-29, n=1 each]`

- The hung DXVK game had closed by itself at 23:50:33 before it was ended (the log: the runtime ended the session).
- **`HardReset.exe` given the large-address-aware flag** (characteristics 0x103 -> 0x123, PE checksum 0x6ede62 ->
  0x6ede82; 2 bytes; no SteamStub section, so no DRM wrapper). Original beside it: `HardReset.exe.original-before-4gb-patch`
  (sha256 eb41286a07dec8b2...). Steam's "verify files" would also put the original back.
- DXVK + 4 GB: crashed at start, before CreateDevice. `crash.txt` 23:58: EXCEPTION_ACCESS_VIOLATION writing
  0x7064E280 inside Steam's overlay (`gameoverlayrenderer.dll`, near VulkanSteamOverlaySetWindowType /
  OverlayHookD3D3); memory then: 3.7 GB free, so the flag itself works. Its "Saved dump file" box ignored posted
  BM_CLICK and WM_COMMAND IDOK; Tefa clicked it.
- 4 GB alone (Windows' d3d9, copy thread): 60 fps (59-62), 6,031 draws a frame: no harm, no gain.
- **DXVK + 4 GB + Steam overlay's Vulkan layer off** (`d3d9_proxy.c` sets `DISABLE_VK_LAYER_VALVE_steam_overlay_1=1` for
  the process just before loading DXVK): no crash, no DXVK errors, level loaded. In play: **68 fps median (52-75),
  6,050 draws a frame, the graphics card 32% busy**, against 60-63 without DXVK at the same spot. About +10%.
- Two DXVK faults seen: (1) behind Tefa's windows the game paused itself (pause menu up twice; the add-on's focus
  keeper reported 0 hidden deactivations, so the game learnt of the lost focus some other way under DXVK);
  (2) a 2-second stall (3-4 fps) when play resumed: DXVK building shaders the first time it sees them.
- What this says: even with the driver work moved to another core, the game stays near 70 with the card a third
  busy. The rest is the game's own processor work for two eyes (it walks and sets up the scene once per eye).
- Left for Tefa's next start: DXVK switched OFF (`d3d9_dxvk.txt` removed; `d3d9_dxvk.dll` stays), the copy thread ON
  (`readback_copy_thread=1`, every frame handed over, no waits), the shared graft files, the 4 GB flag ON,
  1280x720. Save untouched (acc930ad...).
