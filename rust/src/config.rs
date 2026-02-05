use alloy_primitives::{Address, U256};
use std::env;
use std::str::FromStr;

#[derive(Debug, Clone)]
pub struct Config {
    pub rpc_url: String,
    pub private_key: String,
    pub max_gas_price_gwei: u64,
    pub max_priority_fee_gwei: u64,
    pub health_factor_warning: f64,
    pub health_factor_critical: f64,
}

impl Config {
    pub fn from_env() -> anyhow::Result<Self> {
        dotenv::dotenv().ok();

        Ok(Config {
            rpc_url: env::var("RPC_URL")?,
            private_key: env::var("PRIVATE_KEY")?,
            max_gas_price_gwei: env::var("MAX_GAS_PRICE_GWEI")
                .unwrap_or_else(|_| "50".to_string())
                .parse()?,
            max_priority_fee_gwei: env::var("MAX_PRIORITY_FEE_GWEI")
                .unwrap_or_else(|_| "2".to_string())
                .parse()?,
            health_factor_warning: env::var("HEALTH_FACTOR_WARNING_THRESHOLD")
                .unwrap_or_else(|_| "1.5".to_string())
                .parse()?,
            health_factor_critical: env::var("HEALTH_FACTOR_CRITICAL_THRESHOLD")
                .unwrap_or_else(|_| "1.2".to_string())
                .parse()?,
        })
    }
}

// Contract addresses
pub const DIAMOND3_PROXY: &str = "0xf043F73B4856aCe79Fb0A63bcA12f061C98E3535";

// Lending protocol addresses
pub mod protocols {
    pub const AAVE_V3_POOL: &str = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2";
    pub const AAVE_V3_DATA_PROVIDER: &str = "0x7B4EB56E7CD4b454BA8ff71E4518426369a138a3";
    pub const AAVE_V3_ORACLE: &str = "0x54586bE62E3c3580375aE3723C145253060Ca0C2";

    pub const COMPOUND_V3_USDC: &str = "0xc3d688B66703497DAA19211EEdff47f25384cdc3";
    pub const COMPOUND_V3_ETH: &str = "0xA17581A9E3356d9A858b789D68B4d866e593aE94";

    pub const SPARK_POOL: &str = "0xC13e21B648A5Ee794902342038FF3aDAB66BE987";
    pub const SPARK_DATA_PROVIDER: &str = "0xFc21d6d146E6086B8359705C8b28512a983db0cb";

    pub const MORPHO: &str = "0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb";
}

// Token addresses
pub mod tokens {
    pub const WETH: &str = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2";
    pub const USDC: &str = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";
    pub const USDT: &str = "0xdAC17F958D2ee523a2206206994597C13D831ec7";
    pub const DAI: &str = "0x6B175474E89094C44Da98b954EedeAC495271d0F";
    pub const WBTC: &str = "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599";
}

// Interest rate modes
pub const INTEREST_RATE_MODE_STABLE: u8 = 1;
pub const INTEREST_RATE_MODE_VARIABLE: u8 = 2;

// Utility functions
pub fn parse_address(addr: &str) -> anyhow::Result<Address> {
    Address::from_str(addr).map_err(|e| anyhow::anyhow!("Invalid address: {}", e))
}

pub fn parse_units(amount: f64, decimals: u8) -> U256 {
    let multiplier = 10_u128.pow(decimals as u32);
    let amount_u128 = (amount * multiplier as f64) as u128;
    U256::from(amount_u128)
}

pub fn format_units(amount: U256, decimals: u8) -> f64 {
    let divisor = 10_u128.pow(decimals as u32);
    let amount_u128: u128 = amount.try_into().unwrap_or(0);
    amount_u128 as f64 / divisor as f64
}
