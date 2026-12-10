@echo off
cd /d "%~dp0"
set USE_SQLITE=1
set ASPNETCORE_URLS=http://localhost:5080
echo Starting SaigonBite on http://localhost:5080 (SQLite mode)...
start "" http://localhost:5080
dotnet run --project src/SaigonBite.Web --no-build
if errorlevel 1 (
    dotnet run --project src/SaigonBite.Web
)
pause
