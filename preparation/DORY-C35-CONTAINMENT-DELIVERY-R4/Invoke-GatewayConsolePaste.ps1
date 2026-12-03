# Deliver text to DORY-Pilot-Gateway Hyper-V basic-session console via clipboard paste.
# Does NOT type passwords. Verifies target PID/title before send. Optional screenshot.
param(
  [Parameter(Mandatory = $true)][string]$Text,
  [string]$ScreenshotPath = '',
  [switch]$PressEnter
)

$ErrorActionPreference = 'Stop'

Add-Type @"
using System;
using System.Text;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
public class ConsolePaste {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr hWnd, EnumProc cb, IntPtr lp);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern int GetClassName(IntPtr hWnd, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetFocus(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern uint SendInput(uint nInputs, INPUT[] pInputs, int cbSize);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [StructLayout(LayoutKind.Sequential)] public struct INPUT {
    public uint type; public InputUnion U;
  }
  [StructLayout(LayoutKind.Explicit)] public struct InputUnion {
    [FieldOffset(0)] public KEYBDINPUT ki;
  }
  [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT {
    public ushort wVk; public ushort wScan; public uint dwFlags; public uint time; public IntPtr dwExtraInfo;
  }
  public const uint INPUT_KEYBOARD = 1;
  public const uint KEYEVENTF_KEYUP = 0x0002;
  public const ushort VK_CONTROL = 0x11;
  public const ushort VK_V = 0x56;
  public const ushort VK_RETURN = 0x0D;
  public static void ChordCtrlV() {
    INPUT[] inputs = new INPUT[4];
    inputs[0].type = INPUT_KEYBOARD; inputs[0].U.ki.wVk = VK_CONTROL;
    inputs[1].type = INPUT_KEYBOARD; inputs[1].U.ki.wVk = VK_V;
    inputs[2].type = INPUT_KEYBOARD; inputs[2].U.ki.wVk = VK_V; inputs[2].U.ki.dwFlags = KEYEVENTF_KEYUP;
    inputs[3].type = INPUT_KEYBOARD; inputs[3].U.ki.wVk = VK_CONTROL; inputs[3].U.ki.dwFlags = KEYEVENTF_KEYUP;
    if (SendInput(4, inputs, Marshal.SizeOf(typeof(INPUT))) != 4) throw new Exception("SendInput Ctrl+V failed");
  }
  public static void PressReturn() {
    INPUT[] inputs = new INPUT[2];
    inputs[0].type = INPUT_KEYBOARD; inputs[0].U.ki.wVk = VK_RETURN;
    inputs[1].type = INPUT_KEYBOARD; inputs[1].U.ki.wVk = VK_RETURN; inputs[1].U.ki.dwFlags = KEYEVENTF_KEYUP;
    if (SendInput(2, inputs, Marshal.SizeOf(typeof(INPUT))) != 2) throw new Exception("SendInput Enter failed");
  }
}
"@ -ReferencedAssemblies System.Drawing

$proc = Get-Process vmconnect -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowTitle -like 'DORY-Pilot-Gateway on localhost*' } |
  Sort-Object StartTime -Descending |
  Select-Object -First 1
if (-not $proc) { throw 'No DORY-Pilot-Gateway vmconnect process found' }

$targetPid = [uint32]$proc.Id
$top = [IntPtr]::Zero
$inputHwnd = [IntPtr]::Zero
$outputHwnd = [IntPtr]::Zero

[ConsolePaste]::EnumWindows({
  param($h, $lp)
  [uint32]$pidOut = 0
  [void][ConsolePaste]::GetWindowThreadProcessId($h, [ref]$pidOut)
  if ($pidOut -ne $targetPid -or -not [ConsolePaste]::IsWindowVisible($h)) { return $true }
  $title = New-Object System.Text.StringBuilder 512
  [void][ConsolePaste]::GetWindowText($h, $title, 512)
  if ($title.ToString() -notlike 'DORY-Pilot-Gateway on localhost*') { return $true }
  $script:top = $h
  [ConsolePaste]::EnumChildWindows($h, {
    param($ch, $cl)
    $cc = New-Object System.Text.StringBuilder 256
    [void][ConsolePaste]::GetClassName($ch, $cc, 256)
    $cls = $cc.ToString()
    if ($cls -eq 'IHWindowClass') { $script:inputHwnd = $ch }
    if ($cls -eq 'OPWindowClass') { $script:outputHwnd = $ch }
    return $true
  }, [IntPtr]::Zero) | Out-Null
  return $false
}, [IntPtr]::Zero) | Out-Null

if ($top -eq [IntPtr]::Zero) { throw 'Gateway vmconnect top window not found' }
if ($inputHwnd -eq [IntPtr]::Zero) { throw 'IHWindowClass input capture not found' }

# Clipboard
Set-Clipboard -Value $Text

# Focus dance: attach thread input, foreground top, focus input child
$fg = [ConsolePaste]::GetForegroundWindow()
[uint32]$fgPid = 0
$fgTid = [ConsolePaste]::GetWindowThreadProcessId($fg, [ref]$fgPid)
$curTid = [ConsolePaste]::GetCurrentThreadId()
[uint32]$topPid = 0
$topTid = [ConsolePaste]::GetWindowThreadProcessId($top, [ref]$topPid)
[void][ConsolePaste]::AttachThreadInput($curTid, $fgTid, $true)
[void][ConsolePaste]::AttachThreadInput($curTid, $topTid, $true)
[void][ConsolePaste]::ShowWindow($top, 9) # SW_RESTORE
[void][ConsolePaste]::BringWindowToTop($top)
[void][ConsolePaste]::SetForegroundWindow($top)
Start-Sleep -Milliseconds 200
[void][ConsolePaste]::SetFocus($inputHwnd)
Start-Sleep -Milliseconds 100

$fgAfter = [ConsolePaste]::GetForegroundWindow()
[uint32]$fgAfterPid = 0
[void][ConsolePaste]::GetWindowThreadProcessId($fgAfter, [ref]$fgAfterPid)

[ConsolePaste]::ChordCtrlV()
Start-Sleep -Milliseconds 150
if ($PressEnter) {
  [ConsolePaste]::PressReturn()
  Start-Sleep -Milliseconds 200
}

[void][ConsolePaste]::AttachThreadInput($curTid, $topTid, $false)
[void][ConsolePaste]::AttachThreadInput($curTid, $fgTid, $false)

$shot = ''
if ($ScreenshotPath) {
  $capture = if ($outputHwnd -ne [IntPtr]::Zero) { $outputHwnd } else { $top }
  $rect = New-Object ConsolePaste+RECT
  [void][ConsolePaste]::GetWindowRect($capture, [ref]$rect)
  $w = [Math]::Max(1, $rect.Right - $rect.Left)
  $h = [Math]::Max(1, $rect.Bottom - $rect.Top)
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $hdc = $g.GetHdc()
  [void][ConsolePaste]::PrintWindow($capture, $hdc, 2)
  $g.ReleaseHdc($hdc)
  $g.Dispose()
  $dir = Split-Path -Parent $ScreenshotPath
  if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
  $bmp.Save($ScreenshotPath, [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
  $shot = $ScreenshotPath
}

[pscustomobject]@{
  target_pid = $targetPid
  top_hwnd = ('{0:X}' -f $top.ToInt64())
  input_hwnd = ('{0:X}' -f $inputHwnd.ToInt64())
  foreground_pid_before_send = $fgAfterPid
  foreground_is_vmconnect = ($fgAfterPid -eq $targetPid)
  text_len = $Text.Length
  press_enter = [bool]$PressEnter
  screenshot = $shot
} | ConvertTo-Json -Compress
