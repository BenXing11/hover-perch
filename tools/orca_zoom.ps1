param([int]$Notches = -4, [double]$Fx = 0.62, [double]$Fy = 0.55)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class FocusScroll {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTF r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int d, int e);
}
public struct RECTF { public int L; public int T; public int R; public int B; }
"@
$p = Get-Process orca-slicer -ErrorAction Stop | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$h = $p.MainWindowHandle
[FocusScroll]::ShowWindow($h, 9) | Out-Null
$fg = [FocusScroll]::GetForegroundWindow()
$wpid = [uint32]0
$fgThread = [FocusScroll]::GetWindowThreadProcessId($fg, [ref]$wpid)
$myThread = [FocusScroll]::GetCurrentThreadId()
[FocusScroll]::AttachThreadInput($myThread, $fgThread, $true) | Out-Null
[FocusScroll]::BringWindowToTop($h) | Out-Null
[FocusScroll]::SetForegroundWindow($h) | Out-Null
[FocusScroll]::AttachThreadInput($myThread, $fgThread, $false) | Out-Null
Start-Sleep -Milliseconds 500
$now = [FocusScroll]::GetForegroundWindow()
$r = New-Object RECTF
[FocusScroll]::GetWindowRect($h, [ref]$r) | Out-Null
$x = [int]($r.L + ($r.R - $r.L) * $Fx)
$y = [int]($r.T + ($r.B - $r.T) * $Fy)
[FocusScroll]::SetCursorPos($x, $y) | Out-Null
Start-Sleep -Milliseconds 200
for ($i = 0; $i -lt [Math]::Abs($Notches); $i++) {
  [FocusScroll]::mouse_event(0x0800, 0, 0, ([int](120 * [Math]::Sign($Notches))), 0)
  Start-Sleep -Milliseconds 120
}
"focused=$($now -eq $h) rect=$($r.L),$($r.T) $($r.R-$r.L)x$($r.B-$r.T) scroll=$Notches at $x,$y"
