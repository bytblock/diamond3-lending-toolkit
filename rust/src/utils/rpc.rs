use alloy_primitives::Address;
use anyhow::Result;
use std::time::Duration;
use tokio::time::sleep;
use tracing::{info, warn, error};

pub struct RpcRetry {
    max_retries: u32,
    base_delay_ms: u64,
    backoff_multiplier: f64,
}

impl Default for RpcRetry {
    fn default() -> Self {
        Self {
            max_retries: 3,
            base_delay_ms: 1000,
            backoff_multiplier: 2.0,
        }
    }
}

impl RpcRetry {
    pub fn new(max_retries: u32, base_delay_ms: u64) -> Self {
        Self {
            max_retries,
            base_delay_ms,
            backoff_multiplier: 2.0,
        }
    }

    pub async fn retry<F, Fut, T>(&self, mut f: F) -> Result<T>
    where
        F: FnMut() -> Fut,
        Fut: std::future::Future<Output = Result<T>>,
    {
        let mut attempts = 0;

        loop {
            match f().await {
                Ok(result) => return Ok(result),
                Err(e) => {
                    attempts += 1;

                    if attempts >= self.max_retries {
                        error!("RPC call failed after {} attempts: {}", attempts, e);
                        return Err(e);
                    }

                    let delay_ms = self.base_delay_ms as f64
                        * self.backoff_multiplier.powi((attempts - 1) as i32);

                    warn!(
                        "RPC call failed (attempt {}/{}), retrying in {}ms: {}",
                        attempts, self.max_retries, delay_ms, e
                    );

                    sleep(Duration::from_millis(delay_ms as u64)).await;
                }
            }
        }
    }
}

pub fn format_address(address: &Address) -> String {
    format!("{:#x}", address)
}

pub fn short_address(address: &Address) -> String {
    let full = format!("{:#x}", address);
    if full.len() > 10 {
        format!("{}...{}", &full[0..6], &full[full.len() - 4..])
    } else {
        full
    }
}
