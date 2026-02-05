use crate::contracts::aave_v3::UserAccountData;
use anyhow::Result;
use tracing::{info, warn, error};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum HealthStatus {
    NoDebt,
    Healthy,
    Warning,
    Critical,
    Liquidatable,
}

pub struct PositionMonitor {
    warning_threshold: f64,
    critical_threshold: f64,
}

impl PositionMonitor {
    pub fn new(warning_threshold: f64, critical_threshold: f64) -> Self {
        Self {
            warning_threshold,
            critical_threshold,
        }
    }

    pub fn check_health(&self, account_data: &UserAccountData) -> HealthStatus {
        if account_data.health_factor == f64::INFINITY {
            return HealthStatus::NoDebt;
        }

        if account_data.health_factor < 1.0 {
            HealthStatus::Liquidatable
        } else if account_data.health_factor < self.critical_threshold {
            HealthStatus::Critical
        } else if account_data.health_factor < self.warning_threshold {
            HealthStatus::Warning
        } else {
            HealthStatus::Healthy
        }
    }

    pub fn log_status(&self, account_data: &UserAccountData) {
        let status = self.check_health(account_data);

        match status {
            HealthStatus::NoDebt => {
                info!("✅ Position Status: NO DEBT");
            }
            HealthStatus::Healthy => {
                info!("✅ Position Status: HEALTHY");
            }
            HealthStatus::Warning => {
                warn!("⚠️  Position Status: WARNING");
            }
            HealthStatus::Critical => {
                error!("🚨 Position Status: CRITICAL");
            }
            HealthStatus::Liquidatable => {
                error!("💀 Position Status: LIQUIDATABLE");
            }
        }

        info!("Total Collateral: ${:.2}", account_data.total_collateral_usd);
        info!("Total Debt: ${:.2}", account_data.total_debt_usd);
        info!("Available Borrows: ${:.2}", account_data.available_borrows_usd);
        info!("Health Factor: {:.4}", account_data.health_factor);
        info!("LTV: {:.2}%", account_data.ltv * 100.0);
        info!(
            "Liquidation Threshold: {:.2}%",
            account_data.liquidation_threshold * 100.0
        );
    }

    pub fn should_alert(&self, account_data: &UserAccountData) -> bool {
        let status = self.check_health(account_data);
        matches!(
            status,
            HealthStatus::Critical | HealthStatus::Liquidatable
        )
    }
}

pub fn display_position_table(account_data: &UserAccountData) {
    println!("\n╔════════════════════════════════════════════════════════╗");
    println!("║              LENDING POSITION SUMMARY                  ║");
    println!("╠════════════════════════════════════════════════════════╣");
    println!(
        "║ Total Collateral: ${:>36.2} ║",
        account_data.total_collateral_usd
    );
    println!(
        "║ Total Debt:       ${:>36.2} ║",
        account_data.total_debt_usd
    );
    println!(
        "║ Available Borrows:${:>36.2} ║",
        account_data.available_borrows_usd
    );
    println!(
        "║ Health Factor:     {:>37.4} ║",
        account_data.health_factor
    );
    println!(
        "║ LTV:              {:>36.2}% ║",
        account_data.ltv * 100.0
    );
    println!(
        "║ Liq. Threshold:   {:>36.2}% ║",
        account_data.liquidation_threshold * 100.0
    );
    println!("╚════════════════════════════════════════════════════════╝\n");
}
