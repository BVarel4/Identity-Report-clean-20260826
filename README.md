# Generador de Reporte de Riesgos de Identity Protection desde CrowdStrike

Pipeline en Python para consultar CrowdStrike Identity Protection mediante GraphQL y FalconPy, descubrir riesgos asociados a un dominio, interpretar hallazgos por tipo de riesgo y generar un reporte final en Excel para análisis técnico, priorización y seguimiento operativo.

El proyecto está diseñado para equipos SOC, MSSP y analistas de identidad que necesitan convertir hallazgos de CrowdStrike Identity Protection en una salida accionable, reutilizable y trazable.

**Desarrollado por:** Bryan Varela Vargas

**Alias:** W4rded

**Rol:** Cybersecurity Analyst

---

## Tabla de contenido

- [Propósito](#propósito)
- [Qué hace el proyecto](#qué-hace-el-proyecto)
- [Requisitos](#requisitos)
- [Compatibilidad de plataformas](#compatibilidad-de-plataformas)
- [Instalación rápida](#instalación-rápida)
- [Configuración](#configuración)
- [Permisos de API en CrowdStrike](#permisos-de-api-en-crowdstrike)
- [Uso](#uso)
- [Salida esperada](#salida-esperada)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Arquitectura interna](#arquitectura-interna)
- [Organización de salidas](#organización-de-salidas)
- [Modos de retención de artefactos](#modos-de-retención-de-artefactos)
- [Hojas del Excel](#hojas-del-excel)
- [Validación posterior a la ejecución](#validación-posterior-a-la-ejecución)
- [Troubleshooting](#troubleshooting)
- [Material para explicar hallazgos a clientes](#material-para-explicar-hallazgos-a-clientes)
- [Documentación adicional](#documentación-adicional)
- [Limitaciones conocidas](#limitaciones-conocidas)
- [Consideraciones de seguridad](#consideraciones-de-seguridad)
- [Mejoras futuras](#mejoras-futuras)
- [Referencias](#referencias)

---

## Propósito

El objetivo del proyecto es automatizar el proceso de consulta, conteo, parseo, correlación y presentación de riesgos de identidad detectados por CrowdStrike Identity Protection.

La salida principal es un workbook de Excel orientado a revisión técnica y priorización operativa. El pipeline también puede generar artefactos intermedios en JSON y CSV para auditoría, depuración de parsers y análisis de estructuras no soportadas.

En términos prácticos, el proyecto toma datos de Identity Protection, los organiza, los contextualiza y los transforma en un reporte reutilizable para equipos de tecnología, identidad y seguridad.

---

## Qué hace el proyecto

El pipeline automatiza las siguientes tareas:

- Descubre todos los `riskFactors.type` presentes en un dominio.
- Cuenta y clasifica riesgos por tipo.
- Aplica parsers específicos según el tipo de riesgo.
- Interpreta rutas de ataque y riesgos técnicos cuando el payload lo permite.
- Correlaciona hallazgos por entidad.
- Registra auditoría de errores, estructuras inesperadas y tipos de riesgo no soportados.
- Genera artefactos técnicos en JSON y CSV.
- Genera un Excel final orientado a análisis, priorización y seguimiento.

---

## Requisitos

### Requisitos generales

- Python 3.10 o superior. El código usa sintaxis de tipos moderna (`list[dict]`, `str | None`), por lo que versiones anteriores fallan al importar.
- Acceso a CrowdStrike Falcon.
- Identity Protection habilitado en el tenant.
- API Client con permisos de Identity Protection.
- Una shell interactiva: Bash o Zsh en Linux, PowerShell en Windows.
- Salida HTTPS hacia `api*.crowdstrike.com` permitida en el firewall.

### Requisitos específicos de Linux

En la mayoría de las distribuciones Python ya viene instalado, pero el módulo `venv` y `pip` suelen empaquetarse aparte.

Debian, Ubuntu y WSL:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

RHEL, Rocky, AlmaLinux y Fedora:

```bash
sudo dnf install -y python3 python3-pip git
```

Arch y derivados:

```bash
sudo pacman -S --needed python python-pip git
```

Verifica la versión disponible antes de continuar:

```bash
python3 --version
```

Si la distribución trae una versión menor a 3.10, instala una versión más reciente mediante el gestor de paquetes de la distro, `pyenv` o los paquetes `deadsnakes` en Debian y Ubuntu.

### Requisitos para desarrollo

- Git.
- Editor de código, por ejemplo Visual Studio Code.
- Conocimiento básico de Python, GraphQL y estructuras JSON.

### Dependencias de Python

Las dependencias principales son:

```text
crowdstrike-falconpy
openpyxl
```

Deben estar declaradas en `requirements.txt`.

---

## Compatibilidad de plataformas

El proyecto es Python puro y multiplataforma. Corre en Linux sin modificaciones y sin dependencias adicionales.

Razones técnicas:

- Todas las rutas se construyen con `pathlib.Path`, por lo que el separador de directorios se resuelve según el sistema operativo.
- No se usan APIs exclusivas de Windows como `os.startfile`, `winreg` ni llamadas a `cmd` o PowerShell.
- Las dependencias `crowdstrike-falconpy` y `openpyxl` son puro Python y publican wheels universales.
- La salida en consola usa secuencias ANSI estándar, soportadas de forma nativa por cualquier terminal de Linux.
- La comunicación con CrowdStrike es HTTPS mediante FalconPy, sin componentes nativos del sistema.

Diferencias prácticas al ejecutar en Linux frente a Windows:

| Aspecto | Linux | Windows |
| --- | --- | --- |
| Intérprete | `python3` | `python` |
| Activación del entorno virtual | `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |
| Ejecutable del entorno virtual | `.venv/bin/python` | `.venv\Scripts\python.exe` |
| Definición de variables de entorno | `export VAR="valor"` | `$env:VAR="valor"` |
| Rutas de salida personalizadas | `/opt/identity/output` | `C:\Temp\identity_output` |
| Colores en consola | Nativos | Requieren terminal con soporte ANSI |

El resto del comportamiento del pipeline, incluidos nombres de archivo, hojas del Excel, modos de artefactos y auditoría, es idéntico en ambas plataformas.

---

## Instalación rápida

Usa este flujo si vas a clonar el repositorio y ejecutar el proyecto desde cero.

### Linux

```bash
git clone <URL_DEL_REPOSITORIO>
cd Identity-Report

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

Una vez activado el entorno virtual, `python` y `pip` apuntan al intérprete del `.venv`, por lo que ya no es necesario usar `python3` explícitamente.

Verifica que las dependencias principales se hayan instalado correctamente:

```bash
python -c "import falconpy; print(falconpy.__version__)"
python -c "import openpyxl; print(openpyxl.__version__)"
```

Si ambos comandos imprimen una versión, el ambiente está listo.

Para salir del entorno virtual:

```bash
deactivate
```

### Windows

```powershell
git clone <URL_DEL_REPOSITORIO>
cd Identity-Report

python -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

---

## Configuración

El proyecto usa variables de entorno. No se recomienda hardcodear credenciales, dominios ni datos de cliente dentro del código.

### Variables obligatorias

| Variable | Descripción |
| --- | --- |
| `FALCON_CLIENT_ID` | Client ID del API Client de CrowdStrike. |
| `FALCON_CLIENT_SECRET` | Client Secret del API Client de CrowdStrike. |
| `FALCON_TARGET_DOMAIN` | Dominio objetivo que será consultado en Identity Protection. |

### Variables recomendadas

| Variable | Descripción |
| --- | --- |
| `FALCON_DELIVERABLE_NAME` | Nombre comercial o corto del cliente para construir el nombre del Excel final. |
| `FALCON_BASE_URL` | URL base regional de API de CrowdStrike. |
| `FALCON_ARTIFACT_MODE` | Define si se conservan o eliminan artefactos intermedios. |

### Variables opcionales

| Variable | Valor sugerido | Descripción |
| --- | --- | --- |
| `FALCON_PAGE_SIZE` | `1000` | Tamaño de página para consultas paginadas. |
| `FALCON_OUTPUT_DIR` | `output` | Carpeta base para artefactos intermedios. |
| `FALCON_REPORT_NAME` | `identity_risk_report` | Nombre lógico de la corrida. |
| `FALCON_SAMPLE_LIMIT_PER_RISK` | `3` | Cantidad máxima de muestras raw por tipo de riesgo. |

### Variables de presentación en consola

Estas variables no afectan el contenido del reporte, solo cómo se dibuja la salida en pantalla.

| Variable | Efecto |
| --- | --- |
| `FALCON_CONSOLE_THEME` | Selecciona la paleta de consola: `breach` (predeterminada), `matrix` o `synthwave`. Un valor no reconocido cae silenciosamente a la predeterminada. |
| `FALCON_CONSOLE_ASCII` | Con cualquier valor distinto de vacío, `0`, `false` o `no`, fuerza el juego de glifos ASCII en lugar del Unicode. Útil en terminales antiguas o cuando la fuente no tiene box-drawing. |
| `NO_COLOR` | Convención estándar. Si está definida, desactiva todo el color ANSI. |

#### Temas disponibles

| Tema | Identidad |
| --- | --- |
| `breach` | Verde ácido de fósforo con alarmas en rojo sangre y ámbar tóxico. Alto contraste, lectura de intrusión en curso. Es la predeterminada. |
| `matrix` | Fósforo verde monocromático, sin rojos saturados. Estética de terminal antigua. |
| `synthwave` | Cian y magenta neón. La paleta original del proyecto. |

Los colores se declaran por **rol** y no por nombre de color, de modo que cada tema define qué tono cumple cada función:

| Rol | Función |
| --- | --- |
| `accent` | Estructura principal, medidores y fases activas. |
| `accent_alt` | Acento secundario y cierre de los degradados. |
| `brand` | Marca, insignia de fase y alarma visual. |
| `frame` | Marcos, rieles y separadores. |
| `muted` | Etiquetas y texto de apoyo. |
| `emphasis` | Valores destacados. |
| `ok`, `warn`, `fail` | Semáforo de estado. |
| `data` | Contadores y métricas. |

Para agregar un tema propio, añade una entrada a `THEMES` en `utils.py` definiendo esos roles. No hace falta tocar ninguna llamada de render.

Ejemplo para probar un tema sin dejarlo fijo:

```bash
FALCON_CONSOLE_THEME=matrix python main.py
```

El proyecto detecta automáticamente las capacidades de la terminal, así que normalmente no necesitas definir ninguna de las dos:

- **Glifos:** usa Unicode cuando la codificación de salida es UTF-8; si no, cae a ASCII.
- **Color:** se desactiva solo cuando la salida no es una terminal interactiva, por lo que redirigir a un archivo produce texto limpio sin secuencias de escape.
- **Profundidad de color:** usa 24 bits si `COLORTERM` es `truecolor` o `24bit`, 256 colores si `TERM` contiene `256color`, y 16 colores en cualquier otro caso.

Ejemplo para forzar la salida más compatible posible:

```bash
FALCON_CONSOLE_ASCII=1 NO_COLOR=1 python main.py
```

### Ejemplo de configuración en Linux

En Bash o Zsh las variables se definen con `export`. Deben exportarse en la misma shell desde la que se ejecutará el pipeline.

```bash
export FALCON_CLIENT_ID="TU_CLIENT_ID"
export FALCON_CLIENT_SECRET="TU_CLIENT_SECRET"
export FALCON_TARGET_DOMAIN="cliente.local"
export FALCON_DELIVERABLE_NAME="ACME"
export FALCON_PAGE_SIZE="1000"
export FALCON_OUTPUT_DIR="output"
export FALCON_REPORT_NAME="identity_risk_report"
export FALCON_SAMPLE_LIMIT_PER_RISK="3"
export FALCON_BASE_URL="https://api.us-2.crowdstrike.com"
export FALCON_ARTIFACT_MODE="final_only"
```

Confirma que las variables quedaron cargadas antes de ejecutar:

```bash
env | grep FALCON_ | grep -v SECRET
```

Se omite el secret de forma deliberada para no exponerlo en pantalla ni en el historial de la terminal.

### Ejemplo de configuración en Windows

```powershell
$env:FALCON_CLIENT_ID="TU_CLIENT_ID"
$env:FALCON_CLIENT_SECRET="TU_CLIENT_SECRET"
$env:FALCON_TARGET_DOMAIN="cliente.local"
$env:FALCON_DELIVERABLE_NAME="ACME"
$env:FALCON_PAGE_SIZE="1000"
$env:FALCON_OUTPUT_DIR="output"
$env:FALCON_REPORT_NAME="identity_risk_report"
$env:FALCON_SAMPLE_LIMIT_PER_RISK="3"
$env:FALCON_BASE_URL="https://api.us-2.crowdstrike.com"
$env:FALCON_ARTIFACT_MODE="final_only"
```

### Archivo `.env.example`

El repositorio incluye un archivo `.env.example` como plantilla de referencia.

Importante:

- El proyecto no carga automáticamente archivos `.env`.
- Las variables deben exportarse en la sesión de la shell antes de ejecutar, con `export` en Linux o `$env:` en Windows.
- No se deben usar valores genéricos como `Cliente`, `Test` o `Demo` en una corrida real.
- No se deben guardar credenciales reales dentro del repositorio.

### Cargar variables desde un archivo en Linux

Como el proyecto no lee `.env` por sí mismo, en Linux puedes cargarlo manualmente a la sesión actual. Copia la plantilla y edita los valores:

```bash
cp .env.example .env
chmod 600 .env
```

Luego exporta el contenido antes de ejecutar:

```bash
set -a
source ./.env
set +a
```

`set -a` hace que cada asignación leída se exporte automáticamente al entorno, y `set +a` restaura el comportamiento normal de la shell.

Consideraciones:

- El archivo `.env` está en `.gitignore` y no debe versionarse.
- `chmod 600` restringe la lectura al propietario del archivo, lo cual es importante en hosts compartidos o jump servers.
- El formato debe ser `CLAVE=valor` sin `export`, sin comentarios en la misma línea y sin espacios alrededor del `=`.
- Si un valor contiene espacios o caracteres especiales, encierra el valor en comillas dobles.

Como alternativa, si prefieres no dejar el secret en disco, exporta solo las credenciales de forma interactiva y deja el resto en el archivo:

```bash
read -rsp "Client Secret: " FALCON_CLIENT_SECRET && export FALCON_CLIENT_SECRET && echo
```

`read -rs` evita que el valor se muestre en pantalla y no lo guarda en el historial de la shell.

### Recomendación para `FALCON_BASE_URL`

Usa la URL regional de API, no la URL de consola.

Ejemplos válidos:

```text
https://api.crowdstrike.com
https://api.us-2.crowdstrike.com
```

El proyecto usa esta base para construir enlaces hacia la consola Falcon en el Excel final.

Ejemplo:

```text
https://api.crowdstrike.com      -> https://falcon.crowdstrike.com
https://api.us-2.crowdstrike.com -> https://falcon.us-2.crowdstrike.com
```

### Recomendación para `FALCON_DELIVERABLE_NAME`

`FALCON_DELIVERABLE_NAME` controla el nombre oficial del Excel final.

Buenas prácticas:

- Usar el nombre corto del cliente o del entregable.
- Revisarlo en cada corrida, igual que `FALCON_TARGET_DOMAIN`.
- Evitar valores genéricos como `Cliente`, `Test`, `Demo` o `Final`.
- Evitar reutilizar el mismo nombre para clientes distintos.
- Evitar incluir timestamps manuales; el proyecto agrega la fecha automáticamente.

Ejemplos válidos:

```text
ACME
Cliente_XYZ
VADER_LOCAL
```

Si no se define `FALCON_DELIVERABLE_NAME`, el proyecto usa `FALCON_TARGET_DOMAIN` como fallback.

---

## Permisos de API en CrowdStrike

El API Client debe tener permisos de lectura sobre los módulos de Identity Protection requeridos por el proyecto.

Permisos recomendados:

| Permiso | Nivel |
| --- | --- |
| `Identity Protection Assessment` | `Read` |
| `Identity Protection Detections` | `Read` |
| `Identity Protection Enforcement` | `Read` |
| `Identity Protection Entities` | `Read` |
| `Identity Protection GraphQL` | `Write` |
| `Identity Protection Health` | `Read` |
| `Identity Protection on-premise enablement` | `Read` |
| `Identity Protection Policy Rules` | `Read` |
| `Identity Protection Timeline` | `Read` |

El permiso clave para las consultas GraphQL es:

```text
Identity Protection GraphQL = Write
```

Aunque el uso principal del proyecto es de lectura, el endpoint GraphQL de Identity Protection requiere el scope `identity-protection-graphql:write`.

---

## Uso

### Ejecución en Linux

Con el entorno virtual activado y las variables exportadas, ejecuta desde la raíz del proyecto:

```bash
python main.py
```

También puedes ejecutar el pipeline sin activar el entorno virtual, invocando directamente su intérprete:

```bash
.venv/bin/python main.py
```

Importante: ejecuta siempre desde la raíz del proyecto. Si `FALCON_OUTPUT_DIR` contiene una ruta relativa como `output`, el proyecto la resuelve contra el directorio de trabajo actual, no contra la ubicación de `main.py`. Ejecutar desde otra carpeta generaría artefactos y el Excel final en ubicaciones inesperadas. Si necesitas lanzarlo desde cualquier ruta, usa una ruta absoluta en `FALCON_OUTPUT_DIR`.

### Ejecución completa de referencia en Linux

Secuencia mínima para una corrida limpia:

```bash
cd ~/Identity-Report
source .venv/bin/activate

export FALCON_CLIENT_ID="TU_CLIENT_ID"
export FALCON_CLIENT_SECRET="TU_CLIENT_SECRET"
export FALCON_TARGET_DOMAIN="cliente.local"
export FALCON_DELIVERABLE_NAME="ACME"
export FALCON_BASE_URL="https://api.us-2.crowdstrike.com"
export FALCON_ARTIFACT_MODE="final_only"

python main.py
```

### Script auxiliar opcional

Si ejecutas el pipeline con frecuencia, puedes crear un lanzador local que active el entorno, cargue variables y ejecute la corrida. Este archivo no forma parte del repositorio y no debe versionarse si contiene datos de cliente.

```bash
cat > run.sh <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

set -a
source ./.env
set +a

exec ./.venv/bin/python main.py
EOF

chmod +x run.sh
```

Ejecución:

```bash
./run.sh
```

`set -euo pipefail` aborta el script ante variables no definidas o comandos fallidos, y `cd "$(dirname "$0")"` garantiza que la corrida siempre ocurra desde la raíz del proyecto, independientemente de desde dónde se invoque.

Agrega `run.sh` y `.env` a tu `.gitignore` local si el script incluye valores reales del cliente.

### Ejecución en Windows

```powershell
python main.py
```

También puedes ejecutar el script directamente con el intérprete del entorno virtual:

```powershell
.venv\Scripts\python.exe main.py
```

---

## Salida esperada

El entregable principal es un archivo Excel con un nombre similar a:

```text
Identity_Risk_Assessment_<deliverable_name>_<YYYY-MM-DD>.xlsx
```

Ejemplo:

```text
Identity_Risk_Assessment_ACME_2026-04-20.xlsx
```

Si ya existe un archivo con el mismo nombre para la misma fecha, el proyecto crea una versión incremental para evitar sobreescritura:

```text
Identity_Risk_Assessment_ACME_2026-04-20_v2.xlsx
Identity_Risk_Assessment_ACME_2026-04-20_v3.xlsx
```

---

## Estructura del proyecto

```text
Identity-Report/
|-- main.py
|-- config.py
|-- queries.py
|-- discovery.py
|-- parser_registry.py
|-- risk_catalog.py
|-- parsers.py
|-- audit.py
|-- analytics.py
|-- actionability.py
|-- reporting.py
|-- utils.py
|-- requirements.txt
|-- .env.example
|-- README.md
|-- docs/
|   |-- README.md
|   |-- guia-para-clientes.md
|   |-- l1-knowledge-base.md
|   |-- identity-references.md
|   |-- mssp-operations.md
|   `-- risk-domains.md
`-- output/
```

La carpeta `output/` no necesita existir en el repositorio. El proyecto la crea automáticamente en tiempo de ejecución.

---

## Arquitectura interna

El proyecto está organizado por responsabilidad para reducir acoplamiento entre consulta, parseo, auditoría y salida final.

| Archivo | Responsabilidad |
| --- | --- |
| `main.py` | Orquesta la ejecución general del pipeline. |
| `config.py` | Carga y valida configuración desde variables de entorno. |
| `queries.py` | Define consultas GraphQL de discovery y detalle. |
| `discovery.py` | Ejecuta consultas GraphQL con FalconPy y pagina resultados. |
| `risk_catalog.py` | Centraliza metadata de riesgos: título, dominio, impacto y remediación. |
| `parser_registry.py` | Decide qué parser usar para cada `risk_type`. |
| `parsers.py` | Transforma payloads de CrowdStrike en filas técnicas y, cuando el payload lo permite, genera filas de rutas de ataque. |
| `audit.py` | Registra tipos desconocidos, errores de parser, issues de estructura y muestras raw durante el proceso de parsing. |
| `analytics.py` | Construye correlaciones por entidad y agregados ejecutivos usados durante la generación del reporte. |
| `actionability.py` | Calcula prioridad, accionabilidad y siguiente paso sugerido durante la preparación de salidas. |
| `reporting.py` | Genera CSV, JSON, Excel final y aplica retención de artefactos. |
| `utils.py` | Contiene helpers de IO, enlaces Falcon y salida de consola. |

Orden lógico de ejecución:

```text
main.py
  -> config.py
  -> discovery.py
  -> parsers.py
       -> audit.py
  -> reporting.py
       -> analytics.py
       -> actionability.py
       -> generación de CSV/JSON/Excel
       -> retención o limpieza de artefactos
```

Nota:

`audit.py` se utiliza durante el parsing para registrar errores, estructuras inesperadas y riesgos no soportados. `analytics.py` y `actionability.py` se ejecutan durante la generación de salidas, no como una fase independiente previa a `reporting.py`.

---

## Organización de salidas

El proyecto separa las salidas en dos niveles.

### 1. Artefactos de trabajo

Se guardan dentro de:

```text
<FALCON_OUTPUT_DIR>/runs/<report_name>_<timestamp>/
```

Por defecto, si `FALCON_OUTPUT_DIR` no se modifica, la ruta será:

```text
output/runs/<report_name>_<timestamp>/
```

Dependiendo del modo de artefactos, pueden generarse archivos como:

```text
*_discovery_raw.json
*_detail_raw.json
*_risk_inventory.csv
*_parser_inventory.csv
*_parsed_risks.csv
*_attack_paths.csv
*_unknown_risk_types.csv
*_parser_errors.csv
*_structure_issues.csv
*_raw_samples_overview.csv
*_raw_samples.json
```

Estos archivos sirven para trazabilidad técnica, auditoría, debugging y evolución de parsers.

### 2. Reporte final

El Excel final se genera en el directorio padre de `FALCON_OUTPUT_DIR`.

Con la configuración por defecto:

```bash
export FALCON_OUTPUT_DIR="output"
```

el Excel se genera en la raíz del proyecto, ya que el directorio padre de `output/` corresponde a la carpeta base del repositorio.

Si `FALCON_OUTPUT_DIR` se cambia a otra ruta, el Excel final se generará en el padre de esa ruta. Por ejemplo, en Linux:

```bash
export FALCON_OUTPUT_DIR="/opt/identity/reportes/output"
```

En ese caso, el Excel final quedaría en:

```text
/opt/identity/reportes/
```

El equivalente en Windows sería:

```powershell
$env:FALCON_OUTPUT_DIR="C:\Temp\identity_output"
```

con el Excel final en `C:\Temp\`.

Esto permite separar artefactos intermedios del entregable final, pero debe tomarse en cuenta si se personaliza `FALCON_OUTPUT_DIR`.

Consideraciones adicionales en Linux:

- El usuario que ejecuta el pipeline necesita permiso de escritura tanto en `FALCON_OUTPUT_DIR` como en su directorio padre, ya que el Excel final se escribe en el padre.
- Rutas relativas se resuelven contra el directorio de trabajo actual. Usa rutas absolutas si el pipeline se lanza desde cron, systemd o un wrapper.
- Evita rutas dentro de `/tmp` para entregables si el host limpia ese directorio al reiniciar.
- Si el destino está en un montaje de red como NFS, CIFS o SMB, valida que permita escritura y borrado, ya que el modo `final_only` necesita eliminar la carpeta de la corrida.

---

## Modos de retención de artefactos

El comportamiento se controla con:

```text
FALCON_ARTIFACT_MODE
```

Valores soportados:

```text
final_only
standard
debug
```

### `final_only`

Modo recomendado para operación MSSP.

Comportamiento esperado:

- Genera el Excel final.
- Intenta eliminar la carpeta de artefactos intermedios de la corrida.
- No conserva JSON ni CSV técnicos cuando la limpieza se completa correctamente.

Uso recomendado:

- Ejecución normal para entrega de reporte a cliente.
- Ambientes donde no se desea persistir evidencia sensible del tenant.

Nota técnica:

La eliminación de artefactos se realiza como una operación de limpieza posterior a la generación del reporte. Si un proceso externo, un agente de sincronización, un antivirus o los permisos del sistema bloquean archivos o carpetas, la carpeta de artefactos puede conservarse y el proyecto mostrará una nota en consola. En ese caso, se debe revisar y eliminar manualmente la carpeta de la corrida si contiene información sensible.

En Windows los bloqueos suelen provenir de OneDrive, antivirus o archivos abiertos en Excel. En Linux la causa habitual es distinta: permisos insuficientes sobre la carpeta de la corrida, propiedad del directorio por otro usuario, o un montaje de red o de solo lectura. Verificación y limpieza manual en Linux:

```bash
ls -la "$FALCON_OUTPUT_DIR/runs/"
rm -rf "$FALCON_OUTPUT_DIR/runs/<nombre_de_la_corrida>"
```

Revisa la ruta antes de ejecutar `rm -rf`, ya que la operación no es reversible.

### `standard`

Modo intermedio.

Comportamiento:

- Conserva la carpeta `<FALCON_OUTPUT_DIR>/runs/<corrida>/`.
- Elimina artefactos raw sensibles.
- Conserva CSV técnicos útiles para revisión operativa.

Archivos purgados en este modo:

```text
*_discovery_raw.json
*_detail_raw.json
*_raw_samples.json
```

Uso recomendado:

- Revisión técnica interna.
- Validación de resultados sin retener payload raw completo.

### `debug`

Modo de desarrollo.

Comportamiento:

- Conserva todos los artefactos de la corrida.
- Mantiene material útil para depurar parsers o validar cambios estructurales.

Uso recomendado:

- Investigación de errores.
- Incorporación de nuevos parsers.
- Validación de cambios en el esquema de respuesta.

Para operación normal en MSSP, en Linux:

```bash
export FALCON_ARTIFACT_MODE="final_only"
```

En Windows:

```powershell
$env:FALCON_ARTIFACT_MODE="final_only"
```

Usa `debug` solo cuando realmente necesites investigar un fallo o construir soporte para nuevos tipos de riesgo.

---

## Hojas del Excel

El workbook final está optimizado para operación MSSP y revisión técnica con cliente.

Dependiendo de la corrida y de los datos encontrados, puede incluir:

Las hojas están ordenadas de general a específico, que es el recorrido esperado en una conversación con cliente:

| # | Hoja | Descripción |
| --- | --- | --- |
| 1 | `Resumen Ejecutivo` | KPIs de alcance, gravedad y esfuerzo, focos principales, acciones sugeridas y lectura rápida. |
| 2 | `Riesgos Prioritarios` | Riesgos agregados por volumen, dominio de atención, criticidad y concentración. Incluye el `risk_type` de la API para trazabilidad contra Falcon. |
| 3 | `Plan de Atencion` | Lista de trabajo por hallazgo, con prioridad, accionabilidad, estado sugerido, evidencia y enlace Falcon. |
| 4 | `Entidades Correlacionadas` | Entidades que acumulan dos o más tipos de riesgo distintos, con su interpretación de correlación. |
| 5 | `Rutas de Ataque` | Rutas observadas cuando CrowdStrike devuelve datos suficientes. Solo aparece si hay rutas. |
| 6 | `Detalle Operativo` | Apéndice técnico: mismo universo de hallazgos que `Plan de Atencion` más severidad, dominio, contexto y observación técnica. |

Notas importantes:

- El Excel final no muestra hojas de auditoría interna ni columnas raw de parser.
- Las hojas de auditoría se conservan como CSV/JSON solo cuando `FALCON_ARTIFACT_MODE` lo permite.
- La hoja oculta `_chart_data` puede existir como soporte interno para gráficos y no debe usarse como vista de análisis.

### Sobre la relación entre `Plan de Atencion` y `Detalle Operativo`

Ambas hojas cubren el mismo universo de hallazgos, con las mismas filas. La diferencia es la audiencia, no el dato:

- `Plan de Atencion` es la vista accionable: 11 columnas orientadas a qué hacer y en qué orden.
- `Detalle Operativo` es el respaldo técnico: agrega `Severidad de entidad`, `Dominio de atencion`, `Contexto del hallazgo` y `Observacion tecnica`.

La columna `Estado sugerido` de `Plan de Atencion` es derivada, no un dato nuevo: se calcula a partir de `Prioridad de revision` y `Nivel de accionabilidad`, ambas presentes también en `Detalle Operativo`.

### Cambios respecto a versiones anteriores del workbook

- Se retiró la hoja `Resumen por Riesgo`. Era un subconjunto de `Riesgos Prioritarios`: mismas 26 filas y mismas columnas de volumen, sin las dos columnas interpretativas. Su única columna propia, `risk_type`, se movió a `Riesgos Prioritarios`.
- `Entidades Criticas` se renombró a `Entidades Correlacionadas`. El nombre anterior sugería severidad crítica cuando el criterio real es la correlación de dos o más tipos de riesgo en una misma entidad, lo que generaba confusión en tenants sin entidades `HIGH` o `CRITICAL`.

---

## Validación posterior a la ejecución

Después de correr el pipeline, valida lo siguiente:

1. Que el Excel final se haya generado en la ubicación esperada según `FALCON_OUTPUT_DIR`.
2. Que el nombre del archivo corresponda al cliente correcto.
3. Que `FALCON_TARGET_DOMAIN` apunte al dominio esperado.
4. Que `FALCON_DELIVERABLE_NAME` corresponda al cliente o entregable correcto.
5. Que la consola no muestre errores críticos de parser o estructura.
6. Que no existan tipos de riesgo `Unclassified` sin revisión.
7. Que los enlaces Falcon del Excel apunten a la región correcta.
8. Que las hojas principales tengan datos coherentes antes de compartir el reporte.

Orden sugerido de revisión, que coincide con el orden de las hojas:

1. `Resumen Ejecutivo`
2. `Riesgos Prioritarios`
3. `Plan de Atencion`
4. `Entidades Correlacionadas`
5. `Rutas de Ataque`, si existe
6. `Detalle Operativo`

No se recomienda entregar el reporte a cliente si existen errores de parser, estructuras inesperadas o riesgos no clasificados sin revisión técnica previa.

### Verificación rápida en Linux

Para confirmar el entregable generado en la corrida más reciente:

```bash
ls -lt --time-style=long-iso Identity_Risk_Assessment_*.xlsx | head -3
```

Para confirmar si quedaron artefactos intermedios cuando se usó `final_only`:

```bash
ls -la "$FALCON_OUTPUT_DIR/runs/" 2>/dev/null || echo "Sin artefactos residuales"
```

Para abrir el Excel en un entorno de escritorio Linux con LibreOffice o el visor asociado:

```bash
xdg-open Identity_Risk_Assessment_ACME_2026-04-20.xlsx
```

Si trabajas en un servidor sin entorno gráfico, copia el archivo a tu estación local antes de revisarlo, por ejemplo con `scp`:

```bash
scp usuario@servidor:/ruta/Identity_Risk_Assessment_ACME_2026-04-20.xlsx .
```

---

## Troubleshooting

### Linux: no se puede crear el entorno virtual

Error típico en Debian, Ubuntu o WSL:

```text
The virtual environment was not created successfully because ensurepip is not available
```

El módulo `venv` viene en un paquete separado. Instálalo y reintenta:

```bash
sudo apt install -y python3-venv
python3 -m venv .venv
```

### Linux: `python: command not found`

Muchas distribuciones solo exponen `python3`. Usa `python3` para crear el entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
python --version
```

Dentro del entorno virtual activado, `python` sí existe y apunta al intérprete del `.venv`. No es necesario crear alias ni enlaces simbólicos a nivel de sistema.

### Linux: la versión de Python es menor a 3.10

Error típico al ejecutar:

```text
TypeError: unsupported operand type(s) for |: 'type' and 'NoneType'
```

El código usa anotaciones de tipo introducidas en Python 3.10. Verifica la versión y recrea el entorno con un intérprete más reciente:

```bash
python3 --version
rm -rf .venv
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Linux: `externally-managed-environment` al instalar dependencias

Error típico en distribuciones recientes:

```text
error: externally-managed-environment
```

Significa que se intentó instalar con el `pip` del sistema en lugar del `pip` del entorno virtual. La solución correcta es activar el `.venv` antes de instalar:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

No uses `--break-system-packages` ni `sudo pip install`, ya que modifica el Python del sistema operativo.

### Linux: `Permission denied` al escribir el Excel o los artefactos

El usuario que ejecuta el pipeline necesita permiso de escritura en `FALCON_OUTPUT_DIR` y en su directorio padre, porque el Excel final se escribe en el padre.

```bash
ls -ld "$FALCON_OUTPUT_DIR" "$(dirname "$FALCON_OUTPUT_DIR")"
```

Ajusta permisos o propiedad según corresponda, o define `FALCON_OUTPUT_DIR` en una ruta donde el usuario tenga escritura.

### Linux: la consola no muestra colores o aparecen códigos extraños

El proyecto detecta si la salida es una terminal interactiva y desactiva el color por sí solo cuando no lo es, así que `python main.py > salida.log` ya produce texto limpio.

Si aun así aparecen secuencias como `[36m`, es porque la salida pasa por una herramienta que las captura desde un pseudo-terminal. Fíltralas explícitamente:

```bash
python main.py | sed -r 's/\x1B\[[0-9;]*m//g' > salida.log
```

O desactiva el color en origen:

```bash
NO_COLOR=1 python main.py > salida.log
```

### Linux: los marcos se ven como signos de interrogación o cuadros vacíos

La terminal o la fuente no soporta los caracteres de box-drawing. Fuerza el juego ASCII:

```bash
FALCON_CONSOLE_ASCII=1 python main.py
```

Esto también ocurre si la codificación de salida no es UTF-8. Valida la configuración regional:

```bash
locale
python -c "import sys; print(sys.stdout.encoding)"
```

Si la codificación no es UTF-8, el proyecto cae a ASCII automáticamente. Para habilitar el modo Unicode, exporta una configuración regional UTF-8:

```bash
export LANG=C.UTF-8
```

### Linux: las variables de entorno no se aplican

Cada shell tiene su propio entorno. Si exportas las variables en una terminal y ejecutas el pipeline en otra, la configuración no estará disponible. Valida en la misma shell antes de ejecutar:

```bash
env | grep FALCON_ | grep -v SECRET
```

Recuerda también que `sudo` no propaga el entorno del usuario por defecto. El pipeline no requiere privilegios elevados, así que no debería ejecutarse con `sudo`.

### Windows: PowerShell bloquea la activación del entorno virtual

Error típico:

```text
running scripts is disabled on this system
```

Solución temporal para la sesión actual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

### Windows: `python` no responde o no se reconoce

Valida la instalación:

```powershell
python --version
```

Si no responde, instala Python desde el sitio oficial y marca la opción `Add Python to PATH`.

### Falta `falconpy`

Instala dependencias con el entorno virtual activado:

```bash
pip install -r requirements.txt
```

Valida la instalación:

```bash
python -c "import falconpy; print(falconpy.__version__)"
```

### Falta `openpyxl`

Instala dependencias:

```bash
pip install -r requirements.txt
```

O instala el paquete directamente:

```bash
pip install openpyxl
```

### No se genera el Excel

Valida:

1. Que `openpyxl` esté instalado.
2. Que las variables obligatorias estén configuradas.
3. Que el API Client tenga permisos correctos.
4. Que no existan errores de autenticación, permisos, GraphQL o escritura del archivo final.
5. Que la ruta donde se va a guardar el Excel permita escritura.

El workbook puede construirse aunque algunas listas vengan vacías, por lo que la ausencia de datos no necesariamente impide la generación del Excel.

En Linux, si el pipeline terminó sin errores pero no encuentras el archivo, probablemente se generó en el directorio padre de `FALCON_OUTPUT_DIR` y no en el directorio desde donde ejecutaste. Localízalo así:

```bash
find "$(dirname "$FALCON_OUTPUT_DIR")" -maxdepth 1 -name "Identity_Risk_Assessment_*.xlsx" -printf "%T@ %p\n" | sort -n | tail -5
```

La consola también imprime la ruta completa de cada archivo generado en la sección `Archivos Generados` al final de la corrida.

### Error HTTP 403 `scope not permitted`

Valida que el API Client tenga el permiso:

```text
Identity Protection GraphQL = Write
```

Este permiso es requerido para el endpoint GraphQL de Identity Protection.

### Error de autenticación

Valida:

- `FALCON_CLIENT_ID`
- `FALCON_CLIENT_SECRET`
- región configurada en `FALCON_BASE_URL`
- permisos del API Client
- que el tenant tenga Identity Protection habilitado

### Enlaces Falcon incorrectos en el Excel

Verifica que `FALCON_BASE_URL` sea una URL regional de API válida.

Ejemplos:

```text
https://api.crowdstrike.com
https://api.us-2.crowdstrike.com
```

No uses la URL de consola como valor de `FALCON_BASE_URL`.

### Aparecen riesgos `Unclassified`

Significa que el proyecto recibió un `risk_type` que aún no está catalogado localmente.

Acción recomendada:

1. Revisar el payload raw si el modo de artefactos lo permite.
2. Validar el hallazgo directamente en Falcon.
3. Confirmar significado operativo del riesgo.
4. Agregar metadata en `risk_catalog.py`.
5. Crear o ajustar parser si el payload contiene estructura útil.

### Aparecen `Parser errors` o `Structure issues`

No se recomienda entregar el reporte como final sin revisión.

Acción recomendada:

1. Ejecutar temporalmente con `FALCON_ARTIFACT_MODE="debug"`.
2. Revisar archivos de auditoría.
3. Identificar el `risk_type` afectado.
4. Validar si CrowdStrike cambió estructura, `__typename` o campos del payload.
5. Ajustar parser o catálogo según corresponda.

---

## Material para explicar hallazgos a clientes

Un reporte de identidad falla como entregable si el cliente no entiende por qué un hallazgo importa. La pregunta que más se repite no es *qué encontraron*, sino *por qué esto es un problema para nosotros*.

Para eso existe la [**Guía para clientes**](docs/guia-para-clientes.md): material didáctico, en lenguaje no técnico, pensado para **enviarse junto con el Excel**. No contiene información del tenant, credenciales ni datos de cliente, así que es el mismo archivo para todos.

Qué explica:

| Tema | Lo que resuelve |
| --- | --- |
| **Rutas de ataque** | El concepto más difícil de transmitir. Explica que una ruta no es una vulnerabilidad sino una cadena de permisos legítimos, con un ejemplo de tres pasos y un diagrama. Incluye el argumento clave: basta cortar un eslabón para eliminar la ruta completa. |
| **Administrador local duplicado** | Por qué tener la misma credencial de administrador local en todos los equipos convierte un compromiso en todos los compromisos. Explica *pass-the-hash* sin jerga y por qué una contraseña larga no resuelve nada si se repite. Cierra con Windows LAPS como remediación. |
| **Contraseñas** | Por qué la política no es burocracia, y la precisión de que el NIST ya no recomienda rotación periódica forzada para usuarios finales, distinguiendo los casos donde la rotación sí importa. |
| **Cuentas obsoletas e inactivas** | Por qué una cuenta que nadie usa es peligrosa justamente porque nadie la mira, y la advertencia sobre cuentas de servicio antes de deshabilitar. |
| **Privilegios en el lugar equivocado** | Que una credencial queda expuesta al nivel de seguridad del equipo donde se usa, no al nivel de importancia de la cuenta. |
| **Cuentas compartidas** | El riesgo real es la pérdida de trazabilidad, y que casi nunca se rotan cuando alguien sale de la empresa. |
| **Hallazgos de bajo volumen y alto impacto** | Por qué tres hallazgos de AD CS o Kerberos pueden importar más que novecientos de contraseñas. |
| **Preguntas frecuentes** | Las objeciones habituales: *¿nos hackearon?*, *¿por qué tantos hallazgos?*, *¿si la severidad es media podemos esperar?*, *ya tenemos MFA y EDR, ¿por qué importa?* |
| **Glosario** | Definiciones en lenguaje llano de AD, Kerberos, LDAP, SPN, hash, LAPS, movimiento lateral y demás. |

Los nombres de hallazgo citados en la guía se corresponden exactamente con los del catálogo (`risk_catalog.py`), de modo que el cliente puede buscar en la guía el mismo texto que ve en el Excel.

---

## Documentación adicional

La documentación extendida del proyecto se encuentra en la carpeta [`docs/`](docs/).

Material recomendado:

- [Guía para clientes](docs/guia-para-clientes.md) — entregable didáctico, en lenguaje no técnico
- [Base de conocimiento para revisión L1](docs/l1-knowledge-base.md)
- [Referencias técnicas de identidad](docs/identity-references.md)
- [Operación en entorno MSSP](docs/mssp-operations.md)
- [Dominios de atención y criterios de interpretación](docs/risk-domains.md)

Esta documentación está separada del README principal para que quienes solo necesitan ejecutar el proyecto encuentren rápidamente instalación, configuración y uso, mientras que analistas L1, L2 o responsables de identidad puedan consultar material operativo y técnico más profundo.

Diferencia importante entre dos documentos que se parecen:

- `identity-references.md` está escrito **para el analista**: organizado por dominio técnico, con MITRE, NIST y qué debe entender un L1 antes de escalar.
- `guia-para-clientes.md` está escrito **para el cliente**: organizado por concepto, sin jerga, explicando el porqué antes del qué.

---

## Limitaciones conocidas

- El proyecto depende del esquema actual que devuelve CrowdStrike Identity Protection por GraphQL.
- No todos los riesgos devuelven el mismo nivel de detalle.
- Algunos riesgos pueden devolver únicamente `type`, `__typename` y severidad de entidad.
- La severidad mostrada corresponde a la entidad, no necesariamente a cada `riskFactor` individual.
- Si CrowdStrike cambia `__typename`, campos o estructura de `attackPath`, puede aumentar la cantidad de hallazgos en auditoría.
- El proyecto prioriza continuidad ante riesgos nuevos, parsers no soportados o estructuras inesperadas dentro de payloads válidos. En esos casos registra auditoría y continúa cuando es posible.
- Errores de autenticación, permisos, HTTP, GraphQL o fallos críticos de consulta pueden detener la ejecución, ya que impiden obtener datos válidos desde CrowdStrike.
- El reporte no reemplaza la validación en Falcon ni la investigación del equipo de identidad.
- Las recomendaciones generadas deben validarse con owner, criticidad, uso legítimo y ventana de cambio antes de remediar.

---

## Consideraciones de seguridad

- No incluir credenciales reales en el repositorio.
- No versionar archivos reales generados desde tenants de clientes.
- No subir contenido de `output/` si contiene evidencia sensible.
- Usar `FALCON_ARTIFACT_MODE="final_only"` para corridas operativas normales.
- Usar `debug` solo cuando sea necesario investigar errores o crear soporte para nuevos parsers.
- Validar cliente, dominio y región antes de cada ejecución.
- Evitar compartir artefactos raw fuera del equipo autorizado.

Consideraciones específicas de Linux:

- Restringir permisos del archivo de variables si se usa: `chmod 600 .env`.
- Restringir permisos del directorio de salida cuando el host es compartido: `chmod 700 output`.
- Evitar pasar el secret como argumento de línea de comandos, ya que sería visible para otros usuarios mediante `ps`.
- No exportar credenciales en `~/.bashrc` ni `~/.profile` en equipos compartidos, ya que quedan persistentes para todas las sesiones.
- Considerar que los comandos con `export` quedan en `~/.bash_history`. Puedes evitarlo iniciando el comando con un espacio si `HISTCONTROL` incluye `ignorespace`, o cargando las credenciales con `read -rs`.
- Limpiar variables sensibles de la sesión al terminar:

```bash
unset FALCON_CLIENT_ID FALCON_CLIENT_SECRET
```

Recomendación de `.gitignore`:

```gitignore
.venv/
__pycache__/
*.pyc

.env
output/
*.xlsx

*_raw.json
*_detail_raw.json
*_discovery_raw.json
*_raw_samples.json
```

---

## Mejoras futuras

Posibles mejoras del proyecto:

- Carga automática opcional de `.env`.
- Tests unitarios para parsers y validaciones.
- Mayor cobertura de parsers especializados.
- Soporte para múltiples dominios en una misma ejecución.
- Ejecución por lote para entornos MSSP.
- Generación de PDF ejecutivo adicional.
- Exportación opcional a formatos compatibles con herramientas de ticketing.
- Validación previa de permisos antes de ejecutar consultas principales.
- Modo dry-run para validar configuración sin generar reporte.

---

## Referencias

- [FalconPy SDK para Python](https://github.com/CrowdStrike/falconpy)
- [Documentación de FalconPy](https://www.falconpy.io/)
- [Identity Protection en FalconPy](https://www.falconpy.io/Service-Collections/Identity-Protection.html)
- [CrowdStrike Developer Center](https://developer.crowdstrike.com/)
- [CrowdStrike OpenAPI Docs](https://developer.crowdstrike.com/docs/openapi/)
- [Python venv](https://docs.python.org/3/library/venv.html)
- [Guía oficial de entornos virtuales y paquetes en Python](https://docs.python.org/3/tutorial/venv.html)
- [Bash Reference Manual](https://www.gnu.org/software/bash/manual/bash.html)
- [PowerShell Set-ExecutionPolicy](https://learn.microsoft.com/powershell/module/microsoft.powershell.security/set-executionpolicy)
