param([Parameter(Mandatory=$true)][string]$Source,[Parameter(Mandatory=$true)][string]$Destination)
$ErrorActionPreference='Stop'
$pptApp=$null
$pptDoc=$null
try {
    $pptApp=New-Object -ComObject PowerPoint.Application
    $pptDoc=$pptApp.Presentations.Open($Source,-1,0,0)
    $pptDoc.Export($Destination,'PNG',1280,720)
    Write-Output ('Slides rendered in PowerPoint: ' + $pptDoc.Slides.Count)
} finally {
    if ($null -ne $pptDoc) { $pptDoc.Close() }
    if ($null -ne $pptApp) { $pptApp.Quit() }
}
