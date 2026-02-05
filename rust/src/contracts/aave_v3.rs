use alloy_primitives::{Address, U256};
use alloy_sol_types::sol;

// Aave V3 Pool interface
sol! {
    #[sol(rpc)]
    interface IAaveV3Pool {
        function getUserAccountData(address user) external view returns (
            uint256 totalCollateralBase,
            uint256 totalDebtBase,
            uint256 availableBorrowsBase,
            uint256 currentLiquidationThreshold,
            uint256 ltv,
            uint256 healthFactor
        );

        struct ReserveData {
            uint256 configuration;
            uint128 liquidityIndex;
            uint128 currentLiquidityRate;
            uint128 variableBorrowIndex;
            uint128 currentVariableBorrowRate;
            uint128 currentStableBorrowRate;
            uint40 lastUpdateTimestamp;
            uint16 id;
            address aTokenAddress;
            address stableDebtTokenAddress;
            address variableDebtTokenAddress;
            address interestRateStrategyAddress;
            uint128 accruedToTreasury;
            uint128 unbacked;
            uint128 isolationModeTotalDebt;
        }

        function getReserveData(address asset) external view returns (ReserveData memory);
    }
}

// Aave V3 Pool Data Provider interface
sol! {
    #[sol(rpc)]
    interface IAaveV3DataProvider {
        function getUserReserveData(address asset, address user) external view returns (
            uint256 currentATokenBalance,
            uint256 currentStableDebt,
            uint256 currentVariableDebt,
            uint256 principalStableDebt,
            uint256 scaledVariableDebt,
            uint256 stableBorrowRate,
            uint256 liquidityRate,
            uint40 stableRateLastUpdated,
            bool usageAsCollateralEnabled
        );
    }
}

#[derive(Debug, Clone)]
pub struct UserAccountData {
    pub total_collateral_usd: f64,
    pub total_debt_usd: f64,
    pub available_borrows_usd: f64,
    pub liquidation_threshold: f64,
    pub ltv: f64,
    pub health_factor: f64,
}

impl UserAccountData {
    pub fn from_contract_data(data: (U256, U256, U256, U256, U256, U256)) -> Self {
        let (
            total_collateral,
            total_debt,
            available_borrows,
            liquidation_threshold,
            ltv,
            health_factor,
        ) = data;

        // Aave returns base currency (USD) with 8 decimals
        let total_collateral_usd = u128::try_from(total_collateral).unwrap_or(0) as f64 / 1e8;
        let total_debt_usd = u128::try_from(total_debt).unwrap_or(0) as f64 / 1e8;
        let available_borrows_usd = u128::try_from(available_borrows).unwrap_or(0) as f64 / 1e8;

        // Thresholds are in basis points (10000 = 100%)
        let liquidation_threshold_pct =
            u128::try_from(liquidation_threshold).unwrap_or(0) as f64 / 10000.0;
        let ltv_pct = u128::try_from(ltv).unwrap_or(0) as f64 / 10000.0;

        // Health factor has 18 decimals
        let health_factor_val = u128::try_from(health_factor).unwrap_or(0) as f64 / 1e18;

        Self {
            total_collateral_usd,
            total_debt_usd,
            available_borrows_usd,
            liquidation_threshold: liquidation_threshold_pct,
            ltv: ltv_pct,
            health_factor: health_factor_val,
        }
    }

    pub fn is_healthy(&self, warning_threshold: f64) -> bool {
        self.health_factor == f64::INFINITY || self.health_factor >= warning_threshold
    }

    pub fn is_critical(&self, critical_threshold: f64) -> bool {
        self.health_factor != f64::INFINITY && self.health_factor < critical_threshold
    }

    pub fn is_liquidatable(&self) -> bool {
        self.health_factor != f64::INFINITY && self.health_factor < 1.0
    }
}

#[derive(Debug, Clone)]
pub struct AaveV3Protocol {
    pub pool_address: Address,
    pub data_provider_address: Address,
}

impl AaveV3Protocol {
    pub fn new(pool_address: Address, data_provider_address: Address) -> Self {
        Self {
            pool_address,
            data_provider_address,
        }
    }

    pub fn get_user_account_data_call(&self, user: Address) -> IAaveV3Pool::getUserAccountDataCall {
        IAaveV3Pool::getUserAccountDataCall { user }
    }

    pub fn get_reserve_data_call(&self, asset: Address) -> IAaveV3Pool::getReserveDataCall {
        IAaveV3Pool::getReserveDataCall { asset }
    }

    pub fn get_user_reserve_data_call(
        &self,
        asset: Address,
        user: Address,
    ) -> IAaveV3DataProvider::getUserReserveDataCall {
        IAaveV3DataProvider::getUserReserveDataCall { asset, user }
    }
}
