using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Text.RegularExpressions;
using System.Windows.Forms;

[assembly: AssemblyTitle("STRUX")]
[assembly: AssemblyProduct("STRUX")]
[assembly: AssemblyDescription("STRUX - 3D STRUCTURAL ANALYSIS")]

internal static class STRUXLauncher
{
    private static int Main(string[] args)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        try
        {
            string[] environments = {
                Path.Combine(root, ".venv", "Scripts"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                             "Forth_Bridge_Project", ".venv", "Scripts")
            };
            foreach (string scripts in environments)
            {
                string python = Path.Combine(scripts, "python.exe");
                string pythonw = Path.Combine(scripts, "pythonw.exe");
                if (!File.Exists(python) || !File.Exists(pythonw))
                    continue;
                using (Process probe = Process.Start(StartInfo(python, "-c \"from PyQt6 import QtWidgets\"", root)))
                {
                    probe.WaitForExit();
                    if (probe.ExitCode != 0)
                        continue;
                }
                string arguments = Quote(Path.Combine(root, "bridge_app.py"));
                foreach (string argument in args)
                    arguments += " " + Quote(argument);
                using (Process app = Process.Start(StartInfo(pythonw, arguments, root)))
                {
                    app.WaitForExit();
                    return app.ExitCode;
                }
            }
            throw new InvalidOperationException("Run run_app.bat to prepare the STRUX Python environment.");
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "STRUX", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }

    private static ProcessStartInfo StartInfo(string executable, string arguments, string root)
    {
        return new ProcessStartInfo(executable, arguments) {
            WorkingDirectory = root, UseShellExecute = false, CreateNoWindow = true
        };
    }

    private static string Quote(string argument)
    {
        return "\"" + Regex.Replace(argument, @"(\\*)(""|$)", match =>
            match.Groups[1].Value + match.Groups[1].Value +
            (match.Groups[2].Value.Length == 0 ? "" : "\\\"")) + "\"";
    }
}
