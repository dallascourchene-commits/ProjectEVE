//! Minimal Cipher12 6-port K27 center-anchor + 720-degree parity + Agent 61 CRT verifier.

pub const POINT_ZERO_K27: u8 = 13;
/// Exact K27 face-center sticker indices matching EVE 160 (+X, -X, +Y, -Y, +Z, -Z).
pub const K27_FACE_CENTERS: [u8; 6] = [22, 4, 16, 10, 14, 12];

/// Agent 61 (@macro_crt_53_98) coprime channel constants.
pub const CRT_A: u64 = 53;
pub const CRT_B: u64 = 98;
pub const CRT_M: u64 = 5_194;
pub const CRT_U: u64 = 3_234;
pub const CRT_V: u64 = 1_961;

/// EVE 160 residue contract [97, 101, 103].
pub const EVE160_MODS: [u64; 3] = [97, 101, 103];
pub const EVE160_M: u64 = 1_009_091;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum VerifyError {
    InvalidPort(u8),
    InvalidRibbonByte(u8),
    InvalidParity(u8),
    PortCollision,
    RibbonCollision,
    MixedParitySheets,
    CrtOutOfRange,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Cipher12Arm {
    pub port: u8,         // 0..=5 fixed K27 face-center anchor
    pub ribbon: [u8; 6],  // Canonical uppercase ASCII alphanumeric 6-char sequence
    pub parity: u8,       // 0 = +1 lift (720-deg closed), 1 = -1 lift (360-deg twist)
}

impl Cipher12Arm {
    pub fn new(port: u8, ribbon: [u8; 6], parity: u8) -> Result<Self, VerifyError> {
        if port > 5 {
            return Err(VerifyError::InvalidPort(port));
        }
        for b in ribbon {
            if !(b.is_ascii_digit() || b.is_ascii_uppercase()) {
                return Err(VerifyError::InvalidRibbonByte(b));
            }
        }
        if parity > 1 {
            return Err(VerifyError::InvalidParity(parity));
        }
        Ok(Self { port, ribbon, parity })
    }

    pub const fn k27_center_index(&self) -> u8 {
        K27_FACE_CENTERS[self.port as usize]
    }

    pub const fn lift_sign(&self) -> i8 {
        if self.parity == 0 { 1 } else { -1 }
    }

    pub const fn rotate_360(&self, turns: u8) -> Self {
        Self {
            port: self.port,
            ribbon: self.ribbon,
            parity: (self.parity + (turns & 1)) & 1,
        }
    }

    pub const fn is_720_closed(&self) -> bool {
        self.parity == 0
    }
}

pub fn verify_six_port_frame(arms: &[Cipher12Arm; 6]) -> Result<bool, VerifyError> {
    let mut seen_ports = 0u8;
    let sheet = arms[0].parity;
    for i in 0..6 {
        let a = arms[i];
        let _ = Cipher12Arm::new(a.port, a.ribbon, a.parity)?;
        let bit = 1u8 << a.port;
        if (seen_ports & bit) != 0 {
            return Err(VerifyError::PortCollision);
        }
        seen_ports |= bit;
        if a.parity != sheet {
            return Err(VerifyError::MixedParitySheets);
        }
        for j in (i + 1)..6 {
            if arms[i].ribbon == arms[j].ribbon {
                return Err(VerifyError::RibbonCollision);
            }
        }
    }
    Ok(sheet == 0)
}

pub const fn crt53_98_pack(base: u64, enh: u64) -> Result<u64, VerifyError> {
    if base >= CRT_A || enh >= CRT_B {
        return Err(VerifyError::CrtOutOfRange);
    }
    Ok((CRT_U * base + CRT_V * enh) % CRT_M)
}

pub const fn crt53_98_unpack(symbol: u64) -> Result<(u64, u64), VerifyError> {
    if symbol >= CRT_M {
        return Err(VerifyError::CrtOutOfRange);
    }
    Ok((symbol % CRT_A, symbol % CRT_B))
}

pub const fn crt53_98_decode_base(symbol: u64) -> Result<u64, VerifyError> {
    if symbol >= CRT_M {
        return Err(VerifyError::CrtOutOfRange);
    }
    Ok(symbol % CRT_A)
}

pub fn eve160_crt_fold(r97: u64, r101: u64, r103: u64) -> Result<u64, VerifyError> {
    if r97 >= 97 || r101 >= 101 || r103 >= 103 {
        return Err(VerifyError::CrtOutOfRange);
    }
    // Precomputed orthogonal CRT weights for [97, 101, 103], M = 1,009,091
    const W: [u64; 3] = [967_479, 629_433, 421_271];
    Ok((r97 * W[0] + r101 * W[1] + r103 * W[2]) % EVE160_M)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn six_port_center_lock_and_720_closure() {
        let arms = [
            Cipher12Arm::new(0, *b"0000E1", 0).unwrap(),
            Cipher12Arm::new(1, *b"008029", 0).unwrap(),
            Cipher12Arm::new(2, *b"0000ED", 0).unwrap(),
            Cipher12Arm::new(3, *b"A1B2C3", 0).unwrap(),
            Cipher12Arm::new(4, *b"D4E5F6", 0).unwrap(),
            Cipher12Arm::new(5, *b"789ABC", 0).unwrap(),
        ];
        assert_eq!(arms[0].k27_center_index(), 22);
        assert_eq!(arms[5].k27_center_index(), 12);
        assert_eq!(verify_six_port_frame(&arms), Ok(true));

        let turn1 = arms.map(|a| a.rotate_360(1));
        assert_eq!(turn1[0].lift_sign(), -1);
        assert_eq!(verify_six_port_frame(&turn1), Ok(false));

        let turn2 = turn1.map(|a| a.rotate_360(1));
        assert_eq!(turn2[0].lift_sign(), 1);
        assert_eq!(verify_six_port_frame(&turn2), Ok(true));
    }

    #[test]
    fn rejects_lowercase_and_ribbon_alias() {
        assert_eq!(
            Cipher12Arm::new(0, *b"0000e1", 0),
            Err(VerifyError::InvalidRibbonByte(b'e'))
        );
        let dup = [
            Cipher12Arm::new(0, *b"0000E1", 0).unwrap(),
            Cipher12Arm::new(1, *b"0000E1", 0).unwrap(),
            Cipher12Arm::new(2, *b"0000ED", 0).unwrap(),
            Cipher12Arm::new(3, *b"A1B2C3", 0).unwrap(),
            Cipher12Arm::new(4, *b"D4E5F6", 0).unwrap(),
            Cipher12Arm::new(5, *b"789ABC", 0).unwrap(),
        ];
        assert_eq!(verify_six_port_frame(&dup), Err(VerifyError::RibbonCollision));
    }

    #[test]
    fn exhaustive_agent61_crt_53_98_and_eve160_i64_max() {
        let mut seen = [false; CRT_M as usize];
        for l in 0..CRT_A {
            for g in 0..CRT_B {
                let s = crt53_98_pack(l, g).unwrap();
                assert_eq!(crt53_98_unpack(s).unwrap(), (l, g));
                assert_eq!(crt53_98_decode_base(s).unwrap(), l);
                assert!(!seen[s as usize]);
                seen[s as usize] = true;
            }
        }
        assert!(seen.iter().all(|&x| x));
        // EVE 160 Triad160.g16 at i64::MAX -> residues (82, 99, 87) => 697706
        assert_eq!(eve160_crt_fold(82, 99, 87).unwrap(), 697_706);
    }
}
