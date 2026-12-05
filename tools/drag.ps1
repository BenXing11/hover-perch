param([int]$X1, [int]$Y1, [int]$X2, [int]$Y2, [string]$Button = "M", [int]$Steps = 12)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Drag {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, int d, int e);
}
"@
$down = if ($Button -eq "R") { 0x0008 } else { 0x0020 }
$up   = if ($Button -eq "R") { 0x0010 } else { 0x0040 }
[Drag]::SetCursorPos($X1, $Y1) | Out-Null
Start-Sleep -Milliseconds 200
[Drag]::mouse_event($down, 0, 0, 0, 0)
Start-Sleep -Milliseconds 120
for ($i = 1; $i -le $Steps; $i++) {
  $x = [int]($X1 + ($X2 - $X1) * $i / $Steps)
  $y = [int]($Y1 + ($Y2 - $Y1) * $i / $Steps)
  [Drag]::SetCursorPos($x, $y) | Out-Null
  Start-Sleep -Milliseconds 35
}
[Drag]::mouse_event($up, 0, 0, 0, 0)
"dragged $Button $X1,$Y1 -> $X2,$Y2"
