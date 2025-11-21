# Helper script to run the Streamlit app on Windows (PowerShell)
# Usage: .\run_streamlit.ps1

# Activate virtual env if exists
if (Test-Path -Path ".venv\Scripts\Activate.ps1") {
    Write-Host "Activating .venv..."
    & .\.venv\Scripts\Activate.ps1
} else {
    Write-Host ".venv not found. Make sure you have a virtual environment activated or create one:" -ForegroundColor Yellow
    Write-Host "python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt"
}

Write-Host "Starting Streamlit app..."
streamlit run web_sites/streamlit_app.py
