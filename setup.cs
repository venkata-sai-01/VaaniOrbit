using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Diagnostics;
class Setup {
    static int Main(string[] args) {
        bool check = args.Length == 1 && args[0] == "--check";
        string path = Path.Combine(check ? Path.GetTempPath() :
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "VaaniOrbit-0.9.1-" + Guid.NewGuid().ToString("N").Substring(0,8));
        Console.WriteLine("Extract VaaniOrbit into " + path);
        if (!check) {
            Console.WriteLine("Run Install-AI.cmd for Python, Ollama, Whisper and Qwen (several GB)? [y/N]");
            if (!String.Equals(Console.ReadLine(),"y",StringComparison.OrdinalIgnoreCase)) return 1;
        }
        if (Directory.Exists(path)) return 2;
        Directory.CreateDirectory(path);
        using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("desktop.zip"))
        using (var zip = new ZipArchive(stream)) {
            foreach (var file in zip.Entries) {
                if (file.Name != file.FullName || file.Name.Contains(":")) return 3;
                file.ExtractToFile(Path.Combine(path, file.Name));
            }
        }
        foreach (var name in new[]{"live.py","Install-AI.cmd","Start-Live.cmd","action_lab.py"})
            if (!File.Exists(Path.Combine(path,name))) return 4;
        if (check) {Directory.Delete(path,true);return 0;}
        var proc = Process.Start(new ProcessStartInfo(Path.Combine(Environment.SystemDirectory,"cmd.exe"),"/d /c Install-AI.cmd")
            {WorkingDirectory=path,UseShellExecute=false});
        proc.WaitForExit();
        return proc.ExitCode;
    }
}
