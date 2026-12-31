"""Orphanim V2: Unified Two-Tier Adaptive Search + Crystalline 12-Workcell + Autonomic Repair Core.

Merges:
- D32.0 Tier 1 (FAST_EXACT_GUARDED) vs Tier 2 (ORPHANIM_PROGRESSIVE_WIDEN 3 -> 9 -> 27)
- HyperWinston consequence-field pruning (PROVEN-PRUNE / HOT / COLD; Cold != False)
- Crystalline Orphanim V0.15 Latin 3x3 rotation, W1 reciprocal self-exclusion, Meridian 27->9->3->1
  rebase, SHA-256 semantic_root (rotation-invariant) vs trace_root (rotation-distinct)
- Autonomic Objective loop (plan -> run -> scar -> repair -> falsify -> rebase -> resume)
- V-Glass RS(6,4) canonical persistence (zero SQLite)
"""
from __future__ import annotations

import hashlib
import json
import secrets
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from vglass_rs64 import pack_vglass_cartridge, write_vglass_atomic

ROLES = ("Author", "Challenge", "Verify")
ARTIFACTS = ("A", "B", "C")
WIDEN_SCHEDULE = (3, 9, 27)


def sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


# ---------- 1. HyperWinston Consequence-Field Pruning (PROVEN-PRUNE / HOT / COLD) ----------

@dataclass(frozen=True)
class Candidate:
    cid: str
    heuristic_score: float       # Lower is better (salience/estimate; NEVER destroys a branch)
    admissible_lower_bound: float  # Proven mathematical lower bound (ONLY thing that can prune)
    exact_eval: Callable[[], float]
    payload: dict[str, Any] = field(default_factory=dict)


def progressive_widen_search(
    candidates: list[Candidate],
    uncertainty: float = 0.0,
    widen_threshold: float = 0.14,
) -> dict[str, Any]:
    """Tier 1 exact bypass or Tier 2 3->9->27 widening preserving COLD reopenability."""
    if not candidates:
        return {"status": "HOLD_EMPTY_FRONTIER", "tier": "NONE", "authority": "NONE"}

    if len(candidates) == 1 and uncertainty <= widen_threshold:
        c = candidates[0]
        cost = c.exact_eval()
        return {
            "status": "PASS",
            "tier": "TIER_1_FAST_EXACT_GUARDED",
            "authority": "NONE",
            "winner": {"cid": c.cid, "cost": cost, "payload": c.payload},
            "evaluated": 1,
            "proven_pruned": [],
            "cold_alternatives": [],
        }

    ranked = sorted(candidates, key=lambda c: (c.heuristic_score, c.cid))
    evaluated: dict[str, float] = {}
    proven_pruned: list[str] = []
    incumbent_cid: str | None = None
    incumbent_cost: float = float("inf")
    widths_used: list[int] = []

    for width in WIDEN_SCHEDULE:
        widths_used.append(width)
        hot_batch = ranked[:width]
        for c in hot_batch:
            if c.cid in evaluated or c.cid in proven_pruned:
                continue
            if c.admissible_lower_bound >= incumbent_cost:
                proven_pruned.append(c.cid)
                continue
            cost = c.exact_eval()
            evaluated[c.cid] = cost
            if cost < incumbent_cost:
                incumbent_cost = cost
                incumbent_cid = c.cid

        # Partition remaining unexamined frontier: ONLY admissible lower bound can PROVEN-PRUNE
        surviving_cold: list[Candidate] = []
        for c in ranked[width:]:
            if c.cid in evaluated or c.cid in proven_pruned:
                continue
            if c.admissible_lower_bound >= incumbent_cost:
                proven_pruned.append(c.cid)
            else:
                surviving_cold.append(c)

        # Stop early ONLY if no surviving COLD candidate can beat incumbent AND uncertainty is low
        if not surviving_cold and uncertainty <= widen_threshold:
            break
        # Continue widening if any surviving lower bound can still beat incumbent or uncertainty > 0.14
        if not surviving_cold and width >= 9:
            break

    cold_reopenable = [
        {"cid": c.cid, "lower_bound": c.admissible_lower_bound, "heuristic": c.heuristic_score}
        for c in ranked
        if c.cid not in evaluated and c.cid not in proven_pruned
    ]
    winner_obj = next(c for c in candidates if c.cid == incumbent_cid)
    return {
        "status": "PASS",
        "tier": "TIER_2_ORPHANIM_PROGRESSIVE_WIDEN",
        "authority": "NONE",
        "widths_used": widths_used,
        "uncertainty": uncertainty,
        "winner": {"cid": winner_obj.cid, "cost": incumbent_cost, "payload": winner_obj.payload},
        "evaluated_count": len(evaluated),
        "proven_pruned_count": len(proven_pruned),
        "cold_alternatives": cold_reopenable,
        "cold_preserved": True,
    }


# ---------- 2. Crystalline 12-Workcell Latin 3x3 Rotation & Meridian Rebase ----------

def latin_role_artifact(worker: int, phase: int, offset: int = 0) -> tuple[str, str]:
    """M249-M253 Latin 3x3 schedule: each worker holds every role & touches every artifact once."""
    w = (worker + offset) % 3
    role = ROLES[(w + 2 * phase) % 3]
    artifact = ARTIFACTS[(w + phase) % 3]
    return role, artifact


def run_crystalline_triad(
    triad_name: str,
    task_seed: str,
    rotation_offset: int = 0,
    leak_fault: bool = False,
) -> dict[str, Any]:
    """Run 3 isolated workers across 3 phases with W1 reciprocal self-exclusion & leak guard."""
    private_seeds = [secrets.token_hex(8) for _ in range(3)]
    prev_roots: list[str] = ["GENESIS", "GENESIS", "GENESIS"]
    semantic_contributions: list[dict[str, str]] = []
    trace_events: list[dict[str, Any]] = []

    for phase in range(3):
        phase_roots = ["", "", ""]
        for w in range(3):
            role, artifact = latin_role_artifact(w, phase, rotation_offset)
            # W1 reciprocal self-exclusion: receive ONLY the other two workers' prior roots
            peer_roots = sorted(prev_roots[j] for j in range(3) if j != w)
            # Canonical semantic contribution depends on (triad, task, artifact, role, peer_roots),
            # NOT on which physical worker seat executed it -> rotation-invariant semantic_root.
            sem_payload = {
                "triad": triad_name,
                "task": task_seed,
                "artifact": artifact,
                "role": role,
                "peers": peer_roots,
            }
            if leak_fault and w == 1 and phase == 1:
                sem_payload["leaked"] = private_seeds[w]

            serialized = json.dumps(sem_payload, sort_keys=True)
            for ps in private_seeds:
                if ps in serialized:
                    raise RuntimeError("PRIVATE_STATE_LEAK: worker private seed escaped boundary")

            sem_hash = sha256_json(sem_payload)
            phase_roots[w] = sem_hash
            semantic_contributions.append({"artifact": artifact, "role": role, "hash": sem_hash})
            trace_events.append(
                {
                    "phase": phase,
                    "worker": w,
                    "offset": rotation_offset,
                    "role": role,
                    "artifact": artifact,
                    "hash": sem_hash,
                }
            )
        prev_roots = phase_roots

    # Sort contributions canonically so semantic_root is invariant under rotation_offset 0/1/2
    semantic_root = sha256_json(sorted(semantic_contributions, key=lambda x: (x["artifact"], x["role"])))
    trace_root = sha256_json(trace_events)
    return {
        "triad": triad_name,
        "rotation_offset": rotation_offset,
        "private_context": "NOT_EXPORTED",
        "touches": 9,
        "semantic_root": semantic_root,
        "trace_root": trace_root,
    }


def run_crystalline_cell(task_seed: str, rotation_offset: int = 0) -> dict[str, Any]:
    """Execute 3 outer triads + 1 REOPENABILITY triad + non-competing Meridian center rebase."""
    outer = [
        run_crystalline_triad(name, task_seed, rotation_offset)
        for name in ("OUTER_A", "OUTER_B", "OUTER_C")
    ]
    outer_sem_digest = sha256_json(sorted(t["semantic_root"] for t in outer))
    reopen = run_crystalline_triad("REOPENABILITY", outer_sem_digest, rotation_offset)
    meridian_semantic_root = sha256_json(
        {"outer": sorted(t["semantic_root"] for t in outer), "reopen": reopen["semantic_root"]}
    )
    meridian_trace_root = sha256_json(
        {"outer": [t["trace_root"] for t in outer], "reopen": reopen["trace_root"]}
    )
    return {
        "schema": "aura.orphanim_v2.cell.v1",
        "meridian_mode": "COLLECT_WITNESS_REDUCE_REBASE",
        "archangel_touches": 36,
        "gate24_states": 24,
        "rotation_offset": rotation_offset,
        "semantic_root": meridian_semantic_root,
        "trace_root": meridian_trace_root,
    }


def run_recursive_27_to_1(objective_id: str, rotation_offset: int = 0) -> dict[str, Any]:
    """Recursive 27 -> 9 -> 3 -> 1 Meridian reduction."""
    leaves = [
        run_crystalline_cell(f"{objective_id}:leaf:{i:02d}", rotation_offset)["semantic_root"]
        for i in range(27)
    ]
    lvl9 = [sha256_json(leaves[i : i + 3]) for i in range(0, 27, 3)]
    lvl3 = [sha256_json(lvl9[i : i + 3]) for i in range(0, 9, 3)]
    root = sha256_json(lvl3)
    return {
        "objective_id": objective_id,
        "reduction": "27->9->3->1",
        "leaf_count": 27,
        "total_touches": 27 * 36,
        "root": root,
    }


# ---------- 3. Autonomic Objective Loop (plan -> run -> scar -> repair -> rebase) ----------

@dataclass
class ObjectiveSpec:
    objective_id: str
    evaluate: Callable[[dict[str, Any]], tuple[bool, str, dict[str, Any]]]
    repair: Callable[[dict[str, Any], str], dict[str, Any] | None]
    state: dict[str, Any]
    max_repairs: int = 3


def run_autonomic_objective(
    spec: ObjectiveSpec,
    vglass_out_path: Path | None = None,
) -> dict[str, Any]:
    """Pursue objective, preserve scars on failure, test bounded repairs, rebase, seal in V-Glass."""
    state = dict(spec.state)
    scars: list[dict[str, Any]] = []
    repairs: list[dict[str, Any]] = []

    for attempt in range(spec.max_repairs + 1):
        ok, reason, evidence = spec.evaluate(state)
        if ok:
            cell = run_crystalline_cell(f"{spec.objective_id}:{sha256_json(evidence)}", rotation_offset=0)
            receipt = {
                "schema": "aura.orphanim_v2.objective_receipt.v1",
                "authority": "NONE",
                "objective_id": spec.objective_id,
                "status": "PASS",
                "attempts": attempt + 1,
                "scars": scars,
                "repairs": repairs,
                "evidence": evidence,
                "meridian_cell": cell,
                "sqlite_used": False,
            }
            if vglass_out_path is not None:
                cart = pack_vglass_cartridge(receipt, {"objective_id": spec.objective_id, "status": "PASS"})
                receipt["vglass_sha256"] = write_vglass_atomic(vglass_out_path, cart)
            return receipt

        scar = {
            "attempt": attempt + 1,
            "reason": reason,
            "evidence": evidence,
            "state_sha256": sha256_json(state),
        }
        scars.append(scar)
        if attempt == spec.max_repairs:
            break
        patched = spec.repair(dict(state), reason)
        if patched is None:
            break
        repairs.append({"attempt": attempt + 1, "from_sha": scar["state_sha256"], "to_sha": sha256_json(patched)})
        state = patched

    receipt = {
        "schema": "aura.orphanim_v2.objective_receipt.v1",
        "authority": "NONE",
        "objective_id": spec.objective_id,
        "status": "HOLD",
        "attempts": len(scars),
        "scars": scars,
        "repairs": repairs,
        "sqlite_used": False,
    }
    if vglass_out_path is not None:
        cart = pack_vglass_cartridge(receipt, {"objective_id": spec.objective_id, "status": "HOLD"})
        receipt["vglass_sha256"] = write_vglass_atomic(vglass_out_path, cart)
    return receipt


def self_test(tmp_vglass: Path | None = None) -> dict[str, Any]:
    # A. Tier 1 fast exact bypass
    t1 = progressive_widen_search([Candidate("exact_0", 0.0, 0.0, lambda: 42.0)])
    assert t1["tier"] == "TIER_1_FAST_EXACT_GUARDED" and t1["winner"]["cost"] == 42.0

    # B. Tier 2 adversarial salience noise test: true optimum hidden at rank 12 (outside top-3 beam)
    cands = []
    for i in range(27):
        true_cost = 1.0 if i == 11 else 50.0 + i
        lb = 0.5 if i == 11 else 60.0 + i
        heur = 25.0 if i == 11 else float(i)  # Adversarial salience hides i==11 past width=3
        cands.append(Candidate(f"cand_{i:02d}", heur, lb, lambda tc=true_cost: tc))
    t2 = progressive_widen_search(cands, uncertainty=0.20)
    assert t2["tier"] == "TIER_2_ORPHANIM_PROGRESSIVE_WIDEN"
    assert t2["winner"]["cid"] == "cand_11" and t2["winner"]["cost"] == 1.0

    # C. Crystalline Latin 3x3 rotation invariance & leak guard
    cells = [run_crystalline_cell("rotation_check_seed", offset) for offset in (0, 1, 2)]
    sem_roots = {c["semantic_root"] for c in cells}
    trace_roots = {c["trace_root"] for c in cells}
    assert len(sem_roots) == 1, "semantic_root must be invariant across rotation offsets"
    assert len(trace_roots) == 3, "trace_root must distinguish rotation offsets"

    leak_held = False
    try:
        run_crystalline_triad("LEAK_TEST", "seed", 0, leak_fault=True)
    except RuntimeError as e:
        leak_held = "PRIVATE_STATE_LEAK" in str(e)
    assert leak_held

    rec27 = run_recursive_27_to_1("meridian_27_canary", 0)
    assert rec27["total_touches"] == 972

    # D. Autonomic Objective repair -> rebase -> PASS -> V-Glass RS(6,4)
    def eval_fn(st: dict[str, Any]) -> tuple[bool, str, dict[str, Any]]:
        if st.get("parity", 1) != 0:
            return False, "UNCLOSED_360_PARITY", {"parity": st.get("parity")}
        return True, "OK", {"parity": 0, "turns": st.get("turns")}

    def repair_fn(st: dict[str, Any], reason: str) -> dict[str, Any] | None:
        if reason == "UNCLOSED_360_PARITY":
            st["turns"] = st.get("turns", 1) + 1
            st["parity"] = st["turns"] % 2
            return st
        return None

    obj_receipt = run_autonomic_objective(
        ObjectiveSpec("close_720_dirac_turn", eval_fn, repair_fn, {"turns": 1, "parity": 1}),
        vglass_out_path=tmp_vglass,
    )
    assert obj_receipt["status"] == "PASS" and len(obj_receipt["scars"]) == 1 and len(obj_receipt["repairs"]) == 1

    return {
        "schema": "aura.orphanim_v2.selftest.v1",
        "tier1_exact_ok": True,
        "tier2_adversarial_optimum_found": t2["winner"]["cid"],
        "crystalline_rotation_invariant": True,
        "crystalline_distinct_traces": len(trace_roots),
        "private_state_leak_held": leak_held,
        "recursive_27_to_1_root": rec27["root"],
        "autonomic_repair_pass": True,
        "sqlite_used": False,
    }


if __name__ == "__main__":
    print(json.dumps(self_test(), indent=2))
