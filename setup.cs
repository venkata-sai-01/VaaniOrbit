using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Diagnostics;

class Setup {
    static int Main(string[] args) {
        bool check = args.Length == 1 && args[0] == "--check";
        string root = Path.Combine(check ? Path.GetTempPath() :
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "Vaaniqora-" + Guid.NewGuid().ToString("N").Substring(0,8));
        Console.WriteLine("Extract Vaaniqora into " + root);
        if (!check) {
            Console.WriteLine("Start setup with Python 3.12 and download dependencies? [y/N]");
            if (!String.Equals(Console.ReadLine(),"y",StringComparison.OrdinalIgnoreCase)) return 1;
        }
        if (Directory.Exists(root)) return 2;
        Directory.CreateDirectory(root);
        try {
            using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("desktop.zip"))
            using (var zip = new ZipArchive(stream)) {
                foreach (var file in zip.Entries) {
                    string dest = Path.GetFullPath(Path.Combine(root,file.FullName));
                    if (file.FullName.Contains(":") || !dest.StartsWith(root+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase)) return 3;
                    if (file.Name.Length==0) continue;
                    Directory.CreateDirectory(Path.GetDirectoryName(dest));
                    using (var input=file.Open())
                    using (var output=File.Open(dest,FileMode.CreateNew,FileAccess.Write)) input.CopyTo(output);
                }
            }
            foreach (var name in new[]{"Vaaniqora.cmd","vaaniqora.py","windows_panel.py","live_coach.py","session_setup.py","src/freefall/brain/loop.py","LICENSE"})
                if (!File.Exists(Path.Combine(root,name))) return 4;
            if (check) return 0;
            Console.WriteLine("Reopen with " + Path.Combine(root,"Vaaniqora.cmd"));
            var proc = Process.Start(new ProcessStartInfo(Path.Combine(Environment.SystemDirectory,"cmd.exe"),"/d /c Vaaniqora.cmd")
                {WorkingDirectory=root,UseShellExecute=false});
            proc.WaitForExit();
            return proc.ExitCode;
        } finally {
            if(check) Directory.Delete(root,true);
        }
    }
}
