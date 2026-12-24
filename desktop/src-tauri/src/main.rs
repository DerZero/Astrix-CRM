#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::{Child, Command};
use std::sync::Mutex;
use std::env;
use std::path::PathBuf;
use std::time::Duration;
use tauri::Manager;

struct AppState {
    backend_process: Mutex<Option<Child>>,
}

/// Ищет исполняемый файл Python в системе
fn find_python() -> String {
    // 1. Сначала ищем в venv внутри ресурсов (для разработки)
    let exe_path = env::current_exe().unwrap_or_default();
    let exe_dir = exe_path.parent().unwrap_or(&PathBuf::from("."));
    
    // Путь к backend внутри AppImage: <exe_dir>/../Resources/backend (macOS)
    // или <exe_dir>/backend (Linux/Windows в dev-режиме)
    let backend_dir = if cfg!(debug_assertions) {
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("backend"))
            .unwrap_or_else(|| PathBuf::from("backend"))
    } else if cfg!(target_os = "macos") {
        exe_dir.join("../Resources/backend")
    } else {
        // Linux (AppImage) и Windows: backend рядом с exe или в resources
        let resources_backend = exe_dir.join("backend");
        if resources_backend.exists() {
            resources_backend
        } else {
            exe_dir.join("../Resources/backend")
        }
    };
    
    // 2. Проверяем venv внутри backend
    let venv_python = if cfg!(target_os = "windows") {
        backend_dir.join(".venv").join("Scripts").join("python.exe")
    } else {
        backend_dir.join(".venv").join("bin").join("python")
    };
    
    if venv_python.exists() {
        println!("[INFO] Using venv Python: {:?}", venv_python);
        return venv_python.to_string_lossy().to_string();
    }
    
    // 3. Ищем системный python3 по абсолютным путям (для AppImage)
    let system_paths = if cfg!(target_os = "windows") {
        vec![
            "python",
            "python3",
            "C:\\Python312\\python.exe",
            "C:\\Python313\\python.exe",
            "C:\\Users\\runneradmin\\AppData\\Local\\Programs\\Python\\Python312\\python.exe",
        ]
    } else {
        vec![
            "python3",
            "/usr/bin/python3",
            "/usr/local/bin/python3",
            "/usr/bin/python3.12",
            "/usr/local/bin/python3.12",
            "/usr/bin/python3.11",
            "/usr/local/bin/python3.11",
        ]
    };
    
    for path in &system_paths {
        let result = Command::new(path)
            .arg("--version")
            .output();
        if let Ok(output) = result {
            if output.status.success() {
                let version = String::from_utf8_lossy(&output.stdout);
                println!("[INFO] Found Python at {}: {}", path, version.trim());
                return path.to_string();
            }
        }
    }
    
    // 4. Fallback
    if cfg!(target_os = "windows") {
        "python".to_string()
    } else {
        "python3".to_string()
    }
}

fn get_backend_dir() -> PathBuf {
    let exe_path = env::current_exe().unwrap_or_default();
    let exe_dir = exe_path.parent().unwrap_or(&PathBuf::from("."));
    
    if cfg!(debug_assertions) {
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("backend"))
            .unwrap_or_else(|| PathBuf::from("backend"))
    } else if cfg!(target_os = "macos") {
        exe_dir.join("../Resources/backend")
    } else {
        let resources_backend = exe_dir.join("backend");
        if resources_backend.exists() {
            resources_backend
        } else {
            exe_dir.join("../Resources/backend")
        }
    }
}

fn start_backend() -> Result<Child, String> {
    let backend_dir = get_backend_dir();
    let python_path = find_python();
    
    println!("[INFO] Backend directory: {:?}", backend_dir);
    println!("[INFO] Using Python: {}", python_path);
    
    // Проверяем, что backend существует
    if !backend_dir.exists() {
        return Err(format!("Backend directory not found: {:?}", backend_dir));
    }
    
    let child = Command::new(&python_path)
        .arg("-m")
        .arg("uvicorn")
        .arg("app.main:app")
        .arg("--host")
        .arg("127.0.0.1")
        .arg("--port")
        .arg("8000")
        .current_dir(&backend_dir)
        .env("PYTHONPATH", backend_dir.to_string_lossy().to_string())
        .spawn()
        .map_err(|e| format!("Failed to start backend with '{}': {}", python_path, e))?;
    
    println!("[INFO] Backend started (PID: {})", child.id());
    
    Ok(child)
}

async fn wait_for_backend() -> Result<(), String> {
    let client = reqwest::Client::new();
    let url = "http://127.0.0.1:8000/health";
    
    println!("[INFO] Waiting for backend to be ready...");
    
    for i in 1..=30 {
        tokio::time::sleep(Duration::from_secs(1)).await;
        
        match client.get(url).send().await {
            Ok(response) if response.status().is_success() => {
                println!("[INFO] Backend is ready! (attempt {})", i);
                return Ok(());
            }
            _ => {
                if i % 5 == 0 {
                    println!("[INFO] Still waiting... (attempt {})", i);
                }
            }
        }
    }
    
    Err("Backend did not respond within 30 seconds".to_string())
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("[INFO] Starting Astrix CRM Desktop...");
    
    let backend_process = match start_backend() {
        Ok(child) => Some(child),
        Err(e) => {
            eprintln!("[ERROR] Failed to start backend: {}", e);
            eprintln!("[HINT] Make sure Python 3.12+ is installed on your system");
            return Err(e.into());
        }
    };
    
    if let Err(e) = wait_for_backend().await {
        eprintln!("[ERROR] {}", e);
        if let Some(mut child) = backend_process {
            let _ = child.kill();
        }
        return Err(e.into());
    }
    
    tauri::Builder::default()
        .manage(AppState {
            backend_process: Mutex::new(backend_process),
        })
        .setup(|app| {
            println!("[INFO] Opening WebView at http://localhost:8000");
            
            let window = app.get_webview_window("main");
            if let Some(window) = window {
                let url = "http://localhost:8000".parse().unwrap();
                let _ = window.navigate(url);
            }
            
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::Destroyed = event {
                println!("[INFO] Window closed, stopping backend...");
                
                let state = window.state::<AppState>();
                let mut guard = state.backend_process.lock().unwrap();
                
                if let Some(mut child) = guard.take() {
                    let _ = child.kill();
                    println!("[INFO] Backend stopped");
                }
                
                drop(guard);
                drop(state);
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
    
    Ok(())
}