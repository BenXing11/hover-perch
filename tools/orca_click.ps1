param(
    [string]$Name = "",
    [switch]$Exact,
    [int]$Index = 0,
    [int]$Sleep = 900,
    [int]$X = -1,
    [int]$Y = -1
)
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class MouseX {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, int e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
}
"@
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ProcessIdProperty, 7804)
$win = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if (-not $win) { throw "window not found" }
[MouseX]::SetForegroundWindow($win.Current.NativeWindowHandle) | Out-Null
Start-Sleep -Milliseconds 300

$all = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants,
    [System.Windows.Automation.Condition]::TrueCondition)
$matches = @()
foreach ($e in $all) {
    $nm = $e.Current.Name
    if ($Exact) { if ($nm -ceq $Name) { $matches += $e } }
    else { if ($nm -like "*$Name*") { $matches += $e } }
}
if ($X -ge 0 -and $Y -ge 0) {
    $cx = $X; $cy = $Y
    "clicking at $cx,$cy"
} else {
    if ($matches.Count -eq 0) { throw "no element matching '$Name'" }
    if ($Index -ge $matches.Count) { throw "index $Index out of range ($($matches.Count) matches)" }
    $el = $matches[$Index]
    $r = $el.Current.BoundingRectangle
    $cx = [int]($r.X + $r.Width / 2); $cy = [int]($r.Y + $r.Height / 2)
    "clicking '$($el.Current.Name)' at $cx,$cy rect=$r"
}
[MouseX]::SetCursorPos($cx, $cy) | Out-Null
Start-Sleep -Milliseconds 150
[MouseX]::mouse_event(0x0002, 0, 0, 0, 0)
[MouseX]::mouse_event(0x0004, 0, 0, 0, 0)
Start-Sleep -Milliseconds $Sleep
"done"
