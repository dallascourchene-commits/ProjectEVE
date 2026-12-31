# Orphanim V2 Unified Contract

## Architectural Invariants

1. **Operator-First Scores (`M = P(S, E, I, t)`):** Ship compact scores (`.g16` / JSON recipes + exact residuals), never materialized worlds. EVE 160 (`eve160/Play160.py`) provides the canonical G1 score format and binomial evaluator (`F(n) = sum c_k C(n, k)`).
2. **6-Port K27 Center-Anchor & 720-Degree Closure (`cipher12_k27_guard.py`, `cipher12_prototype_verifier.rs`):**
   - K27 = 27 QBs (3x3x3); Point Zero = `13`.
   - Six inward Cipher12 ports lock strictly to the six invariant face-center stickers (`(1, 1)` on each 3x3 face): `+X=22, -X=4, +Y=16, -Y=10, +Z=14, -Z=12`.
   - Each inward ribbon is a canonical 6-character uppercase ASCII alphanumeric sequence (`[0-9A-Z]{6}`), collision-free across the 6 ports.
   - Spin-1/2 Dirac double cover: one 360-degree turn toggles lift (`+1 -> -1`, `parity = 1`); two full turns (720 degrees) close back to identity (`parity = 0`, `lift = +1`).
3. **CRT Layered Channels (`crt_codec/crt_channel.py`):**
   - Pairwise-coprime moduli enable O(1) single-lane decoding (`s % m_i`) without unpacking sibling lanes.
   - Presets: Agent 61 `(53, 98)` (`M = 5,194`, `u = 3234`, `v = 1961`), EVE 160 `[97, 101, 103]` (`M = 1,009,091`), and Cipher12 `(12, 53)` port+parity/tag packing.
4. **Two-Tier Progressive Widening + Crystalline Rebase (`orphanim_v2/python/orphanim_v2.py`):**
   - **Tier 1 (`FAST_EXACT_GUARDED`):** Deterministic single-candidate workloads execute directly with zero search overhead.
   - **Tier 2 (`ORPHANIM_PROGRESSIVE_WIDEN`):** Multi-candidate or high-uncertainty (`> 0.14`) workloads widen `3 -> 9 -> 27`. Only an admissible lower bound may `PROVEN-PRUNE`; heuristic cooling preserves `COLD` branches as reopenable alternatives (`Cold != False`).
   - **Crystalline 12-Workcell & Meridian Rebase:** Latin 3x3 schedule (`role = (w+2p)%3`, `artifact = (w+p)%3`), W1 reciprocal self-exclusion, strict `PRIVATE_STATE_LEAK` rejection, SHA-256 `semantic_root` (invariant across offsets `0, 1, 2`) vs `trace_root` (distinct), and `27 -> 9 -> 3 -> 1` recursive reduction.
   - **Autonomic Objective Loop:** `plan -> run -> capture_scar -> bounded repair -> falsify -> rebase -> resume` until `PASS` or typed `HOLD`.
5. **V-Glass RS(6,4) Sole Canonical Persistence (`vglass_rs64.py`):**
   - Zero SQLite files. Receipts seal into GF(256) `0x11D` RS(6,4) cartridges with atomic `os.replace()` writes, verified for 15/15 two-shard recovery and 20/20 three-shard HOLD.
