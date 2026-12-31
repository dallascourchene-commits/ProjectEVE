# AuraOS — Unified Score Core, CRT Codec & Orphanim V2 Staging Repo

Clean, offline-first Git staging repository merging:

1. **EVE 160 Score Core (`eve160/`)** — Verbatim copy of Work Agent 5's score player, binary `.g16` format, relation-only replay engine, and 6-port / 720-degree K27 geometry (`Play160.py`, `Carry160.py`, `Score160.js`, `View160.js`, `GardenPlayer160.html`, `Triad160.g16` [84 B], `LiveTriad160.g16` [2,583 B]). Large monolithic files (`GardenTriMeta160.html`, raw `P1755875` cartridge) are intentionally excluded from Git and pinned by SHA-256 in `eve160/Sources160.json`.
2. **Agent 61 CRT & Mixed-Radix Codec (`crt_codec/`)** — Verbatim upstream test/receipt (`@macro_crt_53_98`, `M = 5,194`, weights `3234 / 1961`, 3-symbol 38-bit block packing) plus a reusable stdlib module (`crt_channel.py`) supporting Agent 61 `(53, 98)`, EVE 160 `[97, 101, 103]`, and Cipher12 6-port + 720-degree parity lane separation.
3. **Orphanim V2 (`orphanim_v2/`)** — Headless Python (stdlib-only) and zero-dependency Rust (`aura-orphanim-core`) implementation unifying:
   - **Tier 1 (`FAST_EXACT_GUARDED`) vs Tier 2 (`ORPHANIM_PROGRESSIVE_WIDEN` `3 -> 9 -> 27`)**
   - **HyperWinston consequence-field pruning (`PROVEN-PRUNE / HOT / COLD`; `Cold != False`)**
   - **Crystalline 12-Workcell Latin 3x3 rotation** (`role(w,p) = (w+2p)%3`, `artifact(w,p) = (w+p)%3`), W1 reciprocal self-exclusion, strict `PRIVATE_STATE_LEAK` guard, SHA-256 rotation-invariant `semantic_root` vs rotation-distinct `trace_root`, and Meridian `27 -> 9 -> 3 -> 1` rebase
   - **Autonomic Objective repair loop** (`plan -> run -> scar -> repair -> falsify -> rebase -> resume` until `PASS` or typed `HOLD`)
   - **Cipher12 6-port K27 center-anchor + 720-degree double-cover parity guard** (`+X:22, -X:4, +Y:16, -Y:10, +Z:14, -Z:12`, Point Zero `13`)
   - **V-Glass RS(6,4) GF(256) `0x11D` atomic persistence** (zero SQLite; 15/15 two-shard recovery, 20/20 three-shard HOLD)

## Quick Verification

```powershell
# Python end-to-end suite (EVE 160 + Agent 61 CRT + Cipher12 K27 + V-Glass RS(6,4) + Orphanim V2)
python -B verify_all.py

# Rust unit tests (via WSL cargo or local Rust toolchain)
wsl -e bash -lc "cd /mnt/c/Users/pjtra/AuraOS-Score-Orphanim-Stage/orphanim_v2/rust && ~/.cargo/bin/cargo test"
```

## Push to a New GitHub Repository

```powershell
# Create a new repo with GitHub CLI and push the staged main branch:
gh repo create AuraOS-Score-Orphanim-V2 --private
wsl -e bash -lc "cd /mnt/c/Users/pjtra/AuraOS-Score-Orphanim-Stage && git remote add origin <REPO_REMOTE_URL> && git push -u origin main"
```

## Scope & Authority

- `authority: "NONE"` across all staged modules and receipts.
- Read-only toward Amelia, Aster, WA5, WA7, and existing local workspaces.
- Zero SQLite dependencies; V-Glass RS(6,4) is the sole canonical receipt persistence format.
