fn main() {
    cc::Build::new().cpp(true).file("timing.cpp").compile("timing");
    tauri_build::build()
}
