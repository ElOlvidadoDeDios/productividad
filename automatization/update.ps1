# dile-productividad-data_project Project Actualization Automatization

# Variables

## DataMart Actualization

$Python = "D:\business_intelligence\productividad\.venv\Scripts\python.exe"
$ScriptMain = "D:\business_intelligence\productividad\etl\data_ingestion\variation\variation-FctDiario_Real.py"

## Dashboard Actualization

$Powershell7 = "C:\Program Files\PowerShell\7\pwsh.exe"
$ScriptPS = "D:\business_intelligence\productividad\etl\data_conexion\conexion_PowerBIService.ps1"

# Runs

& "$Python" "$ScriptMain"
& "$Powershell7" "$ScriptPS"
