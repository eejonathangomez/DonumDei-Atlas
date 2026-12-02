Import-Module Storage -ErrorAction SilentlyContinue
$outIso = Join-Path $PSScriptRoot 'DORY-C34-C2-COMPANION.iso'
$src = Join-Path $PSScriptRoot 'payload'
Get-DiskImage -ImagePath $outIso -ErrorAction SilentlyContinue | Dismount-DiskImage -ErrorAction SilentlyContinue | Out-Null
$m = Mount-DiskImage -ImagePath $outIso -PassThru
try {
  Start-Sleep -Milliseconds 1000
  $vol = @($m | Get-Volume)[0]
  Write-Output "label=$($vol.FileSystemLabel) letter=$($vol.DriveLetter)"
  Get-ChildItem "$($vol.DriveLetter):\" | ForEach-Object {
    $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLower()
    Write-Output "HASH $($_.Name) $h len=$($_.Length)"
  }
}
finally {
  Dismount-DiskImage -ImagePath $outIso | Out-Null
}
Write-Output "ISO $((Get-FileHash $outIso -Algorithm SHA256).Hash.ToLower()) len=$((Get-Item $outIso).Length)"
