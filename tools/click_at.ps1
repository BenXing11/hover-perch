param([int]$X, [int]$Y, [int]$Sleep = 1200)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class ClickAt {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, int e);
}
"@
[ClickAt]::SetCursorPos($X, $Y) | Out-Null
Start-Sleep -Milliseconds 200
[ClickAt]::mouse_event(0x0002, 0, 0, 0, 0)
[ClickAt]::mouse_event(0x0004, 0, 0, 0, 0)
Start-Sleep -Milliseconds $Sleep
"clicked $X,$Y"
