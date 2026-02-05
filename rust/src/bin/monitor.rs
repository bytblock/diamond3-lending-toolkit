use diamond3_lending_toolkit::{
    config::{Config, protocols, parse_address},
    contracts::aave_v3::{AaveV3Protocol, UserAccountData},
    operations::monitor::{PositionMonitor, display_position_table},
};
use clap::Parser;
use tracing::{info, error};
use tracing_subscriber;

#[derive(Parser, Debug)]
#[command(author, version, about = "Monitor lending positions", long_about = None)]
struct Args {
    /// Address to monitor (defaults to wallet address from .env)
    #[arg(short, long)]
    address: Option<String>,

    /// Check continuously (update every N seconds)
    #[arg(short, long, default_value = "0")]
    interval: u64,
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

    info!("Diamond3 Lending Toolkit - Position Monitor");
    info!("RPC: {}", config.rpc_url);

    // Determine address to monitor
    let monitor_address = if let Some(addr) = args.address {
        parse_address(&addr)?
    } else {
        // TODO: Derive address from private key
        error!("Please provide an address with --address flag");
        return Err(anyhow::anyhow!("No address specified"));
    };

    info!("Monitoring address: {:#x}", monitor_address);

    // Initialize Aave V3
    let aave_pool = parse_address(protocols::AAVE_V3_POOL)?;
    let aave_data_provider = parse_address(protocols::AAVE_V3_DATA_PROVIDER)?;
    let aave = AaveV3Protocol::new(aave_pool, aave_data_provider);

    // Initialize position monitor
    let monitor = PositionMonitor::new(
        config.health_factor_warning,
        config.health_factor_critical,
    );

    loop {
        info!("\n=== Fetching Position Data ===");

        // Note: This is a simplified example. In production, you would use
        // Alloy's provider to actually call the contract
        // For now, this demonstrates the structure

        // Mock data for demonstration
        let account_data = UserAccountData {
            total_collateral_usd: 10000.0,
            total_debt_usd: 5000.0,
            available_borrows_usd: 2000.0,
            liquidation_threshold: 0.80,
            ltv: 0.50,
            health_factor: 1.6,
        };

        display_position_table(&account_data);
        monitor.log_status(&account_data);

        if monitor.should_alert(&account_data) {
            error!("⚠️  ALERT: Position needs attention!");
        }

        if args.interval == 0 {
            break;
        }

        info!("Next update in {} seconds...", args.interval);
        tokio::time::sleep(tokio::time::Duration::from_secs(args.interval)).await;
    }

    Ok(())
}
