#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use std::{process::{Child,Command},sync::Mutex};
struct Session(Mutex<Option<Child>>);
extern "C" {fn sample_delay(ms:u32)->u32;}

#[tauri::command]
fn delay(ms:u32)->u32 {unsafe {sample_delay(ms)}}

#[tauri::command]
fn launch(session:tauri::State<'_,Session>,control:bool,history:bool,advanced:bool,live:bool)->Result<String,String>{
    let mut state=session.0.lock().map_err(|_|"Cannot access session")?;
    if let Some(child)=state.as_mut(){
        if child.try_wait().map_err(|_|"Cannot inspect session")?.is_none(){return Err("Already running. Stop before restarting.".into())}
    }
    let dir=std::env::current_exe().map_err(|_|"Cannot locate launcher")?.parent().unwrap().to_path_buf();
    let app=if live{"live.py"}else if advanced{"gateway.py"}else{"orbit.py"};
    if !dir.join(app).is_file(){return Err("Keep the executable beside the extracted desktop files.".into())}
    let interpreter=dir.join(if cfg!(windows){".live-env/Scripts/python.exe"}else{".live-env/bin/python"});
    if live && !interpreter.is_file(){return Err("Set up the Live virtual environment first.".into())}
    let mut cmd=if live{Command::new(interpreter)}else{Command::new(if cfg!(windows){"py"}else{"python3"})};
    cmd.current_dir(&dir);
    if !live && cfg!(windows){cmd.arg("-3");}
    cmd.arg(app);
    if !live && control{cmd.arg("--control");}
    if !live && history{cmd.arg("--history");}
    *state=Some(cmd.spawn().map_err(|_|"Install Python 3 and verify the desktop files.")?);
    if live{return Ok("Live started. Pin one window and review each plan.".into())}
    Ok("Launcher started. Check the browser window for the studio.".into())
}

fn terminate(session:&Session){
    if let Ok(mut state)=session.0.lock(){
        if let Some(mut child)=state.take(){let _=child.kill(); let _=child.wait();}
    }
}
#[tauri::command]
fn stop(session:tauri::State<'_,Session>){terminate(&session);}

fn main(){
    use tauri::Manager;
    tauri::Builder::default().manage(Session(Mutex::new(None)))
        .invoke_handler(tauri::generate_handler![launch,stop,delay])
        .on_window_event(|window,event|if let tauri::WindowEvent::Destroyed=event{terminate(&window.state::<Session>());})
        .run(tauri::generate_context!()).expect("Cannot start VaaniOrbit");
}
#[test]
fn delay_limits(){assert_eq!(delay(0),2000);assert_eq!(delay(4000),5000);assert_eq!(delay(u32::MAX),120000);}
