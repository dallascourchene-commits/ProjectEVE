"""End-to-end verification suite for the unified EVE 160 + Agent 61 CRT + Orphanim V2 staging repo."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "crt_codec"))
sys.path.insert(0, str(ROOT / "orphanim_v2" / "python"))

import crt_channel
import cipher12_k27_guard
import orphanim_v2
import vglass_rs64


def run_eve160_player(score_rel: str, n: int) -> dict:
    cmd = [sys.executable, "-B", str(ROOT / "eve160" / "Play160.py"), str(ROOT / "eve160" / score_rel), str(n)]
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def main() -> None:
    # 1. EVE 160 Play160.py verification on both sealed binary scores
    triad_i64 = run_eve160_player("Triad160.g16", 9223372036854775807)
    assert triad_i64["parts"][:2] == ["75", "7"], triad_i64
    assert triad_i64["residues"] == [82, 99, 87], triad_i64
    assert triad_i64["crt"] == 697706, triad_i64
    assert triad_i64["bytes"] == 84, triad_i64

    live_27 = run_eve160_player("LiveTriad160.g16", 27)
    assert live_27["parts"] == ["32598730890"], live_27

    # 2. Agent 61 CRT + Mixed-Radix codec verification
    crt_res = crt_channel.self_test()

    # 3. Cipher12 6-port K27 center-anchor + 720-degree parity verification
    c12_res = cipher12_k27_guard.self_test()

    # 4. V-Glass RS(6,4) 15/15 two-shard recovery & 20/20 three-shard HOLD
    vg_res = vglass_rs64.self_test()

    # 5. Orphanim V2 full self-test (with atomic V-Glass output in temp dir)
    with tempfile.TemporaryDirectory() as td:
        vpath = Path(td) / "orphanim_v2_receipt.vglass.json"
        orph_res = orphanim_v2.self_test(tmp_vglass=vpath)
        assert vpath.is_file()
        loaded = vglass_rs64.unpack_vglass_cartridge(json.loads(vpath.read_text("utf-8")), drop_indices={1, 4})
        assert loaded["status"] == "PASS"

    receipt = {
        "schema": "aura.unified_stage.verification_receipt.v1",
        "authority": "NONE",
        "eve160_triad_i64_max": {
            "bytes": triad_i64["bytes"],
            "parts_0_1": triad_i64["parts"][:2],
            "residues": triad_i64["residues"],
            "crt": triad_i64["crt"],
            "sha256": triad_i64["sha256"],
        },
        "eve160_live_triad_n27": {
            "bytes": live_27["bytes"],
            "part": live_27["parts"][0],
            "sha256": live_27["sha256"],
        },
        "agent61_crt_codec": crt_res,
        "cipher12_k27_guard": c12_res,
        "vglass_rs64": vg_res,
        "orphanim_v2": orph_res,
    }
    (ROOT / "VERIFICATION_RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
