//! AuraOS Orphanim V2 core primitives in zero-dependency Rust.

pub mod cipher12_prototype_verifier;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum FrontierClass {
    ProvenPrune,
    Hot,
    Cold,
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct CandidateBound {
    pub id: u32,
    pub heuristic: f64,
    pub admissible_lower_bound: f64,
}

/// HyperWinston consequence-field rule: ONLY an admissible lower bound may PROVEN-PRUNE.
/// Heuristic cooling moves a candidate to Cold, never destroys it.
pub fn classify_candidate(cand: CandidateBound, incumbent_cost: f64, hot_rank_limit: usize, rank: usize) -> FrontierClass {
    if cand.admissible_lower_bound >= incumbent_cost {
        FrontierClass::ProvenPrune
    } else if rank < hot_rank_limit {
        FrontierClass::Hot
    } else {
        FrontierClass::Cold
    }
}

/// Crystalline Orphanim Latin 3x3 schedule (M249-M253):
/// returns (role_index, artifact_index) in 0..3 for worker, phase, run_offset.
pub const fn latin_role_artifact(worker: u8, phase: u8, offset: u8) -> (u8, u8) {
    let w = (worker + offset) % 3;
    let role = (w + 2 * phase) % 3;
    let artifact = (w + phase) % 3;
    (role, artifact)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn latin_schedule_covers_all_roles_and_artifacts_once() {
        for offset in 0..3u8 {
            for worker in 0..3u8 {
                let mut roles = 0u8;
                let mut arts = 0u8;
                for phase in 0..3u8 {
                    let (r, a) = latin_role_artifact(worker, phase, offset);
                    roles |= 1 << r;
                    arts |= 1 << a;
                }
                assert_eq!(roles, 0b111);
                assert_eq!(arts, 0b111);
            }
        }
    }

    #[test]
    fn cold_is_never_proven_prune() {
        let c = CandidateBound {
            id: 11,
            heuristic: 999.0,
            admissible_lower_bound: 0.5,
        };
        assert_eq!(classify_candidate(c, 10.0, 3, 11), FrontierClass::Cold);
        let pruned = CandidateBound {
            id: 12,
            heuristic: 0.1,
            admissible_lower_bound: 10.0,
        };
        assert_eq!(classify_candidate(pruned, 10.0, 3, 0), FrontierClass::ProvenPrune);
    }
}
