use alloy_primitives::{Address, U256};
use anyhow::Result;
use tracing::{info, warn};

pub struct DepositParams {
    pub protocol: Address,
    pub asset: Address,
    pub amount: U256,
    pub on_behalf_of: Address,
    pub referral_code: u16,
}

impl DepositParams {
    pub fn new(
        protocol: Address,
        asset: Address,
        amount: U256,
        on_behalf_of: Address,
    ) -> Self {
        Self {
            protocol,
            asset,
            amount,
            on_behalf_of,
            referral_code: 0,
        }
    }

    pub fn with_referral_code(mut self, code: u16) -> Self {
        self.referral_code = code;
        self
    }
}

pub async fn validate_deposit(params: &DepositParams) -> Result<()> {
    if params.amount == U256::ZERO {
        anyhow::bail!("Deposit amount must be greater than zero");
    }

    info!(
        "Validating deposit: {} tokens to protocol {}",
        params.amount, params.protocol
    );

    Ok(())
}

pub fn log_deposit_details(params: &DepositParams) {
    info!("=== Deposit Details ===");
    info!("Protocol: {:#x}", params.protocol);
    info!("Asset: {:#x}", params.asset);
    info!("Amount: {}", params.amount);
    info!("On Behalf Of: {:#x}", params.on_behalf_of);
    info!("Referral Code: {}", params.referral_code);
}
