<#
.SYNOPSIS
  Copies the wiki pages in docs\wiki into the GitHub wiki of this repository.

.DESCRIPTION
  The pages in docs\wiki are the source of the wiki. They use ordinary relative links
  (Page-Name.md) and figure paths (..\..\figures\...) so they read well inside the repository.
  A GitHub wiki wants links without the .md ending and images inside the wiki repository.
  This script clones the wiki repository to a temporary folder, converts the pages,
  copies the figures to an images folder, commits, and pushes only if you pass -Push.

  Before the first run:
    1. GitHub wikis exist for public repositories on GitHub Free, and for private repositories
       only on paid plans. Make the repository public (or use a paid plan).
    2. Open the repository on GitHub, click the Wiki tab, click "Create the first page", type
       any text and save. GitHub creates the wiki repository only when the first page exists.
    3. Run this script from a normal PowerShell window (not the ISE).

.PARAMETER Push
  Push the commit to the wiki. Without it the script converts, commits locally and stops.

.PARAMETER Repo
  Owner and name of the main repository. Default: shoumyac/Viewpoint-Attrition

.PARAMETER WorkDir
  Folder for the temporary clone of the wiki. Default: a folder in your temp directory.

.EXAMPLE
  cd "C:\Users\shoum\Documents\ACL 2027\Viewpoint-Attrition"
  .\scripts\publish_wiki.ps1            # dry run, nothing is pushed
  .\scripts\publish_wiki.ps1 -Push      # publish
#>
param(
    [switch]$Push,
    [string]$Repo = 'shoumyac/Viewpoint-Attrition',
    [string]$WorkDir = ''
)

$ErrorActionPreference = 'Continue'

function Invoke-Git([string[]]$GitArgs) {
    & git @GitArgs
    if ($LASTEXITCODE -ne 0) {
        throw "git $($GitArgs -join ' ') failed with exit code $LASTEXITCODE"
    }
}

function Write-Utf8NoBom {
    param([string]$Path, [string]$Text)
    $enc = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Path, $Text, $enc)
}

try {
    $root = (Resolve-Path (Join-Path $PSScriptRoot '..') -ErrorAction Stop).Path
    $src = Join-Path $root 'docs\wiki'
    $fig = Join-Path $root 'figures'
    if (-not (Test-Path $src)) { throw "Cannot find $src. Run this script from the repository." }
    if (-not (Test-Path $fig)) { throw "Cannot find $fig." }
    if (-not $WorkDir) { $WorkDir = Join-Path ([System.IO.Path]::GetTempPath()) 'Viewpoint-Attrition.wiki' }
    $wikiUrl = "https://github.com/$Repo.wiki.git"

    Write-Host "Repository root : $root"
    Write-Host "Wiki remote     : $wikiUrl"
    Write-Host "Temporary clone : $WorkDir"

    if (Test-Path (Join-Path $WorkDir '.git')) {
        Write-Host 'Updating the existing clone...'
        Invoke-Git @('-C', $WorkDir, 'pull')
    }
    else {
        Write-Host 'Cloning the wiki...'
        Invoke-Git @('clone', $wikiUrl, $WorkDir)
    }

    # Remove the old pages (not .git) so that pages deleted from docs\wiki disappear from the wiki.
    Get-ChildItem -Path $WorkDir -Force | Where-Object { $_.Name -ne '.git' } |
        Remove-Item -Recurse -Force -ErrorAction Stop

    # Convert and copy the pages.
    $count = 0
    foreach ($file in Get-ChildItem -Path $src -Filter '*.md' -File) {
        $text = [System.IO.File]::ReadAllText($file.FullName, [System.Text.Encoding]::UTF8)
        # [text](Page-Name.md) and [text](Page-Name.md#section) -> [text](Page-Name) and [text](Page-Name#section)
        $text = [regex]::Replace($text, '\]\(([A-Za-z0-9_-]+)\.md(#[^)]*)?\)', ']($1$2)')
        # ![alt](../../figures/x.png) -> ![alt](images/x.png)
        $text = $text.Replace('](../../figures/', '](images/')
        Write-Utf8NoBom -Path (Join-Path $WorkDir $file.Name) -Text $text
        $count++
    }

    # Copy the figures.
    $imgDir = Join-Path $WorkDir 'images'
    New-Item -ItemType Directory -Path $imgDir -Force | Out-Null
    Copy-Item -Path (Join-Path $fig '*.png') -Destination $imgDir -Force -ErrorAction Stop

    Write-Host "Converted $count pages and copied the figures."

    Invoke-Git @('-C', $WorkDir, 'add', '-A')
    $changes = & git -C $WorkDir status --porcelain
    if ($LASTEXITCODE -ne 0) { throw 'git status failed' }
    if (-not $changes) {
        Write-Host 'The wiki is already up to date. Nothing to publish.'
        return
    }
    Write-Host 'Changes:'
    $changes | ForEach-Object { Write-Host "  $_" }

    Invoke-Git @('-C', $WorkDir, 'commit', '-m', 'Update wiki from docs/wiki')

    if ($Push) {
        Write-Host 'Pushing to the wiki...'
        Invoke-Git @('-C', $WorkDir, 'push')
        Write-Host "Done. Open https://github.com/$Repo/wiki"
    }
    else {
        Write-Host ''
        Write-Host 'Dry run: committed locally in the temporary clone, nothing pushed.'
        Write-Host 'Run again with -Push to publish.'
    }
}
catch {
    Write-Host ''
    Write-Host "Stopped: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'If the clone failed, the wiki may not exist yet. Check that the repository is public (or on a paid plan),'
    Write-Host 'and create the first wiki page in the browser, then run this script again.'
    exit 1
}
