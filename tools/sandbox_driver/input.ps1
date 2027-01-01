# Real mouse and keyboard input plus UI Automation lookup, for use INSIDE the sandbox only.
# Everything that acts goes through SendInput, so Windows delivers it as it would a person's. UI Automation
# only FINDS where things are; it never invokes a control (no InvokePattern), or the test would prove nothing.
# Each step runs in its own process (agent.ps1 uses a job), so state that must last lives in C:\out.
Add-Type -AssemblyName System.Windows.Forms, System.Drawing, UIAutomationClient, UIAutomationTypes
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class RealInput {
  [StructLayout(LayoutKind.Sequential)] struct MOUSE { public int dx, dy, data; public uint flags, time; public IntPtr extra; }
  [StructLayout(LayoutKind.Sequential)] struct KEY { public ushort vk, scan; public uint flags, time; public IntPtr extra; }
  [StructLayout(LayoutKind.Explicit)] struct UNION { [FieldOffset(0)] public MOUSE mouse; [FieldOffset(0)] public KEY key; }
  [StructLayout(LayoutKind.Sequential)] struct INPUT { public uint type; public UNION u; }
  [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] i, int size);
  [DllImport("user32.dll")] static extern uint MapVirtualKey(uint code, uint type);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
  static uint Send(INPUT[] items) { return SendInput((uint)items.Length, items, Marshal.SizeOf(typeof(INPUT))); }
  public static void Mouse(uint flags, int dx, int dy, int data) {
    INPUT i = new INPUT(); i.type = 0; i.u.mouse.flags = flags; i.u.mouse.dx = dx; i.u.mouse.dy = dy; i.u.mouse.data = data;
    if (Send(new INPUT[] { i }) != 1) throw new Exception("the mouse input was refused (error " + Marshal.GetLastWin32Error() + ")");
  }
  public static void Key(ushort vk, bool up, bool extended) {
    INPUT i = new INPUT(); i.type = 1; i.u.key.vk = vk; i.u.key.scan = (ushort)MapVirtualKey(vk, 0);
    i.u.key.flags = (up ? 2u : 0u) | (extended ? 1u : 0u);
    if (Send(new INPUT[] { i }) != 1) throw new Exception("the key was refused (error " + Marshal.GetLastWin32Error() + ")");
  }
  // One UTF-16 unit typed as text (not as a key), so any character arrives as itself
  public static void Unit(char c) {
    INPUT d = new INPUT(); d.type = 1; d.u.key.scan = c; d.u.key.flags = 4;
    INPUT u = new INPUT(); u.type = 1; u.u.key.scan = c; u.u.key.flags = 4 | 2;
    if (Send(new INPUT[] { d, u }) != 2) throw new Exception("the text input was refused");
  }
  // Does the window answer a message within `ms`? A hung UI thread does not.
  public static bool Responds(IntPtr h, uint ms) { IntPtr r; return SendMessageTimeout(h, 0, IntPtr.Zero, IntPtr.Zero, 2 /*SMTO_ABORTIFHUNG*/, ms, out r) != IntPtr.Zero; }
}
'@
[RealInput]::SetProcessDPIAware() | Out-Null

function Get-ScreenSize { $b = [Windows.Forms.Screen]::PrimaryScreen.Bounds; "$($b.Width)x$($b.Height)" }
function Get-Dpi { $d = 0; try { $d = [RealInput]::GetDpiForWindow([RealInput]::GetForegroundWindow()) } catch {}; if ($d) { "$d" } else { 'unknown' } }

function Move-Mouse([int]$x, [int]$y) {
	$b = [Windows.Forms.Screen]::PrimaryScreen.Bounds
	[RealInput]::Mouse(0x8001, [int][Math]::Ceiling($x * 65535 / ($b.Width - 1)), [int][Math]::Ceiling($y * 65535 / ($b.Height - 1)), 0)
}
function Send-Button([string]$button, [switch]$Up) {
	$flag = @{ left = 2; right = 8; middle = 32 }[$button]
	if ($Up) { $flag *= 2 }
	[RealInput]::Mouse($flag, 0, 0, 0)
}
# Click always releases the button, even when something throws in between
function Click([int]$x, [int]$y, [string]$button = 'left') {
	Move-Mouse $x $y; Start-Sleep -Milliseconds 80
	Send-Button $button
	try { Start-Sleep -Milliseconds 60 } finally { Send-Button $button -Up }
	Start-Sleep -Milliseconds 200
}
function Double-Click([int]$x, [int]$y) { Click $x $y; Click $x $y }
function Right-Click([int]$x, [int]$y) { Click $x $y 'right' }
function Drag([int]$x, [int]$y, [int]$x2, [int]$y2, [string]$button = 'left') {
	Move-Mouse $x $y; Start-Sleep -Milliseconds 150
	Send-Button $button
	try {
		Start-Sleep -Milliseconds 200
		foreach ($i in 1..25) { Move-Mouse ($x + ($x2 - $x) * $i / 25) ($y + ($y2 - $y) * $i / 25); Start-Sleep -Milliseconds 25 }
		Start-Sleep -Milliseconds 300
	} finally { Send-Button $button -Up; Start-Sleep -Milliseconds 200 }
}

function Get-Vk([string]$key) { [uint16][Windows.Forms.Keys]$key }
function Press([string]$key, [int]$hold = 80) {
	$vk = Get-Vk $key; $ext = $vk -ge 33 -and $vk -le 46
	[RealInput]::Key($vk, $false, $ext)
	try { Start-Sleep -Milliseconds $hold } finally { [RealInput]::Key($vk, $true, $ext) }
	Start-Sleep -Milliseconds 150
}
# Chord 'ControlKey','ShiftKey','K' : all down in order, all up in reverse, even on an error
function Chord([string[]]$keys) {
	$down = @()
	try { foreach ($k in $keys) { $vk = Get-Vk $k; [RealInput]::Key($vk, $false, ($vk -ge 33 -and $vk -le 46)); $down += $vk; Start-Sleep -Milliseconds 40 } ; Start-Sleep -Milliseconds 80 }
	finally { [array]::Reverse($down); foreach ($vk in $down) { [RealInput]::Key($vk, $true, ($vk -ge 33 -and $vk -le 46)) }; Start-Sleep -Milliseconds 200 }
}
function Type-Text([string]$text) { foreach ($c in $text.ToCharArray()) { [RealInput]::Unit($c); Start-Sleep -Milliseconds 15 } }
# The guest's OWN clipboard (clipboard redirection to the host is off); paste with Chord ControlKey,V
function Set-GuestClipboard([string]$text) { cmd.exe /c "echo|set /p=$text| clip" | Out-Null }   # the job is not STA, so Set-Clipboard throws; clip.exe has no such need

function Shot([string]$name) {
	$b = [Windows.Forms.Screen]::PrimaryScreen.Bounds
	$picture = New-Object Drawing.Bitmap $b.Width, $b.Height
	$g = [Drawing.Graphics]::FromImage($picture)
	$g.CopyFromScreen($b.Location, [Drawing.Point]::Empty, $b.Size)
	$picture.Save("C:\out\$name.png"); $g.Dispose(); $picture.Dispose()
	"C:\out\$name.png"
}

# ---- application state (the PID is kept in C:\out\app.pid by guest\Start-App.ps1) ----
function Get-AppProcess { $f = 'C:\out\app.pid'; if (Test-Path $f) { Get-Process -Id ([int](Get-Content $f)) -ErrorAction SilentlyContinue } }
function Test-Foreground { $p = Get-AppProcess; if (-not $p) { return $false }; $pid2 = 0; [RealInput]::GetWindowThreadProcessId([RealInput]::GetForegroundWindow(), [ref]$pid2) | Out-Null; $pid2 -eq $p.Id }

# ---- UI Automation: find, never invoke ----
# Returns every visible element of the app's process matching the filters. The caller decides what
# to do with 0 (not found), 1 (click it) or several (AMBIGUOUS: do not guess).
function Find-Ui([string]$Name = $null, [string]$Type = $null, $Root = $null, [switch]$Exact, [int]$Max = 400) {
	$p = Get-AppProcess
	if (-not $p) { throw 'the application is not running' }
	$cond = New-Object Windows.Automation.PropertyCondition ([Windows.Automation.AutomationElement]::ProcessIdProperty), $p.Id
	$scope = if ($Root) { $Root } else { [Windows.Automation.AutomationElement]::RootElement }
	$all = $scope.FindAll([Windows.Automation.TreeScope]::Descendants, $cond)
	$found = @()
	foreach ($e in $all) {
		if ($found.Count -ge $Max) { break }
		$c = $e.Current
		if ($c.IsOffscreen) { continue }
		$r = $c.BoundingRectangle
		if ($r.IsEmpty -or $r.Width -lt 1 -or $r.Height -lt 1) { continue }
		if ($Type -and $c.ControlType.ProgrammaticName -ne "ControlType.$Type") { continue }
		if ($Name) {
			# label_of() in the app drops a trailing ellipsis that the menu itself shows ("Open Project..."), so an
			# exact match ignores a trailing "..." or the ellipsis character on both sides
			$clean = ($c.Name -replace '&', '')
			if ($Exact) { if (($clean -replace '(\.\.\.|\u2026)$', '') -ne ($Name -replace '(\.\.\.|\u2026)$', '')) { continue } } elseif ($clean -notlike "*$Name*") { continue }
		}
		$found += [pscustomobject]@{ Name = $c.Name; Type = $c.ControlType.ProgrammaticName -replace 'ControlType\.', ''; Enabled = $c.IsEnabled
			X = [int]($r.X + $r.Width / 2); Y = [int]($r.Y + $r.Height / 2); W = [int]$r.Width; H = [int]$r.Height; Element = $e }
	}
	$found
}
# Centre of the element's clickable point when it exposes one, else the middle of its rectangle
function Get-ClickPoint($hit) {
	try { $pt = $hit.Element.GetClickablePoint(); return @([int]$pt.X, [int]$pt.Y) } catch { return @($hit.X, $hit.Y) }
}
# Click an element found by Find-Ui, refusing to guess. Returns a result object, never throws for a bad target.
function Click-Ui([string]$Name, [string]$Type = $null) {
	$hits = @(Find-Ui -Name $Name -Type $Type -Exact)
	if ($hits.Count -eq 0) { return [pscustomobject]@{ result = 'not_found'; name = $Name } }
	if ($hits.Count -gt 1) { return [pscustomobject]@{ result = 'ambiguous'; name = $Name; count = $hits.Count } }
	if (-not $hits[0].Enabled) { return [pscustomobject]@{ result = 'disabled'; name = $Name } }
	if (-not (Test-Foreground)) { return [pscustomobject]@{ result = 'not_foreground'; name = $Name } }
	$pt = Get-ClickPoint $hits[0]
	Click $pt[0] $pt[1]
	[pscustomobject]@{ result = 'clicked'; name = $Name; x = $pt[0]; y = $pt[1] }
}

# Bring the app's main window to the front. SetForegroundWindow from a background process is often refused,
# so the fallback is what a person does: click the window's own title bar (harmless: it only activates).
function Focus-App {
	$p = Get-AppProcess
	if (-not $p) { return $false }
	$p.Refresh(); [RealInput]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
	Start-Sleep -Milliseconds 300
	if (Test-Foreground) { return $true }
	$el = [Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
	$r = $el.Current.BoundingRectangle
	Click ([int]($r.X + $r.Width / 2)) ([int]($r.Y + 14))
	Start-Sleep -Milliseconds 300
	Test-Foreground
}
