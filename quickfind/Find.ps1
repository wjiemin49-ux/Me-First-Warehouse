#requires -Version 7.0
param([Parameter(Mandatory)][string]$Root,[Parameter(Mandatory)][string]$Query)
$ErrorActionPreference='Stop'
if ([string]::IsNullOrWhiteSpace($Query)) {throw 'Enter a search term'}
$base=Get-Item -LiteralPath $Root
if (!$base.PSIsContainer -or $base.PSProvider.Name -ne 'FileSystem'){throw 'Expected a directory'}
$terms=$Query.Trim() -split '\s+'
Get-ChildItem -LiteralPath $base.FullName -File -Recurse | ForEach-Object {
    $relative=[IO.Path]::GetRelativePath($base.FullName,$_.FullName)
    $match=$true
    foreach($term in $terms){
        if(!$relative.Contains($term,[StringComparison]::OrdinalIgnoreCase)){
            $match=$false
            break
        }
    }
    if($match){$relative}
}
