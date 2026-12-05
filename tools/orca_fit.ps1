Add-Type @"
using System;
using System.Runtime.InteropServices;
public class FitWin {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern int GetSystemMetrics(int i);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
}
"@
$p = Get-Process orca-slicer | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$h = $p.MainWindowHandle
$w = [FitWin]::GetSystemMetrics(0); $ht = [FitWin]::GetSystemMetrics(1)
"screen: ${w}x${ht}"
[FitWin]::ShowWindow($h, 9) | Out-Null
[FitWin]::SetWindowPos($h, [IntPtr]::Zero, 0, 0, $w, $ht, 0x0040) | Out-Null
Start-Sleep -Milliseconds 800
"fitted"
