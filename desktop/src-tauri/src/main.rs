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

fn start_backend() -> Result<Child, String> {
    let exe_path = env::current_exe().map_err(|e| e.to_string())?;
    let exe_dir = exe_path.parent().ok_or("Cannot get exe directory")?;
    
    let backend_dir = if cfg!(debug_assertions) {
        PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .parent()
            .and_then(|p| p.parent())
            .map(|p| p.join("backend"))
            .ok_or("Cannot find backend directory")?
    } else {
        exe_dir.join("backend")
    };
    
    println!("[INFO] Starting backend from: {:?}", backend_dir);
    
    let venv_python = if cfg!(target_os = "windows") {
        backend_dir.join(".venv").join("Scripts").join("python.exe")
    } else {
        backend_dir.join(".venv").join("bin").join("python")
    };
    
    let python_path = if venv_python.exists() {
        venv_python.to_string_lossy().to_string()
    } else if cfg!(target_os = "windows") {
        "python".to_string()
    } else {
        "python3".to_string()
    };
    
    println!("[INFO] Using Python: {}", python_path);
    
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
                
                // === ИСПРАВЛЕНИЕ: Прямой unwrap и явный drop ===
                // Это полностью устраняет путаницу borrow checker с временными объектами Result
                let state = window.state::<AppState>();
                let mut guard = state.backend_process.lock().unwrap();
                
                if let Some(mut child) = guard.take() {
                    let _ = child.kill();
                    println!("[INFO] Backend stopped");
                }
                
                // Явно освобождаем блокировку и состояние
                drop(guard);
                drop(state);
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
    
    Ok(())
}