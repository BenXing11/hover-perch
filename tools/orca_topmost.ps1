param([switch]$Off)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class TopMost {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
"@
$p = Get-Process orca-slicer -ErrorAction Stop | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$h = $p.MainWindowHandle
[TopMost]::ShowWindow($h, 9) | Out-Null
$after = if ($Off) { [IntPtr]::Zero } else { [IntPtr](-1) }
[TopMost]::SetWindowPos($h, $after, 0, 0, 0, 0, 0x0003) | Out-Null
Start-Sleep -Milliseconds 250
[TopMost]::BringWindowToTop($h) | Out-Null
[TopMost]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 400
"topmost=$(-not $Off) fg_matches=$([TopMost]::GetForegroundWindow() -eq $h)"
