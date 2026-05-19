// ─────────────────────────────────────────────────────────────────
// PRAXIS — The Open Agentic Governance Operating System
// Constructed and Owned by Vecêstá.co
// https://github.com/vecesta-co/praxis
// License: MIT
// ─────────────────────────────────────────────────────────────────

use std::net::SocketAddr;
use tracing_subscriber::{layer::SubscriberExt, util::SubscriberInitExt};
use gateway::router::create_router;

#[tokio::main]
async def main() -> anyhow::Result<()> {
    // Initialize logging
    tracing_subscriber::registry()
        .with(tracing_subscriber::EnvFilter::new(
            std::env::var("RUST_LOG").unwrap_or_else(|_| "gateway=debug,info".into()),
        ))
        .with(tracing_subscriber::fmt::layer())
        .init();

    tracing::info!("Starting PRAXIS Gateway...");

    let app = create_router().await?;

    let addr = SocketAddr::from(([0, 0, 0, 0], 8080));
    tracing::info!("Listening on {}", addr);
    
    let listener = tokio::net::TcpListener::bind(addr).await?;
    axum::serve(listener, app).await?;

    Ok(())
}
