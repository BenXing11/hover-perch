Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms

$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition(
    [System.Windows.Automation.AutomationElement]::ProcessIdProperty, 7804)
$win = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if (-not $win) { throw "OrcaSlicer window not found" }

function Find-All {
    return $win.FindAll([System.Windows.Automation.TreeScope]::Descendants,
        [System.Windows.Automation.Condition]::TrueCondition)
}

# focus + fill the search box
$all = Find-All
$edit = $null
foreach ($e in $all) {
    if ($e.Current.ControlType.ProgrammaticName -eq 'ControlType.Edit' -and -not $e.Current.IsOffscreen) {
        $edit = $e; break
    }
}
if (-not $edit) { throw "search edit not found" }
Write-Output "edit rect: $($edit.Current.BoundingRectangle)"

try {
    $vp = $edit.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern)
    $vp.SetValue("P1S")
    Write-Output "value pattern: set"
} catch {
    Write-Output "value pattern failed: $($_.Exception.Message); using keys"
}

Start-Sleep -Milliseconds 1500
$all = Find-All
Write-Output "--- after filter (P1S elements) ---"
foreach ($e in $all) {
    $nm = $e.Current.Name
    $ct = $e.Current.ControlType.ProgrammaticName
    if ($nm -and ($nm -like '*P1S*' -or $ct -eq 'ControlType.Button')) {
        $r = $e.Current.BoundingRectangle
        Write-Output ("{0}`t{1}`toff={2}`t[{3},{4},{5}x{6}]" -f $ct, $nm, $e.Current.IsOffscreen, [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height)
    }
}
