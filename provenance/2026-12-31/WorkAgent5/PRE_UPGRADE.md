# Pre-upgrade recovery checkpoint

2026-12-31 research checkpoint. Work Agent 5 root inventory: 433 files, 11 folders, 131516736 listed bytes. Nested inventory and content backup pending.

Local recovery copy: 56 files, 8584989 bytes; 56/56 SHA-256 copy checks and source stability checks passed. Three neural checkpoint SHA-256 values:
- Amelia stage3 checkpoint: a0cd2a05bb51ee9b9d17429e94bf8a0b06cef4bed6a5a39fe4a766f0c6a33808
- Aster checkpoint: 493b6370ddf813f5ef5060cb1bc1f818e7c9affb5f8b14ad93cd1147980d7fc8
- Amelia API checkpoint: b17561523fa435dc42dd2c1a87dfc9a31a47aed9f4978f1b60e20bcf8a02d9b8

Receipt boundaries in bytes: Amelia 6390483671; Aster 5654191533; shared 1181034330. Logs remain in original custody, not copied. No live process modified. Non-atomic file copies; full world/runtime recovery not yet tested.

Policy: preserve original code, checkpoints, dependencies, source manifests, observations and negative results. Record every investigation and upgrade with before/after hashes, scope, outcome and rollback instructions. Roll back implementation without erasing later evidence. Keep private checkpoints and credentials outside public GitHub. Do not promote a live upgrade until recovery has been rehearsed in isolation.
