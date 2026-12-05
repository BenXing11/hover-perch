Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class ENX {
  public delegate bool EP(IntPtr h, IntPtr l);
  public struct R { public int L,T,Rr,B; }
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP p, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int id);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsWindowEnabled(IntPtr h);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  public static string C(IntPtr h){var s=new StringBuilder(200);GetClassName(h,s,200);return s.ToString();}
  public static string T(IntPtr h){var s=new StringBuilder(400);GetWindowText(h,s,400);return s.ToString();}
  public static string Rc(IntPtr h){R r;GetWindowRect(h,out r);return r.L+","+r.T+" "+(r.Rr-r.L)+"x"+(r.B-r.T);}
}
"@
$ids = @((Get-Process orca-slicer -ErrorAction SilentlyContinue).Id)
"orca process ids: $($ids -join ',')"
$out = New-Object System.Collections.ArrayList
$cb = [ENX+EP]{
  param($h, $l)
  $procId = 0
  [ENX]::GetWindowThreadProcessId($h, [ref]$procId) | Out-Null
  if ($ids -contains $procId) {
    $null = $out.Add(("{0,-10} vis={1,-5} en={2,-5} {3,-14} rect={4,-22} text='{5}'" -f [int64]$h, [ENX]::IsWindowVisible($h), [ENX]::IsWindowEnabled($h), [ENX]::C($h), [ENX]::Rc($h), [ENX]::T($h)))
  }
  return $true
}
[ENX]::EnumWindows($cb, [IntPtr]::Zero) | Out-Null
$out
