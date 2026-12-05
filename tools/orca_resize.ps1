param([int]$W = 1536, [int]$H = 960, [int]$X = 0, [int]$Y = 0)
$hwnd = [IntPtr][int64]((& "$PSScriptRoot\orca_hwnd.ps1").Trim())
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class RS {
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
}
"@
[RS]::SetWindowPos($hwnd, [IntPtr]::Zero, $X, $Y, $W, $H, 0x0004 -bor 0x0040) | Out-Null
Start-Sleep -Milliseconds 900
"resized to ${W}x${H} at $X,$Y"
