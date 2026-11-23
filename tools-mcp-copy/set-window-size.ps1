# Redimensiona a ÁREA CLIENTE da janela do jogo de um PID de teste (sem foco, sem input). Uso: set-window-size.ps1 -ProcessId <pid> -Width 1280 -Height 720
param([Parameter(Mandatory=$true)][int]$ProcessId, [Parameter(Mandatory=$true)][int]$Width, [Parameter(Mandatory=$true)][int]$Height, [int]$X = -1240, [int]$Y = 40)
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public static class WinSize {
    public delegate bool EnumProc(IntPtr h, IntPtr l);
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc p, IntPtr l);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] static extern bool GetClientRect(IntPtr h, out RECT r);
    [DllImport("user32.dll")] static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
    [StructLayout(LayoutKind.Sequential)] public struct WPL { public int length, flags, showCmd; public int px, py, mx, my; public RECT rcNormal; }
    [DllImport("user32.dll")] static extern bool GetWindowPlacement(IntPtr h, ref WPL w);
    [DllImport("user32.dll")] static extern bool SetWindowPlacement(IntPtr h, ref WPL w);
    // restaura uma janela minimizada JA na posicao pedida (monitor secundario), sem ativar
    public static void RestoreAt(IntPtr h, int x, int y) {
        if (!IsIconic(h)) return;
        WPL w = new WPL(); w.length = System.Runtime.InteropServices.Marshal.SizeOf(typeof(WPL));
        GetWindowPlacement(h, ref w);
        w.rcNormal.L = x; w.rcNormal.T = y; w.rcNormal.R = x + 800; w.rcNormal.B = y + 600; w.showCmd = 4; // SW_SHOWNOACTIVATE
        SetWindowPlacement(h, ref w);
    }
    public static IntPtr Find(uint pid) {
        IntPtr best = IntPtr.Zero; long bestArea = 0;
        EnumWindows((h, l) => {
            uint p; GetWindowThreadProcessId(h, out p);
            if (p != pid || !IsWindowVisible(h)) return true;
            var sb = new StringBuilder(256); GetClassName(h, sb, 256);
            if (sb.ToString() == "ConsoleWindowClass" || sb.ToString().StartsWith("CASCADIA")) return true;
            if (sb.ToString() == "N64GAME") { best = h; bestArea = long.MaxValue; return true; } // janela do jogo (mesmo minimizada)
            if (bestArea == long.MaxValue) return true;
            RECT r; GetClientRect(h, out r); long a = (long)(r.R - r.L) * (r.B - r.T);
            if (a > bestArea) { bestArea = a; best = h; }
            return true;
        }, IntPtr.Zero);
        return best;
    }
    public static string Resize(IntPtr h, int cw, int ch) {
        if (IsIconic(h)) { ShowWindow(h, 4); }
        else ShowWindow(h, 9); // SW_RESTORE (sai de maximizado)
        RECT w, c; GetWindowRect(h, out w); GetClientRect(h, out c);
        int dx = (w.R - w.L) - (c.R - c.L), dy = (w.B - w.T) - (c.B - c.T);
        SetWindowPos(h, IntPtr.Zero, w.L, w.T, cw + dx, ch + dy, 0x0004 | 0x0010); // NOZORDER | NOACTIVATE
        GetClientRect(h, out c);
        return (c.R - c.L) + "x" + (c.B - c.T);
    }
}
'@
$h = [WinSize]::Find([uint32]$ProcessId)
if ($h -eq [IntPtr]::Zero) { Write-Output (@{ ok = $false; error = 'game window not found' } | ConvertTo-Json -Compress); exit 1 }
[WinSize]::RestoreAt($h, $X, $Y)
$size = [WinSize]::Resize($h, $Width, $Height)
Write-Output (@{ ok = $true; requested = "${Width}x${Height}"; client = $size } | ConvertTo-Json -Compress)
