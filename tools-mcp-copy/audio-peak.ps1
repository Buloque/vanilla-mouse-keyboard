# Mede o pico de audio (0..1) da sessao de audio de um processo (WASAPI, IAudioMeterInformation).
# Uso: audio-peak.ps1 -ProcessId N -Seconds 3   -> imprime JSON {pid, found, max, samples}
# O pico da sessao e medido ANTES do volume mestre do Windows, entao funciona com o PC no mudo; ja o volume do
# proprio jogo (gSettings.Volume.Master) afeta o valor. Sem dependencias externas (COM interop proprio).
param([int]$ProcessId, [double]$Seconds = 3, [int]$IntervalMs = 40)
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class AudioPeak {
  [ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDeviceEnumeratorCls {}
  [ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IMMDeviceEnumerator { int EnumAudioEndpoints(int f, int m, out IntPtr d); int GetDefaultAudioEndpoint(int flow, int role, out IMMDevice dev); }
  [ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IMMDevice { int Activate(ref Guid iid, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o); }
  [ComImport, Guid("77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IAudioSessionManager2 { int a(); int b(); int GetSessionEnumerator(out IAudioSessionEnumerator e); }
  [ComImport, Guid("E2F5BB11-0570-40CA-ACDD-3AA01277DEE8"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IAudioSessionEnumerator { int GetCount(out int n); int GetSession(int i, out IAudioSessionControl2 s); }
  [ComImport, Guid("bfb7ff88-7239-4fc9-8fa2-07c950be9c6d"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IAudioSessionControl2 { int a(); int b(); int c(); int d(); int e(); int f(); int g(); int h(); int i(); int j(); int k(); int GetProcessId(out uint pid); }
  [ComImport, Guid("C02216F6-8C67-4B5B-9D00-D008E73E0064"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  interface IAudioMeterInformation { int GetPeakValue(out float peak); }
  public static string Pids() { var l=new System.Text.StringBuilder(); var en=(IMMDeviceEnumerator)new MMDeviceEnumeratorCls(); IMMDevice dev; en.GetDefaultAudioEndpoint(0,1,out dev); Guid iid=typeof(IAudioSessionManager2).GUID; object o; dev.Activate(ref iid,23,IntPtr.Zero,out o); var mgr=(IAudioSessionManager2)o; IAudioSessionEnumerator se; mgr.GetSessionEnumerator(out se); int n; se.GetCount(out n); for(int i=0;i<n;i++){IAudioSessionControl2 c; se.GetSession(i,out c); uint p; c.GetProcessId(out p); l.Append(p+",");} return l.ToString(); }
  public static float Peak(uint pid, out bool found) {
    found = false; float best = 0;
    var en = (IMMDeviceEnumerator)new MMDeviceEnumeratorCls();
    IMMDevice dev; en.GetDefaultAudioEndpoint(0, 1, out dev);
    Guid iid = typeof(IAudioSessionManager2).GUID; object o; dev.Activate(ref iid, 23, IntPtr.Zero, out o);
    var mgr = (IAudioSessionManager2)o; IAudioSessionEnumerator se; mgr.GetSessionEnumerator(out se);
    int n; se.GetCount(out n);
    for (int i = 0; i < n; i++) {
      IAudioSessionControl2 c; se.GetSession(i, out c); uint p; c.GetProcessId(out p);
      if (p != pid) continue; found = true;
      float v; ((IAudioMeterInformation)c).GetPeakValue(out v); if (v > best) best = v;
    }
    return best;
  }
}
'@
$max = 0.0; $n = 0; $everFound = $false; $series = New-Object System.Collections.ArrayList
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  $f = $false; $v = [AudioPeak]::Peak([uint32]$ProcessId, [ref]$f)
  if ($f) { $everFound = $true }; if ($v -gt $max) { $max = $v }; $n++
  [void]$series.Add(@([int64]([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() % 1000000000), [math]::Round($v, 4)))
  Start-Sleep -Milliseconds $IntervalMs
}
@{ pid = $ProcessId; sessions = [AudioPeak]::Pids(); found = $everFound; max = [math]::Round($max, 4); samples = $n; series = $series } | ConvertTo-Json -Compress
