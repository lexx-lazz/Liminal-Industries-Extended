@echo off
REM ============================================================================
REM  Liminal Industries Extended launcher - the ONE way to run this project.
REM  Do not add start.bat / dev.bat / build.bat. New capabilities go here as
REM  subcommands.
REM
REM  Usage:  run.bat            -> build the CurseForge import zip (same as build)
REM          run.bat sync       -> copy the CurseForge instance into pack/
REM          run.bat build      -> zip pack/ into dist/
REM          run.bat safety     -> secret / .env hygiene audit
REM
REM  THIS FILE MUST KEEP CRLF LINE ENDINGS. cmd.exe mis-parses LF-only batch
REM  files: comments and parenthesised blocks merge, producing errors like
REM  "'M' is not recognized as an internal or external command". .gitattributes
REM  enforces it; any tool that rewrites this file must convert afterwards.
REM ============================================================================
setlocal enabledelayedexpansion
cd /d "%~dp0"

chcp 65001 >nul 2>nul
set "PYTHONIOENCODING=utf-8"

REM --- Load .env into THIS shell, safely --------------------------------------
REM Only ever calls the `set` builtin on parsed KEY/VALUE pairs, so a stray line
REM in .env can never be executed as a command. An already-exported variable is
REM never overwritten.
if exist ".env" (
    for /f "usebackq eol=# tokens=1,* delims==" %%K in (".env") do (
        if not "%%K"=="" if not defined %%K set "%%K=%%L"
    )
)

REM --- Resolve an interpreter (standard library only, no venv needed) ---------
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [ERROR] No Python interpreter found on PATH.
    echo         https://www.python.org/downloads/
    if "%~1"=="" pause
    exit /b 1
)

REM --- Subcommands ------------------------------------------------------------
if /i "%~1"=="sync" (
    !PY! tools\sync.py
    if errorlevel 1 goto :end_fail
    goto :end
)

if /i "%~1"=="safety" (
    !PY! tools\safety_check.py
    if errorlevel 1 goto :end_fail
    goto :end
)

if /i "%~1"=="build" goto :build
if "%~1"=="" goto :build
echo Unknown subcommand: %~1
echo Usage: run.bat [sync^|build^|safety]
goto :end_fail

:build
!PY! tools\build.py
if errorlevel 1 goto :end_fail
goto :end

:end_fail
echo.
if "%~1"=="" pause
endlocal
exit /b 1

:end
echo.
REM Only pause for the bare, double-clicked invocation.
if "%~1"=="" pause
endlocal
