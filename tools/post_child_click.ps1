param([int]$X, [int]$Y)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class PC {
  public struct P { public int X; public int Y; }
  public struct R { public int L,T,Rr,B; }
  [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(P p);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
}
"@
$p = New-Object PC+P; $p.X=$X; $p.Y=$Y
$h = [PC]::WindowFromPoint($p)
$r = New-Object PC+R
[PC]::GetWindowRect($h, [ref]$r) | Out-Null
$cx = $X - $r.L
$cy = $Y - $r.T
$lp = [IntPtr](($cy -shl 16) -bor ($cx -band 0xFFFF))
[PC]::PostMessage($h, 0x0200, [IntPtr]::Zero, $lp) | Out-Null   # WM_MOUSEMOVE
Start-Sleep -Milliseconds 120
[PC]::PostMessage($h, 0x0201, [IntPtr]1, $lp) | Out-Null         # WM_LBUTTONDOWN (MK_LBUTTON)
Start-Sleep -Milliseconds 120
[PC]::PostMessage($h, 0x0202, [IntPtr]::Zero, $lp) | Out-Null    # WM_LBUTTONUP
"posted to $([int64]$h) client $cx,$cy"
