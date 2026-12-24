// ═══════════════════════════════════════════════════════════════
// Astrix-CRM — Rust-модуль
// src/funnel.rs
//
// Функции для работы с воронками продаж:
// - calculate_conversion
// - compute_funnel_metrics
// ═══════════════════════════════════════════════════════════════

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};

// ─────────────────────────────────────────────────────────────
// calculate_conversion
// ─────────────────────────────────────────────────────────────

/// Рассчитывает конверсию воронки в процентах
///
/// Формула: (converted / total) * 100
///
/// Args:
///     total (int): Общее количество элементов (лидов, сделок)
///     converted (int): Количество конвертированных элементов
///
/// Returns:
///     float: Процент конверсии (0.0 — 100.0)
///
/// Example:
///     >>> calculate_conversion(100, 25)
///     25.0
///     >>> calculate_conversion(0, 0)
///     0.0
#[pyfunction]
#[pyo3(name = "calculate_conversion")]
pub fn calculate_conversion(total: u64, converted: u64) -> f64 {
    if total == 0 {
        return 0.0;
    }
    if converted > total {
        // Защита от некорректных данных
        return 100.0;
    }
    (converted as f64 / total as f64) * 100.0
}

// ─────────────────────────────────────────────────────────────
// compute_funnel_metrics
// ─────────────────────────────────────────────────────────────

/// Рассчитывает агрегированные метрики воронки
///
/// Метрики:
/// - win_rate: процент выигранных сделок (от всех закрытых)
/// - avg_deal: средняя сумма выигранной сделки
/// - total_amount: общая сумма всех сделок (won + lost)
/// - total_won: количество выигранных сделок
/// - total_lost: количество проигранных сделок
/// - total_closed: всего закрытых сделок
///
/// Args:
///     deals (list[dict]): Список сделок:
///         [
///             {"amount": 1000.0, "status": "won"},
///             {"amount": 2000.0, "status": "lost"},
///             ...
///         ]
///     Статусы: "won", "lost", "open" (или любые другие)
///
/// Returns:
///     dict: Метрики воронки:
///         {
///             "win_rate": 66.67,
///             "avg_deal": 1500.0,
///             "total_amount": 3500.0,
///             "total_won": 2,
///             "total_lost": 1,
///             "total_closed": 3
///         }
#[pyfunction]
#[pyo3(name = "compute_funnel_metrics")]
pub fn compute_funnel_metrics<'py>(
    py: Python<'py>,
    deals: &Bound<'py, PyList>,
) -> PyResult<Bound<'py, PyDict>> {
    let mut total_won: u64 = 0;
    let mut total_lost: u64 = 0;
    let mut total_open: u64 = 0;
    let mut amount_won: f64 = 0.0;
    let mut amount_lost: f64 = 0.0;
    let mut amount_open: f64 = 0.0;

    for item in deals.iter() {
        let deal = item.downcast::<PyDict>()?;

        // Извлекаем amount
        let amount = if let Some(amount_obj) = deal.get_item("amount")? {
            amount_obj.extract::<f64>().unwrap_or(0.0)
        } else {
            0.0
        };

        // Извлекаем status
        let status = if let Some(status_obj) = deal.get_item("status")? {
            status_obj.extract::<String>().unwrap_or_default()
        } else {
            String::new()
        };

        // Классифицируем
        match status.to_lowercase().as_str() {
            "won" => {
                total_won += 1;
                amount_won += amount;
            }
            "lost" => {
                total_lost += 1;
                amount_lost += amount;
            }
            _ => {
                // "open" или любые другие статусы
                total_open += 1;
                amount_open += amount;
            }
        }
    }

    let total_closed = total_won + total_lost;
    let total_amount = amount_won + amount_lost + amount_open;

    // Рассчитываем метрики
    let win_rate = if total_closed > 0 {
        (total_won as f64 / total_closed as f64) * 100.0
    } else {
        0.0
    };

    let avg_deal = if total_won > 0 {
        amount_won / total_won as f64
    } else {
        0.0
    };

    // Формируем результат
    let result = PyDict::new(py);
    result.set_item("win_rate", win_rate)?;
    result.set_item("avg_deal", avg_deal)?;
    result.set_item("total_amount", total_amount)?;
    result.set_item("total_won", total_won)?;
    result.set_item("total_lost", total_lost)?;
    result.set_item("total_open", total_open)?;
    result.set_item("total_closed", total_closed)?;

    Ok(result)
}

// ─────────────────────────────────────────────────────────────
// Тесты (Rust-уровень)
// ─────────────────────────────────────────────────────────────
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_calculate_conversion() {
        assert_eq!(calculate_conversion(100, 25), 25.0);
        assert_eq!(calculate_conversion(100, 100), 100.0);
        assert_eq!(calculate_conversion(100, 0), 0.0);
        assert_eq!(calculate_conversion(0, 0), 0.0);
        // Защита от некорректных данных
        assert_eq!(calculate_conversion(10, 15), 100.0);
    }
}
