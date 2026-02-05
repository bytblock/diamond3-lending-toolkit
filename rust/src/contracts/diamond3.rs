use alloy_primitives::{Address, U256};
use alloy_sol_types::sol;

// Define Diamond3 contract interface using Alloy's sol! macro
sol! {
    #[sol(rpc)]
    interface IDiamond3 {
        function supply(
            address protocol,
            address asset,
            uint256 amount,
            address onBehalfOf,
            uint16 referralCode
        ) external;

        function withdraw(
            address protocol,
            address asset,
            uint256 amount,
            address to
        ) external returns (uint256);

        function borrow(
            address protocol,
            address asset,
            uint256 amount,
            uint256 interestRateMode,
            uint16 referralCode,
            address onBehalfOf
        ) external;

        function repay(
            address protocol,
            address asset,
            uint256 amount,
            uint256 interestRateMode,
            address onBehalfOf
        ) external returns (uint256);

        function setUserUseReserveAsCollateral(
            address protocol,
            address asset,
            bool useAsCollateral
        ) external;

        function liquidationCall(
            address protocol,
            address collateralAsset,
            address debtAsset,
            address user,
            uint256 debtToCover,
            bool receiveAToken
        ) external;
    }
}

#[derive(Debug, Clone)]
pub struct Diamond3Contract {
    pub address: Address,
}

impl Diamond3Contract {
    pub fn new(address: Address) -> Self {
        Self { address }
    }

    pub fn supply_call(
        &self,
        protocol: Address,
        asset: Address,
        amount: U256,
        on_behalf_of: Address,
        referral_code: u16,
    ) -> IDiamond3::supplyCall {
        IDiamond3::supplyCall {
            protocol,
            asset,
            amount,
            onBehalfOf: on_behalf_of,
            referralCode: referral_code,
        }
    }

    pub fn withdraw_call(
        &self,
        protocol: Address,
        asset: Address,
        amount: U256,
        to: Address,
    ) -> IDiamond3::withdrawCall {
        IDiamond3::withdrawCall {
            protocol,
            asset,
            amount,
            to,
        }
    }

    pub fn borrow_call(
        &self,
        protocol: Address,
        asset: Address,
        amount: U256,
        interest_rate_mode: U256,
        on_behalf_of: Address,
        referral_code: u16,
    ) -> IDiamond3::borrowCall {
        IDiamond3::borrowCall {
            protocol,
            asset,
            amount,
            interestRateMode: interest_rate_mode,
            referralCode: referral_code,
            onBehalfOf: on_behalf_of,
        }
    }

    pub fn repay_call(
        &self,
        protocol: Address,
        asset: Address,
        amount: U256,
        interest_rate_mode: U256,
        on_behalf_of: Address,
    ) -> IDiamond3::repayCall {
        IDiamond3::repayCall {
            protocol,
            asset,
            amount,
            interestRateMode: interest_rate_mode,
            onBehalfOf: on_behalf_of,
        }
    }

    pub fn liquidation_call(
        &self,
        protocol: Address,
        collateral_asset: Address,
        debt_asset: Address,
        user: Address,
        debt_to_cover: U256,
        receive_atoken: bool,
    ) -> IDiamond3::liquidationCallCall {
        IDiamond3::liquidationCallCall {
            protocol,
            collateralAsset: collateral_asset,
            debtAsset: debt_asset,
            user,
            debtToCover: debt_to_cover,
            receiveAToken: receive_atoken,
        }
    }
}
