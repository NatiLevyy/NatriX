$base = "g:\Projects\NatriX\logos"
$concepts = @("concept-1-digital-matrix", "concept-2-neural-network", "concept-3-code-stream", "concept-4-hexagonal-core")
$layouts = @("horizontal", "vertical", "square", "icon-only", "text-only")
foreach ($c in $concepts) {
    foreach ($l in $layouts) {
        $path = Join-Path $base (Join-Path $c $l)
        New-Item -ItemType Directory -Path $path -Force | Out-Null
    }
}
New-Item -ItemType Directory -Path (Join-Path $base "color-variations") -Force | Out-Null
Write-Host "Directory structure created"
