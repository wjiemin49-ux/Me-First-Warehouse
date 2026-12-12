$ErrorActionPreference='Stop'
$find=Join-Path $PSScriptRoot Find.ps1
$root=Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
$dir=[IO.Directory]::CreateDirectory("$root/Field Notes")
$file=Join-Path $dir.FullName 'plot[2].txt'
try {
    [IO.File]::WriteAllText($file,'')
    $hits=@(& $find $root ' [2]   FIELD ')
    if($hits.Count -ne 1 -or $hits[0] -ne [IO.Path]::GetRelativePath($root,$file)){throw 'literal match'}
    if(@(& $find $root 'field missing').Count){throw 'AND'}
    if(@(& $find $root '.*').Count){throw 'regex'}
    $rejected=$false
    try {& $find $root '   '} catch {$rejected=$_.Exception.Message -eq 'Enter a search term'}
    if(!$rejected){throw 'blank'}
    '4 tests passed'
} finally {
    [IO.File]::Delete($file)
    $dir.Delete()
    [IO.Directory]::Delete($root)
}
