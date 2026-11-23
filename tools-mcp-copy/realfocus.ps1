# Foco real: ativa a janela de outro processo (SetForegroundWindow) e depois volta (equivale a Alt-Tab ida e volta). Uso: realfocus.ps1 -FromPid A -ToPid B -Hold 3
param([int]$FromPid,[int]$ToPid,[int]$Hold=3)
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class FG{[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("user32.dll")]public static extern bool AttachThreadInput(uint a,uint b,bool f);[DllImport("kernel32.dll")]public static extern uint GetCurrentThreadId();
public static void Go(IntPtr h){IntPtr f=GetForegroundWindow();uint p;uint ft=GetWindowThreadProcessId(f,out p);uint me=GetCurrentThreadId();AttachThreadInput(me,ft,true);ShowWindow(h,4);SetForegroundWindow(h);AttachThreadInput(me,ft,false);}
public static uint Fg(){uint p;GetWindowThreadProcessId(GetForegroundWindow(),out p);return p;}}
'@
$a=(Get-Process -Id $FromPid).MainWindowHandle;$b=(Get-Process -Id $ToPid).MainWindowHandle
[FG]::Go($b);Start-Sleep 1;$f1=[FG]::Fg();Start-Sleep $Hold;[FG]::Go($a);Start-Sleep 1;$f2=[FG]::Fg()
@{awayFg=$f1;backFg=$f2;toPid=$ToPid;fromPid=$FromPid}|ConvertTo-Json -Compress
