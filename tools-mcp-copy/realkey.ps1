# Tecla fisica (scancode) para a janela do jogo: realkey.ps1 -TargetPid N -Vk 0x46 (F)
param([int]$TargetPid,[int]$Vk=0x46,[int]$HoldMs=120)
Add-Type @'
using System;using System.Runtime.InteropServices;
public static class RK{[DllImport("user32.dll")]public static extern void keybd_event(byte v,byte s,uint f,UIntPtr e);[DllImport("user32.dll")]public static extern uint MapVirtualKey(uint c,uint t);[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);[DllImport("user32.dll")]public static extern bool AttachThreadInput(uint a,uint b,bool f);[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("kernel32.dll")]public static extern uint GetCurrentThreadId();
public static void Fg(IntPtr h){uint p;uint ft=GetWindowThreadProcessId(GetForegroundWindow(),out p);uint me=GetCurrentThreadId();AttachThreadInput(me,ft,true);SetForegroundWindow(h);AttachThreadInput(me,ft,false);}
public static void Key(byte v,int ms){byte s=(byte)MapVirtualKey(v,0);keybd_event(v,s,0,UIntPtr.Zero);System.Threading.Thread.Sleep(ms);keybd_event(v,s,2,UIntPtr.Zero);}}
'@
$h=(Get-Process -Id $TargetPid).MainWindowHandle;[RK]::Fg($h);Start-Sleep -Milliseconds 700;[RK]::Key([byte]$Vk,$HoldMs);'ok'
