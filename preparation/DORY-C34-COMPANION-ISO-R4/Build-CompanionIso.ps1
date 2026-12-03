# Build DORY-C34-C4-COMPANION.iso (label DORYC34C4) via IMAPI2 ISO9660+Joliet.
# Does not touch approved DORY-C34-R2.iso. Does not overwrite C1/C2/C3.
# Re-run Verify-CompanionIso.ps1 after build.
$ErrorActionPreference = 'Stop'
$payload = Join-Path $PSScriptRoot 'payload'
$outIso = Join-Path $PSScriptRoot 'DORY-C34-C4-COMPANION.iso'
$stage = Join-Path $env:TEMP 'dory-c34-c4-iso-stage'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null
foreach ($n in @('RUN.SH', 'WRAPPER.SHA256', 'stage.py', 'payload.zip')) {
  Copy-Item (Join-Path $payload $n) (Join-Path $stage $n) -Force
}
if (Test-Path $outIso) { Remove-Item $outIso -Force }

Add-Type -TypeDefinition @"
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
public static class ComStreamToFile {
  public static void Write(object comStreamObj, string path, long totalBytes) {
    IStream stream = (IStream)comStreamObj;
    using (FileStream fs = File.Create(path)) {
      byte[] buffer = new byte[1024 * 1024];
      long remaining = totalBytes;
      while (remaining > 0) {
        int toRead = (int)Math.Min(buffer.Length, remaining);
        IntPtr pcbRead = Marshal.AllocHGlobal(sizeof(int));
        try {
          stream.Read(buffer, toRead, pcbRead);
          int read = Marshal.ReadInt32(pcbRead);
          if (read <= 0) throw new IOException("IStream short read");
          fs.Write(buffer, 0, read);
          remaining -= read;
        } finally {
          Marshal.FreeHGlobal(pcbRead);
        }
      }
    }
  }
}
"@

$fsi = New-Object -ComObject IMAPI2FS.MsftFileSystemImage
$fsi.VolumeName = 'DORYC34C4'
$fsi.FileSystemsToCreate = 3
$fsi.FreeMediaBlocks = 0
$fsi.Root.AddTree($stage, $false)
$result = $fsi.CreateResultImage()
$total = [int64]$result.TotalBlocks * [int64]$result.BlockSize
[ComStreamToFile]::Write($result.ImageStream, $outIso, $total)
Remove-Item $stage -Recurse -Force
Write-Output "Wrote $outIso ($total bytes) sha256=$((Get-FileHash $outIso -Algorithm SHA256).Hash.ToLower())"
