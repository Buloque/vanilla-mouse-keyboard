# F11 fisico: traz a janela ao primeiro plano e envia a tecla via keybd_event; reporta o retangulo da janela antes/depois.
param([int]$TargetPid)
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class K{[DllImport("user32.dll")]public static extern void keybd_event(byte v,byte s,uint f,UIntPtr e);[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool AttachThreadInput(uint a,uint b,bool f);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("kernel32.dll")]public static extern uint GetCurrentThreadId();
[DllImport("user32.dll")]public static extern uint MapVirtualKey(uint c,uint t);public static uint FgPid(){uint p;GetWindowThreadProcessId(GetForegroundWindow(),out p);return p;}public struct R{public int l,t,r,b;}
public static string Rc(IntPtr h){R x;GetWindowRect(h,out x);return x.l+","+x.t+" "+(x.r-x.l)+"x"+(x.b-x.t);}
public static void Fg(IntPtr h){uint p;uint ft=GetWindowThreadProcessId(GetForegroundWindow(),out p);uint me=GetCurrentThreadId();AttachThreadInput(me,ft,true);SetForegroundWindow(h);AttachThreadInput(me,ft,false);}
public static void Key(byte v){keybd_event(v,(byte)MapVirtualKey(v,0),0,UIntPtr.Zero);System.Threading.Thread.Sleep(80);keybd_event(v,(byte)MapVirtualKey(v,0),2,UIntPtr.Zero);}}
'@
$h=(Get-Process -Id $TargetPid).MainWindowHandle;[K]::Fg($h);Start-Sleep 1;$a=[K]::Rc($h)
[K]::Key(0x7A);Start-Sleep 3;$b=[K]::Rc($h);[K]::Key(0x7A);Start-Sleep 3;$c=[K]::Rc($h)
@{fg=[K]::FgPid();before=$a;afterF11=$b;afterF11Again=$c}|ConvertTo-Json -Compress
