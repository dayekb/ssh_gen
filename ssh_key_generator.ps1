# SSH Key Generator PowerShell Script
# Генератор SSH ключей для PowerShell

param(
    [Parameter(Mandatory=$false)]
    [ValidateSet("rsa", "ed25519", "ecdsa")]
    [string]$Type = "ed25519",
    
    [Parameter(Mandatory=$false)]
    [ValidateSet(1024, 2048, 3072, 4096)]
    [int]$Size = 2048,
    
    [Parameter(Mandatory=$false)]
    [ValidateSet("P-256", "P-384", "P-521")]
    [string]$Curve = "P-256",
    
    [Parameter(Mandatory=$false)]
    [string]$PrivateKey,
    
    [Parameter(Mandatory=$false)]
    [string]$PublicKey,
    
    [Parameter(Mandatory=$false)]
    [switch]$Passphrase,
    
    [Parameter(Mandatory=$false)]
    [string]$Comment
)

Write-Host "SSH Key Generator - Генератор SSH ключей" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Формирование команды
$cmd = "py ssh_key_generator.py --type $Type"

if ($Type -eq "rsa") {
    $cmd += " --size $Size"
} elseif ($Type -eq "ecdsa") {
    $cmd += " --curve $Curve"
}

if ($PrivateKey) {
    $cmd += " --private-key `"$PrivateKey`""
}

if ($PublicKey) {
    $cmd += " --public-key `"$PublicKey`""
}

if ($Passphrase) {
    $cmd += " --passphrase"
}

if ($Comment) {
    $cmd += " --comment `"$Comment`""
}

Write-Host "Выполняется команда: $cmd" -ForegroundColor Yellow
Write-Host ""

# Выполнение команды
Invoke-Expression $cmd

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Генерация ключей завершена успешно!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Ошибка при генерации ключей!" -ForegroundColor Red
    exit $LASTEXITCODE
}
