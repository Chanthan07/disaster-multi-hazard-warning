Write-Host "Installing dependencies & starting Disaster Management – Multi-Hazard Early Warning & Detection System on http://127.0.0.1:5005 ..." -ForegroundColor Cyan
pip install -r requirements.txt
Start-Process "http://127.0.0.1:5005"
python backend/app.py
