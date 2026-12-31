"""Agent 61 CRT & Mixed-Radix Layered Channel Codec (std-lib Python 3.10+).

Scope: Digital integer channel separation and lossless block packing only.
No physical RF frequency transmission or arbitrary-data compression claim.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True)
class CrtCodec:
    """Pairwise-coprime Chinese Remainder Theorem channel packer."""
    moduli: tuple[int, ...]
    product: int
    weights: tuple[int, ...]

    @classmethod
    def from_moduli(cls, moduli: Sequence[int]) -> "CrtCodec":
        mods = tuple(int(m) for m in moduli)
        if len(mods) < 2 or any(m < 2 for m in mods):
            raise ValueError("Need at least two moduli >= 2")
        for i in range(len(mods)):
            for j in range(i + 1, len(mods)):
                if math.gcd(mods[i], mods[j]) != 1:
                    raise ValueError(f"Moduli {mods[i]} and {mods[j]} are not coprime")
        M = math.prod(mods)
        weights = tuple((M // m) * pow(M // m, -1, m) for m in mods)
        return cls(moduli=mods, product=M, weights=weights)

    def pack(self, lanes: Sequence[int]) -> int:
        if len(lanes) != len(self.moduli):
            raise ValueError("Lane count must match moduli count")
        total = 0
        for x, m, w in zip(lanes, self.moduli, self.weights):
            if not (isinstance(x, int) and 0 <= x < m):
                raise ValueError(f"Lane value {x} out of range [0, {m})")
            total += x * w
        return total % self.product

    def unpack(self, symbol: int) -> tuple[int, ...]:
        if not (isinstance(symbol, int) and 0 <= symbol < self.product):
            raise ValueError(f"Symbol {symbol} out of range [0, {self.product})")
        return tuple(symbol % m for m in self.moduli)

    def decode_lane(self, symbol: int, lane_index: int) -> int:
        """O(1) base-only or single-lane extraction without decoding other lanes."""
        if not (isinstance(symbol, int) and 0 <= symbol < self.product):
            raise ValueError(f"Symbol {symbol} out of range [0, {self.product})")
        return symbol % self.moduli[lane_index]


# Presets matching Agent 61 (@macro_crt_53_98) and EVE 160 residues ([97, 101, 103])
AGENT61_CRT_53_98 = CrtCodec.from_moduli((53, 98))      # M = 5194, weights = (3234, 1961)
EVE160_CRT_97_101_103 = CrtCodec.from_moduli((97, 101, 103))  # M = 1,009,091
# Compact 6-port K27 center-anchor + 720-degree parity (12 states) + 53-symbol enhancement
CIPHER12_PORT_PARITY_CRT = CrtCodec.from_moduli((12, 53))     # lane 0: 2*port + parity, lane 1: tag


def pack_mixed_radix(symbols: Sequence[int], radix: int) -> int:
    if radix < 2:
        raise ValueError("radix must be >= 2")
    acc = 0
    mult = 1
    for x in symbols:
        if not (isinstance(x, int) and 0 <= x < radix):
            raise ValueError(f"Symbol {x} out of range [0, {radix})")
        acc += x * mult
        mult *= radix
    return acc


def unpack_mixed_radix(packed: int, count: int, radix: int) -> list[int]:
    if packed < 0 or count < 1 or radix < 2:
        raise ValueError("Invalid unpack parameters")
    out: list[int] = []
    p = packed
    for _ in range(count):
        p, rem = divmod(p, radix)
        out.append(rem)
    if p != 0:
        raise ValueError("Overflow: leftover bits after unpacking mixed-radix block")
    return out


def self_test(seed: int = 61, block_trials: int = 10000) -> dict:
    # 1. Exhaustive Agent 61 (53, 98) check
    codec = AGENT61_CRT_53_98
    assert codec.weights == (3234, 1961), codec.weights
    seen: set[int] = set()
    for base in range(53):
        for enh in range(98):
            s = codec.pack((base, enh))
            assert codec.unpack(s) == (base, enh)
            assert codec.decode_lane(s, 0) == base
            seen.add(s)
    assert len(seen) == 5194

    # 2. Mixed-radix 3-symbol block check (5194**3 fits in 38 bits vs 3*13=39)
    rng = random.Random(seed)
    M = codec.product
    for _ in range(block_trials):
        xs = [rng.randrange(M) for _ in range(3)]
        packed = pack_mixed_radix(xs, M)
        assert unpack_mixed_radix(packed, 3, M) == xs

    # 3. EVE 160 residue verification at i64 max (82, 99, 87 -> 697706 mod 1009091)
    folded = EVE160_CRT_97_101_103.pack((82, 99, 87))
    assert folded == 697706
    assert EVE160_CRT_97_101_103.unpack(folded) == (82, 99, 87)

    # 4. Cipher12 6-port + 720-degree parity lane separation
    for port in range(6):
        for parity in (0, 1):
            base_lane = port * 2 + parity
            for tag in (0, 17, 52):
                sym = CIPHER12_PORT_PARITY_CRT.pack((base_lane, tag))
                raw_base = CIPHER12_PORT_PARITY_CRT.decode_lane(sym, 0)
                assert divmod(raw_base, 2) == (port, parity)
                assert CIPHER12_PORT_PARITY_CRT.unpack(sym) == (base_lane, tag)

    return {
        "schema": "aura.crt_codec.receipt.v1",
        "authority": "NONE",
        "agent61_moduli": list(codec.moduli),
        "agent61_weights": list(codec.weights),
        "exhaustive_pairs": len(seen),
        "collisions": 0,
        "block_trials": block_trials,
        "block_bits": (M**3 - 1).bit_length(),
        "fixed_bits": 39,
        "eve160_i64_max_crt": folded,
        "cipher12_port_parity_ok": True,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(self_test(), indent=2))
