"""Diamond 3 (Yield) contract interaction module."""

from typing import Dict, Any, List
from web3 import Web3
from web3.contract import Contract
import json
import os
from ..utils.helpers import format_units, parse_units, console
from ..utils.rpc import call_contract_function

# Minimal Diamond 3 ABI (add functions as needed)
DIAMOND3_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "uint256", "name": "amount", "type": "uint256"},
            {"internalType": "address", "name": "onBehalfOf", "type": "address"},
            {"internalType": "uint16", "name": "referralCode", "type": "uint16"}
        ],
        "name": "supply",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "uint256", "name": "amount", "type": "uint256"},
            {"internalType": "address", "name": "to", "type": "address"}
        ],
        "name": "withdraw",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "uint256", "name": "amount", "type": "uint256"},
            {"internalType": "uint256", "name": "interestRateMode", "type": "uint256"},
            {"internalType": "uint16", "name": "referralCode", "type": "uint16"},
            {"internalType": "address", "name": "onBehalfOf", "type": "address"}
        ],
        "name": "borrow",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "uint256", "name": "amount", "type": "uint256"},
            {"internalType": "uint256", "name": "interestRateMode", "type": "uint256"},
            {"internalType": "address", "name": "onBehalfOf", "type": "address"}
        ],
        "name": "repay",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "asset", "type": "address"},
            {"internalType": "bool", "name": "useAsCollateral", "type": "bool"}
        ],
        "name": "setUserUseReserveAsCollateral",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "protocol", "type": "address"},
            {"internalType": "address", "name": "collateralAsset", "type": "address"},
            {"internalType": "address", "name": "debtAsset", "type": "address"},
            {"internalType": "address", "name": "user", "type": "address"},
            {"internalType": "uint256", "name": "debtToCover", "type": "uint256"},
            {"internalType": "bool", "name": "receiveAToken", "type": "bool"}
        ],
        "name": "liquidationCall",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
]

class Diamond3Contract:
    """Wrapper for Diamond 3 contract interactions."""

    def __init__(self, w3: Web3, contract_address: str):
        """Initialize Diamond 3 contract."""
        self.w3 = w3
        self.contract: Contract = w3.eth.contract(
            address=Web3.to_checksum_address(contract_address),
            abi=DIAMOND3_ABI
        )
        self.address = contract_address

    def supply(
        self,
        protocol: str,
        asset: str,
        amount: int,
        on_behalf_of: str,
        referral_code: int = 0
    ) -> Any:
        """Supply assets to lending protocol through Diamond 3."""
        return self.contract.functions.supply(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(asset),
            amount,
            Web3.to_checksum_address(on_behalf_of),
            referral_code
        )

    def withdraw(
        self,
        protocol: str,
        asset: str,
        amount: int,
        to: str
    ) -> Any:
        """Withdraw assets from lending protocol through Diamond 3."""
        return self.contract.functions.withdraw(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(asset),
            amount,
            Web3.to_checksum_address(to)
        )

    def borrow(
        self,
        protocol: str,
        asset: str,
        amount: int,
        interest_rate_mode: int,
        on_behalf_of: str,
        referral_code: int = 0
    ) -> Any:
        """Borrow assets from lending protocol through Diamond 3."""
        return self.contract.functions.borrow(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(asset),
            amount,
            interest_rate_mode,
            referral_code,
            Web3.to_checksum_address(on_behalf_of)
        )

    def repay(
        self,
        protocol: str,
        asset: str,
        amount: int,
        interest_rate_mode: int,
        on_behalf_of: str
    ) -> Any:
        """Repay borrowed assets to lending protocol through Diamond 3."""
        return self.contract.functions.repay(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(asset),
            amount,
            interest_rate_mode,
            Web3.to_checksum_address(on_behalf_of)
        )

    def set_user_use_reserve_as_collateral(
        self,
        protocol: str,
        asset: str,
        use_as_collateral: bool
    ) -> Any:
        """Set whether to use asset as collateral."""
        return self.contract.functions.setUserUseReserveAsCollateral(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(asset),
            use_as_collateral
        )

    def liquidation_call(
        self,
        protocol: str,
        collateral_asset: str,
        debt_asset: str,
        user: str,
        debt_to_cover: int,
        receive_atoken: bool
    ) -> Any:
        """Liquidate undercollateralized position."""
        return self.contract.functions.liquidationCall(
            Web3.to_checksum_address(protocol),
            Web3.to_checksum_address(collateral_asset),
            Web3.to_checksum_address(debt_asset),
            Web3.to_checksum_address(user),
            debt_to_cover,
            receive_atoken
        )
