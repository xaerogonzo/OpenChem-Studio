# Starts the frozen app in the sandbox with a clean, known environment and records what it started.
# Usage (sourced after input.ps1): Start-OpenChem [-ChromiumFlags '--disable-gpu']
# File data and the log go to C:\out\data (OPENCHEM_DATA_ROOT). QSettings is NOT redirected by that: on
# Windows it is the guest's registry, which the disposable guest isolates.
function Start-OpenChem([string]$ChromiumFlags = '', [int]$WaitSeconds = 90) {
	# nothing inherited from the host's in-process driver or test runs
	foreach ($v in 'OPENCHEM_DRIVE', 'OPENCHEM_DRIVE_REPORT', 'QT_QPA_PLATFORM', 'QTWEBENGINE_CHROMIUM_FLAGS') { Remove-Item "Env:$v" -ErrorAction SilentlyContinue }
	if ($ChromiumFlags) { $env:QTWEBENGINE_CHROMIUM_FLAGS = $ChromiumFlags }
	$env:OPENCHEM_DATA_ROOT = 'C:\out\data'
	$p = Start-Process 'C:\app\OpenChemStudio.exe' -PassThru
	Set-Content C:\out\app.pid $p.Id
	$until = (Get-Date).AddSeconds($WaitSeconds)
	while ((Get-Date) -lt $until) {
		$p.Refresh()
		if ($p.HasExited) { return [pscustomobject]@{ started = $false; reason = "exited with code $($p.ExitCode) before a window appeared" } }
		if ($p.MainWindowHandle -ne [IntPtr]::Zero -and $p.MainWindowTitle) {
			Focus-App | Out-Null
			Start-Sleep 3  # let docks and web views settle; a photo taken earlier is of a half-built window
			return [pscustomobject]@{ started = $true; pid = $p.Id; title = $p.MainWindowTitle; screen = (Get-ScreenSize); dpi = (Get-Dpi); flags = $ChromiumFlags }
		}
		Start-Sleep -Milliseconds 500
	}
	[pscustomobject]@{ started = $false; reason = "no main window after $WaitSeconds s" }
}
