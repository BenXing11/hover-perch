param([int]$CX, [int]$CY)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class PostClick2 {
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
}
"@
$p = Get-Process orca-slicer -ErrorAction Stop | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$h = $p.MainWindowHandle
$lp = [IntPtr](($CY -shl 16) -bor ($CX -band 0xFFFF))
[PostClick2]::PostMessage($h, 0x0200, [IntPtr]0, $lp) | Out-Null
[PostClick2]::PostMessage($h, 0x0201, [IntPtr]1, $lp) | Out-Null
Start-Sleep -Milliseconds 80
[PostClick2]::PostMessage($h, 0x0202, [IntPtr]0, $lp) | Out-Null
"posted click at client $CX,$CY"
