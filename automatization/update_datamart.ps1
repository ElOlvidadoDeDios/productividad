# Ejecutar ETL: variation-FctDiario_Real

$pythonPath = "D:\business_intelligence\productividad\.venv\Scripts\python.exe" # Interprete Python del entorno virtual del proyecto
$scriptPath = "D:\business_intelligence\productividad\etl\data_ingestion\variation\variation-FctDiario_Real.py" # Script de carga de las variaciones incrementales de datos al DataMart

& "$pythonPath" "$scriptPath"
