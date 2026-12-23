# 2026-12-23: is the head pose late, and where

- `hr21_order.py <folder of jitter_log_check.py> <folder for the made-up logs>`: made-up jitter logs in Hard Reset's own
  thread order, with no lag, given to the real Camera Jitter checker unchanged. It calls 32 to 100% of the pictures
  "pose from before last" at most settings: its verdict cannot be used on this game (fault F-520).
- `regs.py <hardreset.exe> <address> ...`: which registers a function reads before it writes them. Used to show that
  `0x973700` (the camera copy we wrap) and `0x96af70` (called right after it) take nothing in registers. Needs
  `pefile` and `capstone`.

Note: `modding-notes/2026-12-23-pd-the-head-pose-and-the-picture-both-came-late.md`.
