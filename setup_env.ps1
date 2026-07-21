$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$envPath = Join-Path $projectRoot ".env"

$redisCommand = Read-Host "Вставьте полностью команду Redis CLI из Redis Cloud"
$match = [regex]::Match($redisCommand, 'rediss?://[^\s"]+')
if (-not $match.Success) {
    throw "В команде не найдена ссылка redis:// или rediss://"
}
$redisUrl = $match.Value.Trim()

$telegramToken = Read-Host "Вставьте токен Telegram-бота от BotFather (можно оставить пустым)"
$secret = python -c "import secrets; print(secrets.token_urlsafe(50))"

$content = @"
DJANGO_SECRET_KEY=$secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
TIME_ZONE=Europe/Moscow

CELERY_BROKER_URL=$redisUrl
CELERY_RESULT_BACKEND=$redisUrl

TELEGRAM_BOT_TOKEN=$telegramToken
"@

$encoding = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($envPath, $content, $encoding)
Write-Host ".env создан: $envPath"
