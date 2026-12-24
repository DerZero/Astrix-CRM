// ═══════════════════════════════════════════════════════════════
// Astrix-CRM — Rust-модуль (PyO3)
// src/lib.rs
//
// Точка входа: регистрирует все функции в Python-модуле astrix_rust
// ═══════════════════════════════════════════════════════════════

use pyo3::prelude::*;

// Подмодули
mod validation;
mod funnel;
mod deals;

/// Python-модуль astrix_rust
///
/// Экспортирует функции для:
/// - Валидации (email, phone, deal_amount, batch)
/// - Расчёта воронок (conversion, metrics)
/// - Работы со сделками (sort_by_stage)
#[pymodule]
fn astrix_rust(m: &Bound<'_, PyModule>) -> PyResult<()> {
    // ─── Валидация ─────────────────────────────────────────
    m.add_function(wrap_pyfunction!(validation::validate_email, m)?)?;
    m.add_function(wrap_pyfunction!(validation::validate_phone, m)?)?;
    m.add_function(wrap_pyfunction!(validation::validate_deal_amount, m)?)?;
    m.add_function(wrap_pyfunction!(validation::batch_validate_leads, m)?)?;

    // ─── Воронки ───────────────────────────────────────────
    m.add_function(wrap_pyfunction!(funnel::calculate_conversion, m)?)?;
    m.add_function(wrap_pyfunction!(funnel::compute_funnel_metrics, m)?)?;

    // ─── Сделки ────────────────────────────────────────────
    m.add_function(wrap_pyfunction!(deals::sort_deals_by_stage, m)?)?;

    // ─── Мета-информация ───────────────────────────────────
    m.add("__version__", env!("CARGO_PKG_VERSION"))?;

    Ok(())
}
