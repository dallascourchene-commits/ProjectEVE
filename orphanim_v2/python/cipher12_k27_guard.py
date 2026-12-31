"""Minimal Cipher12 6-port K27 center-anchor + 720-degree parity guard.

Operational invariants:
- K27 is a 3x3x3 cube (27 QBs); Point Zero is index 13.
- The 6 inward Cipher12 ports lock strictly onto the 6 invariant face-center stickers:
  +X: 22, -X: 4, +Y: 16, -Y: 10, +Z: 14, -Z: 12  (center cell (1,1) of each 3x3 face).
- Each inward ribbon is a canonical 6-character alphanumeric ASCII sequence (uppercase).
- 720-degree Dirac belt double cover: one 360-degree turn flips parity/lift (0 -> 1);
  two full turns (720 degrees) close cleanly back to identity (parity == 0, lift == +1).
"""
from __future__ import annotations

from dataclasses import dataclass

POINT_ZERO_K27 = 13
# Matches EVE 160 Sphere160 / 23_EVE_160.md exact face-center indices
K27_FACE_CENTERS: tuple[tuple[str, int], ...] = (
    ("+X", 22),
    ("-X", 4),
    ("+Y", 16),
    ("-Y", 10),
    ("+Z", 14),
    ("-Z", 12),
)
CENTER_CELL_COORD = (1, 1)
ALLOWED_RIBBON_CHARS = frozenset("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")


@dataclass(frozen=True)
class Cipher12Arm:
    port: int           # 0..=5 -> fixed K27 face-center anchor
    ribbon: str         # 6-char canonical uppercase alphanumeric sequence
    parity: int = 0     # 0 (+1 lift, closed) or 1 (-1 lift, 360-degree twist)

    def __post_init__(self) -> None:
        if not (isinstance(self.port, int) and 0 <= self.port <= 5):
            raise ValueError(f"HOLD_INVALID_PORT: {self.port}")
        if not (
            isinstance(self.ribbon, str)
            and len(self.ribbon) == 6
            and all(ch in ALLOWED_RIBBON_CHARS for ch in self.ribbon)
        ):
            raise ValueError(f"HOLD_INVALID_RIBBON: {self.ribbon!r}")
        if self.parity not in (0, 1):
            raise ValueError(f"HOLD_INVALID_PARITY: {self.parity}")

    @property
    def face_label(self) -> str:
        return K27_FACE_CENTERS[self.port][0]

    @property
    def k27_center_index(self) -> int:
        return K27_FACE_CENTERS[self.port][1]

    @property
    def lift_sign(self) -> int:
        return 1 if self.parity == 0 else -1

    def rotate_360(self, turns: int = 1) -> "Cipher12Arm":
        """Apply integer 360-degree full turns; spin-1/2 parity toggles mod 2."""
        return Cipher12Arm(self.port, self.ribbon, (self.parity + (turns % 2)) % 2)

    def is_720_closed(self) -> bool:
        return self.parity == 0


def verify_six_port_frame(arms: list[Cipher12Arm]) -> dict:
    if len(arms) != 6:
        raise ValueError(f"HOLD_PORT_COUNT: expected 6 inward arms, got {len(arms)}")
    ports = [a.port for a in arms]
    if sorted(ports) != [0, 1, 2, 3, 4, 5]:
        raise ValueError(f"HOLD_PORT_COLLISION_OR_GAP: {ports}")
    ribbons = [a.ribbon for a in arms]
    if len(set(ribbons)) != 6:
        raise ValueError("HOLD_RIBBON_ALIAS_COLLISION")
    parities = {a.parity for a in arms}
    if len(parities) != 1:
        raise ValueError("HOLD_MIXED_PARITY_SHEETS")
    sheet = next(iter(parities))
    return {
        "schema": "aura.cipher12_k27_guard.v1",
        "point_zero": POINT_ZERO_K27,
        "center_cell": list(CENTER_CELL_COORD),
        "anchors": [
            {
                "port": a.port,
                "face": a.face_label,
                "k27_index": a.k27_center_index,
                "ribbon": a.ribbon,
                "lift": a.lift_sign,
            }
            for a in sorted(arms, key=lambda x: x.port)
        ],
        "parity": sheet,
        "closed_720": sheet == 0,
    }


def self_test() -> dict:
    ribbons = ["0000E1", "008029", "0000ED", "A1B2C3", "D4E5F6", "789ABC"]
    arms = [Cipher12Arm(p, ribbons[p], parity=0) for p in range(6)]
    r0 = verify_six_port_frame(arms)
    assert r0["closed_720"] is True

    # 1 full turn (360 deg) -> lift reverses (-1), not closed
    arms_360 = [a.rotate_360(1) for a in arms]
    r360 = verify_six_port_frame(arms_360)
    assert r360["parity"] == 1 and r360["closed_720"] is False

    # 2 full turns (720 deg) -> returns cleanly to +1 lift, closed
    arms_720 = [a.rotate_360(1) for a in arms_360]
    r720 = verify_six_port_frame(arms_720)
    assert r720["parity"] == 0 and r720["closed_720"] is True

    # Negative control: lowercase or non-alphanumeric ribbon rejected
    try:
        Cipher12Arm(0, "0000e1", 0)
        raise AssertionError("Expected lowercase ribbon rejection")
    except ValueError as e:
        assert "HOLD_INVALID_RIBBON" in str(e)

    # Negative control: ribbon alias across two ports rejected
    try:
        bad = [Cipher12Arm(p, "0000E1", 0) for p in range(6)]
        verify_six_port_frame(bad)
        raise AssertionError("Expected ribbon collision rejection")
    except ValueError as e:
        assert "HOLD_RIBBON_ALIAS_COLLISION" in str(e)

    return {
        "schema": "aura.cipher12_k27_guard.selftest.v1",
        "ports_verified": 6,
        "turn_360_lift": -1,
        "turn_720_closed": True,
        "negative_controls_held": 2,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(self_test(), indent=2))
