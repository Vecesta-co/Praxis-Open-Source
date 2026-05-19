// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use std::collections::HashMap;
use std::sync::{Arc, RwLock};
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CachedRule {
    pub id: String,
    pub action: String,
    pub agent_id_pattern: Option<String>,
}

lazy_static::lazy_static! {
    static ref POLICY_CACHE: Arc<RwLock<HashMap<String, CachedRule>>> = Arc::new(RwLock::new(HashMap::new()));
}

pub fn update_cache(rules: Vec<CachedRule>) {
    let mut cache = POLICY_CACHE.write().unwrap();
    cache.clear();
    for rule in rules {
        cache.insert(rule.id.clone(), rule);
    }
}

pub fn check_cache(agent_id: &str) -> Option<String> {
    let cache = POLICY_CACHE.read().unwrap();
    for rule in cache.values() {
        if let Some(pattern) = &rule.agent_id_pattern {
            if agent_id.contains(pattern) { // Simplified glob
                return Some(rule.action.clone());
            }
        }
    }
    None
}
