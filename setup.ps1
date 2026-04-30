# setup.ps1 - Windows setup script
Write-Host "Setting up E-Learning Backend..." -ForegroundColor Green

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Install requirements
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install fastapi uvicorn sqlalchemy python-jose[cryptography] passlib[bcrypt] python-multipart python-dotenv pydantic-settings

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    @"
SECRET_KEY=your-super-secret-key-change-this-in-production
DATABASE_URL=sqlite:///./elerning.db
BAKONG_TOKEN=your-bakong-developer-token-here
BAKONG_MERCHANT_NAME=Your E-Learning Platform
BAKONG_MERCHANT_CITY=Phnom Penh
BAKONG_STORE_LABEL=E-Learning
BAKONG_PHONE_NUMBER=85512345678
BAKONG_ACCOUNT=yourusername@bank
FRONTEND_URL=http://localhost:3000
ADMIN_FRONTEND_URL=http://localhost:3001
"@ | Out-File -FilePath ".env" -Encoding UTF8
}

Write-Host "Setup complete! Run the application with:" -ForegroundColor Green
Write-Host ".\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
Write-Host "python run.py" -ForegroundColor Cyan
Write-Host "OR" -ForegroundColor Cyan
Write-Host "uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Cyan