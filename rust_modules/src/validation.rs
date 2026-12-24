// ═══════════════════════════════════════════════════════════════
// Astrix-CRM — Rust-модуль
// src/validation.rs
//
// Функции валидации:
// - validate_email
// - validate_phone
// - validate_deal_amount
// - batch_validate_leads
// ═══════════════════════════════════════════════════════════════

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyList};
use regex::Regex;
use std::sync::LazyLock;

// ─────────────────────────────────────────────────────────────
// Regex — компилируем один раз (LazyLock — thread-safe)
// ─────────────────────────────────────────────────────────────

/// Email: стандартная RFC-подобная проверка
static EMAIL_REGEX: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$").unwrap()
});

/// Телефон: E.164 формат или российский формат
static PHONE_REGEX: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"^\+?[1-9]\d{9,14}$").unwrap()
});

// ─────────────────────────────────────────────────────────────
// validate_email
// ─────────────────────────────────────────────────────────────

/// Проверяет валидность email-адреса
#[pyfunction]
#[pyo3(name = "validate_email")]
pub fn validate_email(email: &str) -> bool {
    if email.is_empty() || email.len() > 254 {
        return false;
    }
    EMAIL_REGEX.is_match(email)
}

// ─────────────────────────────────────────────────────────────
// validate_phone
// ─────────────────────────────────────────────────────────────

/// Проверяет валидность номера телефона
#[pyfunction]
#[pyo3(name = "validate_phone")]
pub fn validate_phone(phone: &str) -> bool {
    if phone.is_empty() {
        return false;
    }
    // Убираем пробелы, дефисы, скобки для удобства
    let cleaned: String = phone
        .chars()
        .filter(|c| c.is_ascii_digit() || *c == '+')
        .collect();

    if cleaned.len() < 10 || cleaned.len() > 15 {
        return false;
    }

    PHONE_REGEX.is_match(&cleaned)
}

// ─────────────────────────────────────────────────────────────
// validate_deal_amount
// ─────────────────────────────────────────────────────────────

/// Проверяет валидность суммы сделки (должна быть > 0 и не NaN/Infinity)
#[pyfunction]
#[pyo3(name = "validate_deal_amount")]
pub fn validate_deal_amount(amount: f64) -> bool {
    amount.is_finite() && amount > 0.0
}

// ─────────────────────────────────────────────────────────────
// batch_validate_leads
// ─────────────────────────────────────────────────────────────

/// Пакетная валидация списка лидов
#[pyfunction]
#[pyo3(name = "batch_validate_leads")]
pub fn batch_validate_leads<'py>(
    py: Python<'py>,
    leads: &Bound<'py, PyList>,
) -> PyResult<Bound<'py, PyList>> {
    let results = PyList::empty(py);

    for item in leads.iter() {
        let lead = item.downcast::<PyDict>()?;
        let mut errors: Vec<String> = Vec::new();

        // ─── email (обязательно) ───────────────────────────
        if let Some(email_obj) = lead.get_item("email")? {
            if let Ok(email) = email_obj.extract::<String>() {
                if !validate_email(&email) {
                    errors.push("invalid_email".to_string());
                }
            } else {
                errors.push("invalid_email_type".to_string());
            }
        } else {
            errors.push("email_required".to_string());
        }

        // ─── phone (опционально) ───────────────────────────
        if let Some(phone_obj) = lead.get_item("phone")? {
            if !phone_obj.is_none() {
                if let Ok(phone) = phone_obj.extract::<String>() {
                    if !phone.is_empty() && !validate_phone(&phone) {
                        errors.push("invalid_phone".to_string());
                    }
                }
            }
        }

        // ─── deal_amount (опционально) ─────────────────────
        if let Some(amount_obj) = lead.get_item("deal_amount")? {
            if !amount_obj.is_none() {
                if let Ok(amount) = amount_obj.extract::<f64>() {
                    if !validate_deal_amount(amount) {
                        errors.push("invalid_deal_amount".to_string());
                    }
                }
            }
        }

        // ─── name (опционально) ────────────────────────────
        if let Some(name_obj) = lead.get_item("name")? {
            if !name_obj.is_none() {
                if let Ok(name) = name_obj.extract::<String>() {
                    if name.trim().is_empty() {
                        errors.push("empty_name".to_string());
                    }
                }
            }
        }

        // ─── Формируем результат ───────────────────────────
        let result = PyDict::new(py);
        result.set_item("valid", errors.is_empty())?;
        result.set_item("errors", errors)?;
        results.append(result)?;
    }

    Ok(results)
}

// ─────────────────────────────────────────────────────────────
// Тесты (Rust-уровень)
// ─────────────────────────────────────────────────────────────
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_validate_email() {
        assert!(validate_email("user@example.com"));
        assert!(validate_email("test.user+tag@domain.co.uk"));
        assert!(!validate_email("bad-email"));
        assert!(!validate_email("@domain.com"));
        assert!(!validate_email(""));
    }

    #[test]
    fn test_validate_phone() {
        assert!(validate_phone("+79991234567"));
        assert!(validate_phone("89991234567"));
        assert!(!validate_phone("123"));
        assert!(!validate_phone(""));
    }

    #[test]
    fn test_validate_deal_amount() {
        assert!(validate_deal_amount(1000.0));
        assert!(validate_deal_amount(0.01));
        assert!(!validate_deal_amount(0.0));
        assert!(!validate_deal_amount(-1.0));
        assert!(!validate_deal_amount(f64::NAN));
        assert!(!validate_deal_amount(f64::INFINITY));
    }
}