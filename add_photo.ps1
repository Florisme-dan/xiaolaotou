# 一键添加相册照片（薄封装，实际逻辑在 add_photo.py）
#
# 用法（在本目录打开 PowerShell）：
#   .\add_photo.ps1 "D:\照片\1.jpg" -Caption "西山黄昏"
#   .\add_photo.ps1 a.jpg b.png -Date 2026-12-06 -Caption "周末" -Push
#
# -Push：登记后自动提交并推送到 main，走 Actions 自动上线；不加则只登记到本地。
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string[]]$Image,
    [string]$Date = "",
    [string]$Caption = "",
    [switch]$Push
)

$Root = $PSScriptRoot
if (-not $Root) { $Root = (Get-Location).Path }

$argList = @((Join-Path $Root 'add_photo.py')) + $Image
if ($Date)    { $argList += '--date';    $argList += $Date }
if ($Caption) { $argList += '--caption'; $argList += $Caption }
if ($Push)    { $argList += '--push' }

& python @argList
