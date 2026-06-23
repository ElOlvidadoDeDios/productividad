# --- Configuración ---
# ⚠️ Evita contraseñas en texto plano si puedes. Ver notas al final.
$user         = 'desarrollador@dilebi.onmicrosoft.com'
$password     = '2025-dile-developer_1'

$tenantId     = '837187da-8c4e-4a7c-9dbb-a455702caba4'   # opcional (útil si migras a Service Principal)
$workspaceId  = 'd4be985c-0e8e-495b-91a9-637b0cf0335f'
$datasetId    = '931d9cc1-78ae-49dc-8ad0-d66d2bbaa3e2'

$bodyObj = @{
  notifyOption = 'MailOnFailure'  # MailOnFailure | MailOnCompletion | NoNotification
}
$bodyJson = $bodyObj | ConvertTo-Json -Depth 5

# --- Conexión a Power BI ---
# Requiere el módulo MicrosoftPowerBIMgmt.* (Install-Module MicrosoftPowerBIMgmt -Scope AllUsers)
$secure = ConvertTo-SecureString $password -AsPlainText -Force
$cred   = New-Object System.Management.Automation.PSCredential($user, $secure)

Connect-PowerBIServiceAccount -Credential $cred | Out-Null

# Endpoint relativo aceptado por Invoke-PowerBIRestMethod
$relativeUrl = "groups/$workspaceId/datasets/$datasetId/refreshes"

# --- Helper: dormir con jitter para evitar thundering herd ---
function Wait-WithJitter([int]$baseSeconds) {
  # Pequeño jitter aleatorio (+0..1 s) para evitar colisiones
  $jitter = Get-Random -Minimum 0.0 -Maximum 1.0
  $sleep  = [Math]::Ceiling($baseSeconds + $jitter)
  Write-Host "Esperando $sleep s..."
  Start-Sleep -Seconds $sleep
}

# --- Llamada con reintentos y manejo de 429 ---
$maxRetries = 6
$attempt    = 0

while ($true) {
  try {
    $resp = Invoke-PowerBIRestMethod `
      -Url $relativeUrl `
      -Method Post `
      -Body $bodyJson `
      -ContentType 'application/json'
    Write-Host "✅ Solicitud de refresh enviada correctamente."
    break
  }
  catch {
    # Intentamos detectar 429 (Too Many Requests)
    $is429 = $false
    $retryAfterSec = $null

    # 1) Por código de estado si está disponible en la excepción
    try {
      if ($_.Exception.ResponseStatusCode -eq 429 -or $_.Exception.ResponseStatusCode.value__ -eq 429) {
        $is429 = $true
      }
    } catch { }

    # 2) Por mensaje
    if (-not $is429 -and ($_.Exception.Message -match '429')) {
      $is429 = $true
    }

    if ($is429) {
      $attempt++
      if ($attempt -gt $maxRetries) {
        throw "❌ Se alcanzó el máximo de reintentos por 429. Último error: $($_.Exception.Message)"
      }

      # Intentar leer Retry-After (si el servidor lo envía)
      try {
        $headers = $_.Exception.ResponseHeaders
        if ($headers -and $headers['Retry-After']) {
          [int]::TryParse($headers['Retry-After'], [ref]$retryAfterSec) | Out-Null
        }
      } catch { }

      if (-not $retryAfterSec) {
        # Backoff exponencial: 2,4,8,16,32,64
        $retryAfterSec = [int][Math]::Pow(2, $attempt)
      }

      Write-Host "⚠️ Power BI respondió 429 (throttling). Reintento $attempt/$maxRetries en $retryAfterSec s..."
      Wait-WithJitter -baseSeconds $retryAfterSec
      continue
    }

    # Token expirado u otros 401/403: intentamos reconectar una vez
    $isAuthIssue = $false
    try {
      $code = $_.Exception.ResponseStatusCode
      if ($code -eq 401 -or $code -eq 403) { $isAuthIssue = $true }
    } catch { }
    if (-not $isAuthIssue -and ($_.Exception.Message -match '401|403|expired|unauthorized')) {
      $isAuthIssue = $true
    }

    if ($isAuthIssue -and $attempt -lt ($maxRetries - 1)) {
      Write-Host "🔐 Problema de autenticación detectado. Reautenticando..."
      Disconnect-PowerBIServiceAccount -ErrorAction SilentlyContinue
      Connect-PowerBIServiceAccount -Credential $cred | Out-Null
      $attempt++
      Wait-WithJitter -baseSeconds 2
      continue
    }

    # Otros errores → no insistir: propagar
    throw
  }
}

# --- (Opcional) Mostrar cabeceras útiles si existen ---
try {
  if ($resp) {
    Write-Host "ActivityId: $($resp.Headers['ActivityId'])"
    Write-Host "RequestId : $($resp.Headers['RequestId'])"
  }
} catch { }
