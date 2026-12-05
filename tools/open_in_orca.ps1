param([string]$File)
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class FocusOrca {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr h, bool alt);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, System.Text.StringBuilder s, int n);
}
"@
# close any palette that grabbed the previous keystrokes
[System.Windows.Forms.SendKeys]::SendWait("{ESC}")
Start-Sleep -Milliseconds 300

$p = Get-Process orca-slicer -ErrorAction Stop | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$h = $p.MainWindowHandle
[FocusOrca]::ShowWindow($h, 9) | Out-Null
[FocusOrca]::SetForegroundWindow($h) | Out-Null
[FocusOrca]::SwitchToThisWindow($h, $true)
Start-Sleep -Milliseconds 700
$fg = [FocusOrca]::GetForegroundWindow()
$sb = New-Object System.Text.StringBuilder 256
[FocusOrca]::GetWindowText($fg, $sb, 256) | Out-Null
Write-Output "foreground: '$($sb.ToString())' (orca hwnd $h / fg $fg)"
if ($fg -ne $h) { throw "could not focus OrcaSlicer" }

[System.Windows.Forms.SendKeys]::SendWait("^o")
Start-Sleep -Milliseconds 1500
[System.Windows.Forms.SendKeys]::SendWait($File)
Start-Sleep -Milliseconds 500
[System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
Start-Sleep -Milliseconds 4000
Write-Output "sent Ctrl+O + path"
