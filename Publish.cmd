@echo off
setlocal
cd /d "%~dp0"
for /f "delims=" %%U in ('gh api user --jq .login') do if /i "%%U"=="TsumugiMirai" goto publish
echo Please check gh auth status and account.
goto end
:publish
if not exist .git (
 git init -b main || goto end
 git add .gitignore README.md ClaudeCode.cmd Install.cmd Restore.cmd Publish.cmd manage.py integration.py route.js test.js || goto end
 git commit -m "Add AsterRoute for Clash Verge Rev" || goto end
)
gh repo create TsumugiMirai/AsterRoute --private --source=. --remote=origin --push
:end
pause
