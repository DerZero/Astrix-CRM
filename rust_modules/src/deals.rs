// ═══════════════════════════════════════════════════════════════
// Astrix-CRM — Rust-модуль
// src/deals.rs
//
// Функции для работы со сделками:
// - sort_deals_by_stage
// ═══════════════════════════════════════════════════════════════

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use std::collections::HashMap;

// ─────────────────────────────────────────────────────────────
// sort_deals_by_stage
// ─────────────────────────────────────────────────────────────

/// Сортирует сделки по этапам воронки (для Kanban-доски)
#[pyfunction]
#[pyo3(name = "sort_deals_by_stage")]
pub fn sort_deals_by_stage<'py>(
    py: Python<'py>,
    deals: &Bound<'py, PyList>,
    stages: &Bound<'py, PyList>,
) -> PyResult<Bound<'py, PyList>> {
    // Строим карту: stage_name -> order_index
    let mut stage_order: HashMap<String, usize> = HashMap::new();
    for (idx, stage_item) in stages.iter().enumerate() {
        if let Ok(stage_name) = stage_item.extract::<String>() {
            stage_order.insert(stage_name, idx);
        }
    }

    // Внутренняя структура для сортировки
    struct DealData<'py> {
        deal: Bound<'py, PyDict>,
        _stage: String, // FIX: префикс _ подавляет warning dead_code
        order: usize,
    }

    let mut deals_data: Vec<DealData> = Vec::new();
    let max_order = stages.len();

    for item in deals.iter() {
        let deal = item.downcast::<PyDict>()?.clone();

        let stage = if let Some(stage_obj) = deal.get_item("stage")? {
            stage_obj.extract::<String>().unwrap_or_default()
        } else {
            String::new()
        };

        let order = stage_order.get(&stage).copied().unwrap_or(max_order);

        deals_data.push(DealData {
            deal,
            _stage: stage,
            order,
        });
    }

    // Сортируем по order (стабильная сортировка сохраняет исходный порядок при равенстве)
    deals_data.sort_by(|a, b| a.order.cmp(&b.order));

    // Формируем результат
    let result = PyList::empty(py);
    for deal_data in deals_data {
        result.append(deal_data.deal)?;
    }

    Ok(result)
}

// ─────────────────────────────────────────────────────────────
// Тесты (Rust-уровень)
// ─────────────────────────────────────────────────────────────
#[cfg(test)]
mod tests {
    // Тесты для PyO3-функций сложно писать без Python-interpreter,
    // поэтому они покрыты в smoke-test (build.sh)
}