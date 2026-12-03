$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $Root ".venv\Scripts\python.exe"

Write-Host "Starting TubeMind AI FastAPI Backend on http://127.0.0.1:8002 ..." -ForegroundColor Cyan
$backend = Start-Process -FilePath $Python -ArgumentList "-m", "uvicorn", "fastapi_youtube_video_analyzer:app", "--host", "127.0.0.1", "--port", "8002" -WorkingDirectory $Root -PassThru

Start-Sleep -Seconds 2
Write-Host "Starting TubeMind AI Streamlit Studio on http://localhost:8502 ..." -ForegroundColor Green
try {
    & $Python -m streamlit run (Join-Path $Root "streamlit_app.py") --server.port 8502
}
finally {
    if ($backend -and -not $backend.HasExited) {
        Write-Host "Stopping FastAPI Backend..." -ForegroundColor Yellow
        Stop-Process -Id $backend.Id -Force -ErrorAction SilentlyContinue
    }
}
