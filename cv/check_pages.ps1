# Convert every CV in a folder to PDF with Word and report the page count (must be 1).
# Word can't open very long paths, so pass a short folder (e.g. $env:USERPROFILE\cvcheck).
param([string]$dir = (Join-Path $PSScriptRoot "cvs"))
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    Get-ChildItem $dir -Filter *.docx | ForEach-Object {
        $doc = $word.Documents.Open($_.FullName, $false, $true)
        $pages = $doc.ComputeStatistics(2)  # wdStatisticPages
        $pdf = [IO.Path]::ChangeExtension($_.FullName, ".pdf")
        $doc.SaveAs([ref]$pdf, [ref]17)     # wdFormatPDF
        $doc.Close($false)
        "{0}`t{1} page(s)" -f $_.Name, $pages
    }
} finally {
    $word.Quit()
}
