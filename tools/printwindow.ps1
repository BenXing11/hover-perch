param([string]$Out = "shots/_pw.png")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class PW {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTP r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
}
public struct RECTP { public int L; public int T; public int R; public int B; }
"@
$h = [IntPtr][int64]((& "$PSScriptRoot\orca_hwnd.ps1").Trim())
if ($h -eq [IntPtr]::Zero) { throw "OrcaSlicer window not found" }
[PW]::ShowWindow($h, 9) | Out-Null
$r = New-Object RECTP
[PW]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.R - $r.L; $ht = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $ht
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [PW]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc)
$full = [System.IO.Path]::GetFullPath($Out)
$bmp.Save($full, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
"printwindow ok=$ok ${w}x${ht} -> $Out"
