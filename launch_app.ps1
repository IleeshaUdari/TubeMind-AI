$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Error "Virtual environment python not found at $Python"
    exit 1
}

Write-Host "Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$ApiProc = Start-Process -FilePath $Python -ArgumentList "-m uvicorn fastapi_youtube_video_analyzer:app --host 127.0.0.1 --port 8000" -WorkingDirectory $Root -PassThru

try {
    Start-Sleep -Seconds 2
    Write-Host "Starting Streamlit frontend on http://localhost:8501 ..." -ForegroundColor Green
    & $Python -m streamlit run "streamlit_app.py" --server.port 8501
}
finally {
    if ($ApiProc -and -not $ApiProc.HasExited) {
        Write-Host "Stopping FastAPI backend..." -ForegroundColor Yellow
        Stop-Process -Id $ApiProc.Id -Force -ErrorAction SilentlyContinue
    }
}
