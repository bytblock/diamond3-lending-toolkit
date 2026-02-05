use diamond3_lending_toolkit::{
    config::{Config, protocols, tokens, parse_address, parse_units},
    contracts::diamond3::Diamond3Contract,
    operations::deposit::{DepositParams, validate_deposit, log_deposit_details},
};
use clap::Parser;
use tracing::{info, error};
use tracing_subscriber;

#[derive(Parser, Debug)]
#[command(author, version, about = "Deposit assets to lending protocols via Diamond 3", long_about = None)]
struct Args {
    /// Protocol to deposit to (aave_v3, compound_v3, spark, morpho)
    #[arg(short, long)]
    protocol: String,

    /// Token to deposit (USDC, WETH, DAI, etc.)
    #[arg(short, long)]
    token: String,

    /// Amount to deposit
    #[arg(short, long)]
    amount: f64,

    /// Token decimals (default: 18, USDC/USDT: 6)
    #[arg(short, long, default_value = "18")]
    decimals: u8,

    /// Dry run (don't execute, just validate)
    #[arg(long)]
    dry_run: bool,
}

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    // Initialize tracing
    tracing_subscriber::fmt()
        .with_env_filter("info")
        .init();

    let args = Args::parse();

    // Load configuration
    let config = Config::from_env()?;

    info!("Diamond3 Lending Toolkit - Deposit Operation");
    info!("Protocol: {}", args.protocol);
    info!("Token: {}", args.token);
    info!("Amount: {}", args.amount);

    // Get protocol address
    let protocol_address = match args.protocol.as_str() {
        "aave_v3" => parse_address(protocols::AAVE_V3_POOL)?,
        "compound_v3_usdc" => parse_address(protocols::COMPOUND_V3_USDC)?,
        "compound_v3_eth" => parse_address(protocols::COMPOUND_V3_ETH)?,
        "spark" => parse_address(protocols::SPARK_POOL)?,
        "morpho" => parse_address(protocols::MORPHO)?,
        _ => {
            error!("Unknown protocol: {}", args.protocol);
            return Err(anyhow::anyhow!("Unknown protocol"));
        }
    };

    // Get token address
    let token_address = match args.token.as_str() {
        "WETH" => parse_address(tokens::WETH)?,
        "USDC" => parse_address(tokens::USDC)?,
        "USDT" => parse_address(tokens::USDT)?,
        "DAI" => parse_address(tokens::DAI)?,
        "WBTC" => parse_address(tokens::WBTC)?,
        _ => {
            error!("Unknown token: {}", args.token);
            return Err(anyhow::anyhow!("Unknown token"));
        }
    };

    // Convert amount to wei
    let amount_wei = parse_units(args.amount, args.decimals);

    // TODO: Get user address from private key
    let user_address = parse_address("0x0000000000000000000000000000000000000000")?;

    // Create deposit parameters
    let params = DepositParams::new(
        protocol_address,
        token_address,
        amount_wei,
        user_address,
    );

    // Validate deposit
    validate_deposit(&params).await?;

    // Log details
    log_deposit_details(&params);

    if args.dry_run {
        info!("DRY RUN - Not executing transaction");
        return Ok(());
    }

    // Initialize Diamond 3 contract
    let diamond3_address = parse_address(crate::config::DIAMOND3_PROXY)?;
    let diamond3 = Diamond3Contract::new(diamond3_address);

    // In production, you would:
    // 1. Create provider and signer
    // 2. Build and sign transaction
    // 3. Send transaction
    // 4. Wait for confirmation

    info!("Transaction prepared successfully");
    info!("Note: Full transaction execution requires provider integration");

    Ok(())
}
