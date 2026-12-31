param(
    [string]$RepoName = "t3-workflow-skill",
    [ValidateSet("public", "private")]
    [string]$Visibility = "public"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "未找到 git，请先安装 Git for Windows。"
}

if (-not (Test-Path ".git")) {
    git init -b main
}

git add README.md LICENSE .gitignore skills/
$status = git status --porcelain
if ($status) {
    git commit -m "feat: package T3 (TriBody-Agents) local workflow skill"
}

if (Get-Command gh -ErrorAction SilentlyContinue) {
    gh auth status
    $existingRemote = git remote get-url origin 2>$null
    if (-not $existingRemote) {
        gh repo create $RepoName "--$Visibility" --source=. --remote=origin --push
    } else {
        git push -u origin main
    }
    Write-Host "已推送到 GitHub 仓库：$RepoName" -ForegroundColor Green
} else {
    Write-Host "本地 Git 提交已完成，但未检测到 GitHub CLI (gh)。请先在 GitHub 新建仓库，然后运行：" -ForegroundColor Yellow
    Write-Host "  git remote add origin https://github.com/<你的用户名>/$RepoName.git"
    Write-Host "  git push -u origin main"
}
