"""Aave V3 protocol interaction module."""

from typing import Dict, Any, Tuple
from web3 import Web3
from web3.contract import Contract
from ..utils.helpers import format_units, console
from ..utils.rpc import call_contract_function

# Minimal Aave V3 Pool ABI
AAVE_V3_POOL_ABI = [
    {
        "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
        "name": "getUserAccountData",
        "outputs": [
            {"internalType": "uint256", "name": "totalCollateralBase", "type": "uint256"},
            {"internalType": "uint256", "name": "totalDebtBase", "type": "uint256"},
            {"internalType": "uint256", "name": "availableBorrowsBase", "type": "uint256"},
            {"internalType": "uint256", "name": "currentLiquidationThreshold", "type": "uint256"},
            {"internalType": "uint256", "name": "ltv", "type": "uint256"},
            {"internalType": "uint256", "name": "healthFactor", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "asset", "type": "address"}],
        "name": "getReserveData",
        "outputs": [
            {
                "components": [
                    {"internalType": "uint256", "name": "configuration", "type": "uint256"},
                    {"internalType": "uint128", "name": "liquidityIndex", "type": "uint128"},
                    {"internalType": "uint128", "name": "currentLiquidityRate", "type": "uint128"},
                    {"internalType": "uint128", "name": "variableBorrowIndex", "type": "uint128"},
                    {"internalType": "uint128", "name": "currentVariableBorrowRate", "type": "uint128"},
                    {"internalType": "uint128", "name": "currentStableBorrowRate", "type": "uint128"},
                    {"internalType": "uint40", "name": "lastUpdateTimestamp", "type": "uint40"},
                    {"internalType": "uint16", "name": "id", "type": "uint16"},
                    {"internalType": "address", "name": "aTokenAddress", "type": "address"},
                    {"internalType": "address", "name": "stableDebtTokenAddress", "type": "address"},
                    {"internalType": "address", "name": "variableDebtTokenAddress", "type": "address"},
                    {"internalType": "address", "name": "interestRateStrategyAddress", "type": "address"},
                    {"internalType": "uint128", "name": "accruedToTreasury", "type": "uint128"},
                    {"internalType": "uint128", "name": "unbacked", "type": "uint128"},
                    {"internalType": "uint128", "name": "isolationModeTotalDebt", "type": "uint128"}
                ],
                "internalType": "struct DataTypes.ReserveData",
                "name": "",
                "type": "tuple"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    },
]

# Minimal Aave V3 Pool Data Provider ABI
AAVE_V3_DATA_PROVIDER_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "address", "name": "user", "type": "address"}
        ],
        "name": "getUserReserveData",
        "outputs": [
            {"internalType": "uint256", "name": "currentATokenBalance", "type": "uint256"},
            {"internalType": "uint256", "name": "currentStableDebt", "type": "uint256"},
            {"internalType": "uint256", "name": "currentVariableDebt", "type": "uint256"},
            {"internalType": "uint256", "name": "principalStableDebt", "type": "uint256"},
            {"internalType": "uint256", "name": "scaledVariableDebt", "type": "uint256"},
            {"internalType": "uint256", "name": "stableBorrowRate", "type": "uint256"},
            {"internalType": "uint256", "name": "liquidityRate", "type": "uint256"},
            {"internalType": "uint40", "name": "stableRateLastUpdated", "type": "uint40"},
            {"internalType": "bool", "name": "usageAsCollateralEnabled", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
]

class AaveV3Protocol:
    """Wrapper for Aave V3 protocol interactions."""

    def __init__(self, w3: Web3, pool_address: str, data_provider_address: str):
        """Initialize Aave V3 protocol."""
        self.w3 = w3
        self.pool: Contract = w3.eth.contract(
            address=Web3.to_checksum_address(pool_address),
            abi=AAVE_V3_POOL_ABI
        )
        self.data_provider: Contract = w3.eth.contract(
            address=Web3.to_checksum_address(data_provider_address),
            abi=AAVE_V3_DATA_PROVIDER_ABI
        )

    def get_user_account_data(self, user: str) -> Dict[str, Any]:
        """Get user account data from Aave V3."""
        try:
            data = call_contract_function(
                self.pool.functions.getUserAccountData,
                Web3.to_checksum_address(user)
            )

            total_collateral = format_units(data[0], 8)  # Base currency (USD) with 8 decimals
            total_debt = format_units(data[1], 8)
            available_borrows = format_units(data[2], 8)
            liquidation_threshold = data[3] / 10000  # Basis points to percentage
            ltv = data[4] / 10000
            health_factor = format_units(data[5], 18)

            return {
                "total_collateral_usd": total_collateral,
                "total_debt_usd": total_debt,
                "available_borrows_usd": available_borrows,
                "liquidation_threshold": liquidation_threshold,
                "ltv": ltv,
                "health_factor": health_factor,
            }
        except Exception as e:
            console.print(f"[red]Error getting user account data: {e}[/red]")
            raise

    def get_user_reserve_data(self, asset: str, user: str) -> Dict[str, Any]:
        """Get user reserve data for specific asset."""
        try:
            data = call_contract_function(
                self.data_provider.functions.getUserReserveData,
                Web3.to_checksum_address(asset),
                Web3.to_checksum_address(user)
            )

            return {
                "atoken_balance": data[0],
                "stable_debt": data[1],
                "variable_debt": data[2],
                "liquidity_rate": data[6],
                "usage_as_collateral": data[8],
            }
        except Exception as e:
            console.print(f"[red]Error getting user reserve data: {e}[/red]")
            raise

    def get_reserve_data(self, asset: str) -> Dict[str, Any]:
        """Get reserve data for asset."""
        try:
            data = call_contract_function(
                self.pool.functions.getReserveData,
                Web3.to_checksum_address(asset)
            )

            return {
                "atoken_address": data[8],
                "variable_debt_token_address": data[10],
                "liquidity_rate": format_units(data[2], 27),  # Ray units
                "variable_borrow_rate": format_units(data[4], 27),
            }
        except Exception as e:
            console.print(f"[red]Error getting reserve data: {e}[/red]")
            raise

    def calculate_apy(self, rate: int) -> float:
        """Calculate APY from Aave rate (in Ray units)."""
        # APY = (1 + rate/seconds_per_year)^seconds_per_year - 1
        rate_per_second = rate / (10 ** 27)
        seconds_per_year = 365 * 24 * 60 * 60
        apy = (1 + rate_per_second) ** seconds_per_year - 1
        return apy * 100  # Convert to percentage
