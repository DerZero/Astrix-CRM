// ═══════════════════════════════════════════════════════════════
// Astrix-CRM Desktop — главный файл
// desktop/src-tauri/src/main.rs
//
// Запускает FastAPI как подпроцесс и открывает WebView на localhost:8000
// ═══════════════════════════════════════════════════════════════

#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::{Child, Command};
use std::env;
use std::path::PathBuf;
use std::time::Duration;
use tauri::Manager;

// ─────────────────────────────────────────────────────────────
// Структура для хранения состояния приложения
// ─────────────────────────────────────────────────────────────
struct AppState {
    backend_process: Option<Child>,
}

// ─────────────────────────────────────────────────────────────
// Запуск FastAPI backend
// ─────────────────────────────────────────────────────────────
fn start_backend() -> Result<Child, String> {
    // Определяем путь к backend/
    let exe_path = env::current_exe().map_err(|e| e.to_string())?;
    let exe_dir = exe_path.parent().ok_or("Cannot get exe directory")?;
    
    // В dev-режиме backend находится в ../../backend
    // В prod-режиме — рядом с exe (будет скопирован при сборке)
    let backend_dir = if cfg!(debug_assertions) {
        // Dev: desktop/src-tauri/../../backend
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("backend"))
            .ok_or("Cannot find backend directory")?
    } else {
        // Prod: рядом с exe
        exe_dir.join("backend")
    };
    
    println!("🚀 Запускаем backend из: {:?}", backend_dir);
    
    // Определяем Python-команду
    let python_cmd = if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    };
    
    // Активируем venv и запускаем uvicorn
    let venv_python = if cfg!(target_os = "windows") {
        backend_dir.join(".venv").join("Scripts").join("python.exe")
    } else {
        backend_dir.join(".venv").join("bin").join("python")
    };
    
    let python_path = if venv_python.exists() {
        venv_python.to_string_lossy().to_string()
    } else {
        python_cmd.to_string()
    };
    
    println!("🐍 Используем Python: {}", python_path);
    
    // Запускаем uvicorn
    let child = Command::new(&python_path)
        .arg("-m")
        .arg("uvicorn")
        .arg("app.main:app")
        .arg("--host")
        .arg("127.0.0.1")
        .arg("--port")
        .arg("8000")
        .current_dir(&backend_dir)
        .spawn()
        .map_err(|e| format!("Failed to start backend: {}", e))?;
    
    println!("✅ Backend запущен (PID: {})", child.id());
    
    Ok(child)
}

// ─────────────────────────────────────────────────────────────
// Ожидание готовности backend
// ─────────────────────────────────────────────────────────────
async fn wait_for_backend() -> Result<(), String> {
    let client = reqwest::Client::new();
    let url = "http://127.0.0.1:8000/health";
    
    println!("⏳ Ожидаем готовности backend...");
    
    for i in 1..=30 {
        tokio::time::sleep(Duration::from_secs(1)).await;
        
        match client.get(url).send().await {
            Ok(response) if response.status().is_success() => {
                println!("✅ Backend готов! (попытка {})", i);
                return Ok(());
            }
            _ => {
                if i % 5 == 0 {
                    println!("⏳ Ещё ждём... (попытка {})", i);
                }
            }
        }
    }
    
    Err("Backend не ответил за 30 секунд".to_string())
}

// ─────────────────────────────────────────────────────────────
// Главный вход
// ─────────────────────────────────────────────────────────────
#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("🎨 Запускаем Astrix CRM Desktop...");
    
    // Запускаем backend
    let backend_process = match start_backend() {
        Ok(child) => Some(child),
        Err(e) => {
            eprintln!("❌ Ошибка запуска backend: {}", e);
            eprintln!("💡 Убедитесь, что:");
            eprintln!("   1. Python 3.12+ установлен");
            eprintln!("   2. backend/.venv создан и зависимости установлены");
            eprintln!("   3. Docker запущен (postgres + redis)");
            return Err(e.into());
        }
    };
    
    // Ожидаем готовности backend
    if let Err(e) = wait_for_backend().await {
        eprintln!("❌ {}", e);
        if let Some(mut child) = backend_process {
            let _ = child.kill();
        }
        return Err(e.into());
    }
    
    // Запускаем Tauri
    tauri::Builder::default()
        .manage(AppState { backend_process })
        .setup(|app| {
            println!("🌐 Открываем WebView на http://localhost:8000");
            
            // Получаем главное окно и загружаем URL
            let window = app.get_webview_window("main");
            if let Some(window) = window {
                let _ = window.navigate("http://localhost:8000".parse().unwrap());
            }
            
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                println!("🛑 Окно закрыто, останавливаем backend...");
                
                let state = window.state::<AppState>();
                if let Some(mut child) = state.backend_process.lock().unwrap().take() {
                    let _ = child.kill();
                    println!("✅ Backend остановлен");
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
    
    Ok(())
}
