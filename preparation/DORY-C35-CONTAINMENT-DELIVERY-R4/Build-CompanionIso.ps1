# Build DORY-C35-R4-CONTAINMENT-DELIVERY.iso (label DORYC35R4) via IMAPI2.
# Separately versioned from C35-R1/R2/R3. Does not mutate approved R2 / C34-C4 / priors.
$ErrorActionPreference = 'Stop'
$payload = Join-Path $PSScriptRoot 'payload'
$outIso = Join-Path $PSScriptRoot 'DORY-C35-R4-CONTAINMENT-DELIVERY.iso'
$stage = Join-Path $env:TEMP 'dory-c35-r4-iso-stage'
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null
Get-ChildItem $payload -File | ForEach-Object { Copy-Item $_.FullName (Join-Path $stage $_.Name) -Force }
if (Test-Path $outIso) { Remove-Item $outIso -Force }

Add-Type -TypeDefinition @"
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
public static class ComStreamToFileC35R4 {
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
$fsi.VolumeName = 'DORYC35R4'
$fsi.FileSystemsToCreate = 3
$fsi.FreeMediaBlocks = 0
$fsi.Root.AddTree($stage, $false)
$result = $fsi.CreateResultImage()
$total = [int64]$result.TotalBlocks * [int64]$result.BlockSize
[ComStreamToFileC35R4]::Write($result.ImageStream, $outIso, $total)
Remove-Item $stage -Recurse -Force
Write-Output "Wrote $outIso ($total bytes) sha256=$((Get-FileHash $outIso -Algorithm SHA256).Hash.ToLower())"
