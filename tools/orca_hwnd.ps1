param([switch]$Quiet)
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class OW {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP p, IntPtr l);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  public static IntPtr Find(string cls, string titlePart) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      var c = new StringBuilder(200); GetClassName(h, c, 200);
      if (c.ToString() != cls) return true;
      var t = new StringBuilder(400); GetWindowText(h, t, 400);
      if (titlePart != "" && t.ToString().IndexOf(titlePart, StringComparison.OrdinalIgnoreCase) < 0) return true;
      found = h; return false;
    }, IntPtr.Zero);
    return found;
  }
}
"@
$h = [OW]::Find("wxWindowNR", "OrcaSlicer")
if ($h -eq [IntPtr]::Zero) { $h = [OW]::Find("wxWindowNR", "") }
if (-not $Quiet) { "$([int64]$h)" } else { $h }
