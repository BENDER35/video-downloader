@echo off
rem Lanzador Windows para Search and list results (delega en el .ps1 de esta carpeta)
setlocal
powershell -ExecutionPolicy Bypass -File "%~dp0video-downloader.ps1" %*
exit /b %ERRORLEVEL%
