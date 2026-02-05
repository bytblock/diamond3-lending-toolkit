"""Configuration module for Diamond 3 Lending Toolkit."""

import os
from dotenv import load_dotenv
from web3 import Web3

load_dotenv()

# Network Configuration
RPC_URL = os.getenv("RPC_URL", "https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY")
CHAIN_ID = 1  # Ethereum Mainnet

# Wallet Configuration
PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")

# Gas Configuration
MAX_GAS_PRICE_GWEI = int(os.getenv("MAX_GAS_PRICE_GWEI", "50"))
MAX_PRIORITY_FEE_GWEI = int(os.getenv("MAX_PRIORITY_FEE_GWEI", "2"))

# Monitoring Configuration
HEALTH_FACTOR_WARNING_THRESHOLD = float(os.getenv("HEALTH_FACTOR_WARNING_THRESHOLD", "1.5"))
HEALTH_FACTOR_CRITICAL_THRESHOLD = float(os.getenv("HEALTH_FACTOR_CRITICAL_THRESHOLD", "1.2"))

# Diamond 3 Contract Addresses
DIAMOND3_PROXY = Web3.to_checksum_address("0xf043F73B4856aCe79Fb0A63bcA12f061C98E3535")

# Lending Protocol Addresses (Ethereum Mainnet)
LENDING_PROTOCOLS = {
    "aave_v3": {
        "pool": Web3.to_checksum_address("0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"),
        "pool_data_provider": Web3.to_checksum_address("0x7B4EB56E7CD4b454BA8ff71E4518426369a138a3"),
        "oracle": Web3.to_checksum_address("0x54586bE62E3c3580375aE3723C145253060Ca0C2"),
    },
    "compound_v3": {
        "usdc": Web3.to_checksum_address("0xc3d688B66703497DAA19211EEdff47f25384cdc3"),
        "eth": Web3.to_checksum_address("0xA17581A9E3356d9A858b789D68B4d866e593aE94"),
    },
    "spark": {
        "pool": Web3.to_checksum_address("0xC13e21B648A5Ee794902342038FF3aDAB66BE987"),
        "pool_data_provider": Web3.to_checksum_address("0xFc21d6d146E6086B8359705C8b28512a983db0cb"),
    },
    "morpho": {
        "morpho": Web3.to_checksum_address("0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb"),
    },
}

# Common Token Addresses
TOKENS = {
    "WETH": Web3.to_checksum_address("0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"),
    "USDC": Web3.to_checksum_address("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"),
    "USDT": Web3.to_checksum_address("0xdAC17F958D2ee523a2206206994597C13D831ec7"),
    "DAI": Web3.to_checksum_address("0x6B175474E89094C44Da98b954EedeAC495271d0F"),
    "WBTC": Web3.to_checksum_address("0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599"),
}

# ABI Paths
ABI_DIR = os.path.join(os.path.dirname(__file__), "contracts", "abis")

def get_web3() -> Web3:
    """Get configured Web3 instance."""
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        raise ConnectionError(f"Failed to connect to RPC: {RPC_URL}")
    return w3

def get_account(w3: Web3):
    """Get account from private key."""
    if not PRIVATE_KEY:
        raise ValueError("PRIVATE_KEY not set in environment")
    return w3.eth.account.from_key(PRIVATE_KEY)
