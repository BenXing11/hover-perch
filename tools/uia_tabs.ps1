Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$p = Get-Process orca-slicer | Where-Object { $_.MainWindowTitle } | Select-Object -First 1
$root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
$all = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants,
                     [System.Windows.Automation.Condition]::TrueCondition)
"descendants: $($all.Count)"
foreach ($e in $all) {
  $n = $e.Current.Name
  if ($n -in @('Prepare','Preview','Device','Project','Slice plate','Strength','Support','Infill')) {
    $r = $e.Current.BoundingRectangle
    $pats = @()
    try { $pats += $e.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName } } catch {}
    "{0,-14} type={1,-22} rect={2},{3} {4}x{5} pats=[{6}]" -f $n, $e.Current.ControlType.ProgrammaticName, [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height, ($pats -join ',')
  }
}
