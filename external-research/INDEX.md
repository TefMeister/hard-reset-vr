# Research index

**Last `/gr` pass: 2027-01-02, CHECK-IN.** Inbox drained (one note from the modding lane: our own tool now reads the model files; folded into the 2026-10-23 topic). **Dimobox put out a one-file start for its Hard Reset Redux VR (0.6.30, 2026-12-30):** one program copied beside the game starts VR directly, with no batch file, ReShade setup, DLL copying or INI editing; an Android build of its engine came with it. Nothing in its notes about hands, reloads or the weapon wheel, so nothing here changes our own plan (we keep ours, Tefa 2026-12-23). DXVK had small commits only (shader translator updates, Qualcomm entries). All `[reported 2027-01-02]`.

_Previous: **Last `/gr` pass: 2026-12-23 — CHECK-IN.** Inbox empty. **NEW: someone else's Hard Reset Redux VR mod exists** (Dimobox, first VR build 2026-12-17, newest 0.6.16 of 2026-12-21, Steam 64-bit version only): one topic and a watch-list drop; keep going or pause is Tefa's decision._

_Previous: **Last `/gr` pass: 2026-12-12 — CHECK-IN.** Frame-rate row: the public split between the game's own two-eye way (everything twice) and 3D Vision Automatic / Unity double-wide (scene work once, only the calls twice), so time our forwarded draws to see whose the 2.6 microseconds are; DXVK 3.2.1 turns descriptor heaps off on RTX 50 cards and fixes a shader-compiler lock-up; wiz3D moved; still no Hard Reset VR mod by others; one topic._

_Previous: **Last `/gr` pass: 2026-11-28 — CHECK-IN.** Inbox empty. The 11-28 headset crash inside Virtual Desktop's 32-bit Oculus runtime: no public report of that file crashing; one topic._

_Previous: **Last `/gr` pass: 2026-11-25 — CHECK-IN.** Inbox empty; watch check: one search, still no Hard Reset (Redux) VR mod found. Nothing new._

_Previous: **Last `/gr` pass: 2026-11-14 (check-ins beside the Keeper's sweep of the same day) — CHECK-IN.** Inbox empty; one search found no Hard Reset VR mod. Nothing new._

_Previous: **Last `/gr` pass: 2026-11-07 (estate sweep) — CHECK-IN.** Inbox empty; one combined search found no Hard Reset VR mod; the raw-mouse row is ours to run. Nothing new._

_Previous: **Last `/gr` pass: 2026-10-27 (estate sweep) — CHECK-IN.** Inbox empty. One search on the raw-mouse row found nothing for this game; reading this PC's own profile showed the home PC never got the dev PC's 2026-10-17 settings (pointer sent to the dossier inbox)._

_Previous: Last `/gr` pass: 2026-10-23 (estate sweep) — CHECK-IN. Inbox empty. Looked for a public tool for the game's model files (the dossier's "no tools anywhere"): none found; the one public modding group edited fonts, text, HUD animations and textures only. Topic filed._

_Previous: **Last `/gr` pass: 2026-10-07 (estate sweep) — CHECK-IN.** Inbox empty. SteamVR 2.17 (2026-09-10) ships a 32-bit OpenXR runtime, which answers the home-PC row's first question; topic filed and a pointer sent to the dossier inbox._

_Previous: **Last `/gr` pass: 2026-10-04 (estate sweep) — CHECK-IN.** Inbox empty. Read our fake `nvapi.dll` against wiz3D's Hard Reset fix: ours always answers "stereo not activated", the answer wiz3D found makes the game drop to mono; pointer sent to the dossier inbox._

_Previous: **Last `/gr` pass: 2026-09-29 (estate sweep) — CHECK-IN.** The open-source wiz3D stereo wrapper lists Hard Reset as a 3D Vision Direct Mode game that draws both eyes itself, and got it working in September 2026; topic filed and a pointer sent to the dossier._

_Previous: **Last `/gr` pass: 2026-09-23 (estate sweep) — CHECK-IN.** Checked phunkaeg's *VR Modding Playbook*: no entry for this engine or game. Nothing new.

_Previous: **Last `/gr` pass: 2026-09-17 (estate sweep) — CHECK-IN.** First pass: folder bootstrapped; one short topic confirming the loose-file priority and console key in public, and noting that nothing public covers `r_stereo_enable`._

Every research topic gathered for this project, newest first. Each row links to a self-contained
write-up in `topics/`. Status tags:

- 🆕 **new** — found, not yet acted on by the modding side.
- 👀 **looked at** — the modding side has read it; no verdict yet.
- ✅ **used / confirmed** — acted on, and it held.
- ❌ **dead end** — tried, and it did not work (kept so it is not re-proposed).

| Date | Topic | Status | Why it matters |
| --- | --- | --- | --- |
| 2026-12-23 | [Another Hard Reset Redux VR mod: Dimobox, first VR build 2026-12-17](topics/2026-12-23-dimobox-another-hard-reset-redux-vr-mod.md) | 🆕 | A watch-list trigger (Tefa decides). It rebuilds the second eye from depth and works on the 64-bit Direct3D 11 Redux; ours renders both eyes for real. Several of its choices are worth comparing with ours (weapon wheel, one free grab per new item, controller lost behind the back, mirror of both eyes). |
| 2026-12-12 | [Halving the doubled draws: draw once, repeat each draw for the second eye ourselves; DXVK 3.2.1 on RTX 50 cards](topics/2026-12-12-draw-once-reissue-per-eye-and-dxvk-3-2-1.md) | 🆕 | The game's Direct Mode runs its whole scene work per eye; the Automatic way repeats only the calls. Time our forwarded draws to split the 2.6 us; count per-eye shadow-map draws; check the DXVK log for descriptor heaps before moving to 3.2.1. |
| 2026-11-28 | [A crash inside Virtual Desktop's 32-bit Oculus runtime](topics/2026-11-28-virtual-desktop-32-bit-runtime-crash.md) | 🆕 | No public report of `VirtualDesktop.LibOVRRT32_1.dll` crashing; why an Oculus-API DLL is loaded at all is the open question. |
| 2026-10-23 | [No public tool for the model files](topics/2026-10-23-no-public-tool-for-the-model-files.md) | ✅ | Searched negative stands for PUBLIC tools; since 2026-12-30 our own reader opens the model files (outcome at the foot of the topic). |
| 2026-10-07 | [SteamVR 2.17 ships a 32-bit OpenXR runtime](topics/2026-10-07-steamvr-2-17-ships-a-32-bit-openxr-runtime.md) | 🆕 | Answers the home-PC row: point `runtime_json=` at `steamxr_win32.json`, VDXR as fallback |
| 2026-09-29 | [Hard Reset is listed as a 3D Vision "Direct Mode" game: it may draw each eye itself](topics/2026-09-29-hard-reset-is-a-3d-vision-direct-mode-game.md) | 🆕 | Answers the NVAPI `[PD]` row's question in public: the game may render both eyes itself, and an `nvapi.dll` of ours could switch that on |
| 2026-09-17 | [Public notes confirm loose files override archives and give the console key; `r_stereo_enable` is undocumented](topics/2026-09-17-loose-files-and-console-public-notes.md) | 🆕 | Backs the loose-shader test already set up, and marks the stereo cvar as ours to find |
