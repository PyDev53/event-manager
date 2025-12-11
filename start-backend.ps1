# Start Backend Server
Write-Host "Starting Django Backend..." -ForegroundColor Green
.venv\Scripts\activate
python manage.py runserver
Write-Host "Backend stopped." -ForegroundColor Yellow

