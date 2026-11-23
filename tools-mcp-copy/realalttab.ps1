# Alt-Tab fisico (ida e volta) via keybd_event com scancodes; reporta processo em primeiro plano em cada passo.
param([int]$TargetPid)
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class A{[DllImport("user32.dll")]public static extern void keybd_event(byte v,byte s,uint f,UIntPtr e);[DllImport("user32.dll")]public static extern uint MapVirtualKey(uint c,uint t);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);[DllImport("user32.dll")]public static extern bool AttachThreadInput(uint a,uint b,bool f);[DllImport("kernel32.dll")]public static extern uint GetCurrentThreadId();
public static uint Fg(){uint p;GetWindowThreadProcessId(GetForegroundWindow(),out p);return p;}
public static void Focus(IntPtr h){uint p;uint ft=GetWindowThreadProcessId(GetForegroundWindow(),out p);uint me=GetCurrentThreadId();AttachThreadInput(me,ft,true);SetForegroundWindow(h);AttachThreadInput(me,ft,false);}
static void D(byte v){keybd_event(v,(byte)MapVirtualKey(v,0),0,UIntPtr.Zero);}static void U(byte v){keybd_event(v,(byte)MapVirtualKey(v,0),2,UIntPtr.Zero);}
public static void AltTab(){D(0x12);System.Threading.Thread.Sleep(100);D(0x09);System.Threading.Thread.Sleep(100);U(0x09);System.Threading.Thread.Sleep(400);U(0x12);}}
'@
$h=(Get-Process -Id $TargetPid).MainWindowHandle;[A]::Focus($h);Start-Sleep 1;$a=[A]::Fg()
[A]::AltTab();Start-Sleep 3;$b=[A]::Fg();[A]::AltTab();Start-Sleep 3;$c=[A]::Fg()
@{start=$a;afterAltTab=$b;afterBack=$c;target=$TargetPid}|ConvertTo-Json -Compress
