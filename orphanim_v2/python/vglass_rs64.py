"""Pure-stdlib V-Glass RS(6,4) GF(256) 0x11D persistence core (Zero SQLite).

Canonical storage authority for Orphanim V2 receipts:
- 4 DATA shards + 2 PARITY shards (Vandermonde/Cauchy-style systematic RS(6,4))
- Recovers any 15/15 two-shard erasures with zero byte error
- Refuses (HOLD) on >= 3 missing/corrupted shards
- Atomic temp-file write + os.replace() for Windows-safe durability
"""
from __future__ import annotations

import base64
import hashlib
import itertools
import json
import os
import tempfile
import zlib
from pathlib import Path
from typing import Any

# GF(256) with primitive polynomial 0x11D (x^8 + x^4 + x^3 + x^2 + 1)
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def gf_inv(a: int) -> int:
    if a == 0:
        raise ZeroDivisionError("GF(256) inverse of zero")
    return _EXP[255 - _LOG[a]]


# Systematic 6x4 encoding matrix over GF(256):
# Rows 0..3 = I_4 (DATA), Row 4 = [1, 1, 1, 1] (XOR parity), Row 5 = [1, 2, 4, 8] (Vandermonde parity)
# Every 4x4 submatrix is invertible over GF(256) because [1,2,4,8] has distinct nonzero powers of 2.
ENCODE_ROWS: tuple[tuple[int, int, int, int], ...] = (
    (1, 0, 0, 0),
    (0, 1, 0, 0),
    (0, 0, 1, 0),
    (0, 0, 0, 1),
    (1, 1, 1, 1),
    (1, 2, 4, 8),
)


def _invert_4x4(mat: list[list[int]]) -> list[list[int]]:
    n = 4
    aug = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(mat)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if pivot is None:
            raise ValueError("Singular GF(256) matrix")
        if pivot != col:
            aug[col], aug[pivot] = aug[pivot], aug[col]
        inv_p = gf_inv(aug[col][col])
        aug[col] = [gf_mul(v, inv_p) for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                factor = aug[r][col]
                aug[r] = [aug[r][c] ^ gf_mul(factor, aug[col][c]) for c in range(2 * n)]
    return [row[n:] for row in aug]


def rs64_encode(payload: bytes) -> tuple[list[bytes], int]:
    shard_len = max(1, (len(payload) + 3) // 4)
    padded = payload.ljust(shard_len * 4, b"\x00")
    data = [padded[i * shard_len : (i + 1) * shard_len] for i in range(4)]
    p0 = bytearray(shard_len)
    p1 = bytearray(shard_len)
    d0, d1, d2, d3 = data
    for i in range(shard_len):
        b0, b1, b2, b3 = d0[i], d1[i], d2[i], d3[i]
        p0[i] = b0 ^ b1 ^ b2 ^ b3
        p1[i] = b0 ^ gf_mul(2, b1) ^ gf_mul(4, b2) ^ gf_mul(8, b3)
    return data + [bytes(p0), bytes(p1)], shard_len


def rs64_decode(available: dict[int, bytes], compressed_len: int) -> bytes:
    if len(available) < 4:
        raise ValueError(f"HOLD_RS64_INSUFFICIENT_SHARDS: need >= 4, got {len(available)}")
    idxs = sorted(available.keys())[:4]
    shards = [available[i] for i in idxs]
    shard_len = len(shards[0])
    if any(len(s) != shard_len for s in shards):
        raise ValueError("HOLD_RS64_SHARD_LENGTH_MISMATCH")
    if idxs == [0, 1, 2, 3]:
        return b"".join(shards)[:compressed_len]
    inv = _invert_4x4([list(ENCODE_ROWS[i]) for i in idxs])
    recovered = [bytearray(shard_len) for _ in range(4)]
    for row_idx in range(4):
        c0, c1, c2, c3 = inv[row_idx]
        s0, s1, s2, s3 = shards
        out = recovered[row_idx]
        for b in range(shard_len):
            out[b] = (
                gf_mul(c0, s0[b])
                ^ gf_mul(c1, s1[b])
                ^ gf_mul(c2, s2[b])
                ^ gf_mul(c3, s3[b])
            )
    return b"".join(bytes(r) for r in recovered)[:compressed_len]


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def pack_vglass_cartridge(obj: Any, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    comp = zlib.compress(raw, level=9)
    shards, shard_len = rs64_encode(comp)
    panels = []
    for idx, shard in enumerate(shards):
        panels.append(
            {
                "panel_index": idx,
                "kind": "DATA" if idx < 4 else "PARITY",
                "bytes_len": len(shard),
                "sha256": sha256_hex(shard),
                "b64": base64.b64encode(shard).decode("ascii"),
            }
        )
    return {
        "schema": "aura.vglass_rs64_cartridge.v2",
        "authority": "NONE",
        "codec": "RS64_GF256_0x11D_ZLIB9",
        "uncompressed_len": len(raw),
        "uncompressed_sha256": sha256_hex(raw),
        "compressed_len": len(comp),
        "compressed_sha256": sha256_hex(comp),
        "shard_len": shard_len,
        "metadata": metadata or {},
        "panels": panels,
    }


def unpack_vglass_cartridge(
    cartridge: dict[str, Any], drop_indices: set[int] | None = None
) -> Any:
    drop = drop_indices or set()
    good: dict[int, bytes] = {}
    for p in cartridge["panels"]:
        idx = int(p["panel_index"])
        if idx in drop:
            continue
        blob = base64.b64decode(p["b64"])
        if sha256_hex(blob) == p["sha256"] and len(blob) == int(p["bytes_len"]):
            good[idx] = blob
    comp = rs64_decode(good, int(cartridge["compressed_len"]))
    if sha256_hex(comp) != cartridge["compressed_sha256"]:
        raise ValueError("HOLD_VGLASS_COMPRESSED_DIGEST_MISMATCH")
    raw = zlib.decompress(comp)
    if sha256_hex(raw) != cartridge["uncompressed_sha256"]:
        raise ValueError("HOLD_VGLASS_UNCOMPRESSED_DIGEST_MISMATCH")
    return json.loads(raw.decode("utf-8"))


def write_vglass_atomic(path: Path, cartridge: dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(cartridge, indent=2) + "\n").encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".vglass_", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return sha256_hex(data)


def self_test() -> dict[str, Any]:
    sample = {"engine": "OrphanimV2", "authority": "NONE", "values": list(range(64))}
    cart = pack_vglass_cartridge(sample, {"kind": "self_test"})
    # All 15 two-shard erasures must recover identically
    two_shard_ok = 0
    for drop in itertools.combinations(range(6), 2):
        rec = unpack_vglass_cartridge(cart, set(drop))
        assert rec == sample
        two_shard_ok += 1
    assert two_shard_ok == 15
    # All 20 three-shard erasures must HOLD
    three_shard_holds = 0
    for drop in itertools.combinations(range(6), 3):
        try:
            unpack_vglass_cartridge(cart, set(drop))
            raise AssertionError("Expected 3-shard HOLD")
        except ValueError as e:
            assert "HOLD_RS64_INSUFFICIENT_SHARDS" in str(e)
            three_shard_holds += 1
    assert three_shard_holds == 20
    return {
        "schema": "aura.vglass_rs64.selftest.v2",
        "two_shard_recoveries": two_shard_ok,
        "three_shard_holds": three_shard_holds,
        "sqlite_used": False,
    }


if __name__ == "__main__":
    print(json.dumps(self_test(), indent=2))
