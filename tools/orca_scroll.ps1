param([int]$X = 420, [int]$Y = 500, [int]$Notches = -5)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WheelX {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int d, int e);
}
"@
[WheelX]::SetCursorPos($X, $Y) | Out-Null
Start-Sleep -Milliseconds 150
$sign = if ($Notches -lt 0) { 0xFFFFFFFF } else { 0 }
for ($i = 0; $i -lt [Math]::Abs($Notches); $i++) {
    [WheelX]::mouse_event(0x0800, 0, 0, ([int](120 * [Math]::Sign($Notches))), 0)
    Start-Sleep -Milliseconds 120
}
"scrolled $Notches notches at $X,$Y"
