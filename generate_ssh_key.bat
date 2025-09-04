@echo off
echo SSH Key Generator - Генератор SSH ключей
echo ========================================
echo.
echo Выберите тип ключа:
echo 1. ED25519 (рекомендуется)
echo 2. RSA 2048 бит
echo 3. RSA 4096 бит
echo 4. ECDSA P-256
echo 5. ECDSA P-384
echo 6. ECDSA P-521
echo.
set /p choice="Введите номер (1-6): "

if "%choice%"=="1" (
    py ssh_key_generator.py --type ed25519
) else if "%choice%"=="2" (
    py ssh_key_generator.py --type rsa --size 2048
) else if "%choice%"=="3" (
    py ssh_key_generator.py --type rsa --size 4096
) else if "%choice%"=="4" (
    py ssh_key_generator.py --type ecdsa --curve P-256
) else if "%choice%"=="5" (
    py ssh_key_generator.py --type ecdsa --curve P-384
) else if "%choice%"=="6" (
    py ssh_key_generator.py --type ecdsa --curve P-521
) else (
    echo Неверный выбор!
    pause
    exit /b 1
)

echo.
echo Готово! Ключи сохранены в текущей папке.
pause
