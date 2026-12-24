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

fn find_python() -> String {
    let exe_path = env::current_exe().unwrap_or_default();
    let default_path = PathBuf::from(".");
    let exe_dir = exe_path.parent().unwrap_or(&default_path);

    let backend_dir = get_backend_dir(exe_dir);

    let venv_python = if cfg!(target_os = "windows") {
        backend_dir.join(".venv").join("Scripts").join("python.exe")
    } else {
        backend_dir.join(".venv").join("bin").join("python")
    };

    if venv_python.exists() {
        println!("[INFO] Using venv Python: {:?}", venv_python);
        return venv_python.to_string_lossy().to_string();
    }

    let system_paths: Vec<&str> = if cfg!(target_os = "windows") {
        vec!["python", "python3"]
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
        let result = Command::new(path).arg("--version").output();
        if let Ok(output) = result {
            if output.status.success() {
                let version = String::from_utf8_lossy(&output.stdout);
                println!("[INFO] Found Python at {}: {}", path, version.trim());
                return path.to_string();
            }
        }
    }

    if cfg!(target_os = "windows") {
        "python".to_string()
    } else {
        "python3".to_string()
    }
}

fn get_backend_dir(exe_dir: &PathBuf) -> PathBuf {
    // Приоритет 1: Рядом с бинарником (для AppImage: /tmp/.mount_.../usr/bin/backend)
    let next_to_exe = exe_dir.join("backend");
    if next_to_exe.exists() {
        println!("[INFO] Found backend next to exe: {:?}", next_to_exe);
        return next_to_exe;
    }

    // Приоритет 2: В Resources (для AppImage: /tmp/.mount_.../Resources/backend)
    let resources = exe_dir.join("../Resources/backend");
    if resources.exists() {
        println!("[INFO] Found backend in Resources: {:?}", resources);
        return resources;
    }

    // Приоритет 3: Относительно CARGO_MANIFEST_DIR (для dev-режима)
    if cfg!(debug_assertions) {
        let dev_backend = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("backend"))
            .unwrap_or_else(|| PathBuf::from("backend"));
        if dev_backend.exists() {
            println!("[INFO] Found backend in dev mode: {:?}", dev_backend);
            return dev_backend;
        }
    }

    // Приоритет 4: Относительно текущей директории
    let current = std::env::current_dir().unwrap_or_default().join("backend");
    if current.exists() {
        println!("[INFO] Found backend in current dir: {:?}", current);
        return current;
    }

    // Fallback
    println!("[WARN] Backend not found, using default path");
    exe_dir.join("backend")
}

fn start_backend() -> Result<Child, String> {
    let exe_path = env::current_exe().unwrap_or_default();
    let default_path = PathBuf::from(".");
    let exe_dir = exe_path.parent().unwrap_or(&default_path);
    
    let backend_dir = get_backend_dir(exe_dir);
    let python_path = find_python();

    println!("[INFO] Backend directory: {:?}", backend_dir);
    println!("[INFO] Using Python: {}", python_path);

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