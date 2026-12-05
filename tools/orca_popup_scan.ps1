Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$click = Join-Path $PSScriptRoot "click_at.ps1"
& $click -X 436 -Y 299 -Sleep 800 | Out-Null

$root = [System.Windows.Automation.AutomationElement]::RootElement
$kids = $root.FindAll([System.Windows.Automation.TreeScope]::Children,
    [System.Windows.Automation.Condition]::TrueCondition)
foreach ($w in $kids) {
    if ($w.Current.ProcessId -ne 7804) { continue }
    $r = $w.Current.BoundingRectangle
    Write-Output ("TOP '{0}' class={1} off={2} rect=[{3},{4},{5}x{6}]" -f $w.Current.Name, $w.Current.ClassName, $w.Current.IsOffscreen, [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height)
    $all = $w.FindAll([System.Windows.Automation.TreeScope]::Descendants,
        [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($e in $all) {
        $nm = $e.Current.Name
        if ($nm -match 'Select/Remove|Create printer|System presets|Generic Belt|Generic Klipper') {
            $er = $e.Current.BoundingRectangle
            Write-Output ("   {0} '{1}' rect=[{2},{3},{4}x{5}]" -f $e.Current.ControlType.ProgrammaticName, $nm, [int]$er.X, [int]$er.Y, [int]$er.Width, [int]$er.Height)
        }
    }
}
