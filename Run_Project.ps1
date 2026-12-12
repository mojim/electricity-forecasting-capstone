param([switch]$CheckOnly, [switch]$StatusOnly, [switch]$StatusOnce)

$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

function Show-ProjectActivity {
    $previous = @{}
    $sampleCount = 0
    Write-Host 'PROJECT 04 - LIVE ACTIVITY' -ForegroundColor Cyan
    Write-Host 'This window only checks activity. It does not start or stop the analysis.'
    Write-Host 'CPU and disk values show changes since the previous sample.'
    Write-Host 'Close this status window whenever you want; the main run continues.'
    Write-Host ''
    while ($true) {
        $allProcesses = @(Get-CimInstance Win32_Process -ErrorAction Stop)
        $trackedIds = @{}
        foreach ($candidate in $allProcesses) {
            if ($candidate.Name -match '^python(w)?\.exe$' -and $candidate.CommandLine -and $candidate.CommandLine.IndexOf($PSScriptRoot, [StringComparison]::OrdinalIgnoreCase) -ge 0) {
                $trackedIds[[string]$candidate.ProcessId] = $true
            }
        }
        do {
            $added = $false
            foreach ($candidate in $allProcesses) {
                if ($trackedIds.ContainsKey([string]$candidate.ParentProcessId) -and -not $trackedIds.ContainsKey([string]$candidate.ProcessId)) {
                    $trackedIds[[string]$candidate.ProcessId] = $true
                    $added = $true
                }
            }
        } while ($added)
        $tasks = @($allProcesses | Where-Object { $trackedIds.ContainsKey([string]$_.ProcessId) })
        if ($tasks.Count -eq 0) {
            Write-Host 'No active project Python process was detected.' -ForegroundColor Yellow
            Write-Host 'Read the main window to see whether the run completed or reported an error.'
            return
        }
        $stage = 'PYTHON ACTIVE'
        $commandText = ($tasks | ForEach-Object { $_.CommandLine }) -join ' '
        if ($commandText -match '-m pip install') { $stage = 'INSTALLING / RESOLVING LIBRARIES' }
        elseif ($commandText -match 'pytest') { $stage = 'RUNNING TESTS' }
        elseif ($commandText -match 'run_analysis') { $stage = 'RUNNING ANALYSIS' }
        $created = ($tasks | Sort-Object CreationDate | Select-Object -First 1).CreationDate
        $elapsed = (Get-Date) - $created
        [double]$cpuDelta = 0
        [double]$readDelta = 0
        [double]$writeDelta = 0
        $current = @{}
        foreach ($task in $tasks) {
            $key = [string]$task.ProcessId
            $current[$key] = $task
            if ($previous.ContainsKey($key)) {
                $old = $previous[$key]
                $cpuDelta += ([double]$task.KernelModeTime + [double]$task.UserModeTime - [double]$old.KernelModeTime - [double]$old.UserModeTime) / 10000000
                $readDelta += [double]$task.ReadTransferCount - [double]$old.ReadTransferCount
                $writeDelta += [double]$task.WriteTransferCount - [double]$old.WriteTransferCount
            }
        }
        $previous = $current
        $metadataCount = @(Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot '.venv\Lib\site-packages') -Directory -Filter '*.dist-info' -ErrorAction SilentlyContinue).Count
        Write-Host ('[{0}] {1} | Elapsed {2}' -f (Get-Date -Format 'HH:mm:ss'), $stage, $elapsed.ToString('hh\:mm\:ss')) -ForegroundColor Cyan
        if ($sampleCount -gt 0) {
            Write-Host ('  CPU +{0:N3}s | Disk read +{1:N1} KB | Disk write +{2:N1} KB | Processes {3}' -f $cpuDelta, ($readDelta / 1KB), ($writeDelta / 1KB), $tasks.Count)
            if ($cpuDelta -gt 0 -or $readDelta -gt 0 -or $writeDelta -gt 0) {
                Write-Host '  Activity detected. The process is working.' -ForegroundColor Green
            } else {
                Write-Host '  No CPU/disk change in this sample. The process may be waiting.' -ForegroundColor Yellow
            }
        } else {
            Write-Host '  Taking the first activity sample...'
        }
        Write-Host ('  Package metadata folders present: ' + $metadataCount)
        Write-Host ''
        $sampleCount++
        if ($StatusOnce -and $sampleCount -ge 2) { return }
        Start-Sleep -Seconds 3
    }
}

if ($StatusOnly -or $StatusOnce) {
    try { Show-ProjectActivity; exit 0 }
    catch { Write-Host ('Cannot read process activity: ' + $_.Exception.Message) -ForegroundColor Red; exit 1 }
}

function Invoke-ProjectPython {
    param([string[]]$PythonArguments)
    $stepTimer = [Diagnostics.Stopwatch]::StartNew()
    & $script:ProjectPython @PythonArguments
    $stepExitCode = $LASTEXITCODE
    Write-Host ('Step elapsed: ' + $stepTimer.Elapsed.ToString('hh\:mm\:ss')) -ForegroundColor DarkCyan
    if ($stepExitCode -ne 0) {
        throw ('Python command failed with exit code ' + $stepExitCode + ': ' + ($PythonArguments -join ' '))
    }
}

try {
    Set-Location -LiteralPath $PSScriptRoot
    Write-Host 'PROJECT 04 - ELECTRICITY FORECASTING' -ForegroundColor Cyan
    Write-Host ('Project folder: ' + $PSScriptRoot)
    Write-Host 'For live CPU/disk activity, double-click Check_Progress.bat in this folder.'
    Write-Host ''

    foreach ($requiredFile in @('run_analysis.py', 'requirements.txt', 'data\raw\household_power_consumption.txt')) {
        if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot $requiredFile) -PathType Leaf)) {
            throw ('Required file was not found: ' + $requiredFile)
        }
    }

    $script:ProjectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $script:ProjectPython -PathType Leaf)) {
        if ($CheckOnly) { throw 'The project virtual environment has not been created yet.' }
        $pythonSource = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
        if (-not (Test-Path -LiteralPath $pythonSource -PathType Leaf)) {
            throw 'Python 3.12 was not found. Install Python 3.12, or create .venv using a Python 3.12 interpreter.'
        }
        Write-Host '[1/4] Creating the Python 3.12 environment...'
        & $pythonSource -m venv (Join-Path $PSScriptRoot '.venv')
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the project virtual environment.' }
    } else {
        Write-Host '[1/4] Using the existing project environment.'
    }

    Invoke-ProjectPython -PythonArguments @('-c', "import sys; print('Python', sys.version.split()[0]); sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)")

    Write-Host '[2/4] Checking the required library versions...'
    $dependencyProbe = @'
from importlib import metadata
from pathlib import Path

issues = []
for line in Path('requirements.txt').read_text(encoding='utf-8-sig').splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    name, wanted = line.split('==', 1)
    try:
        installed = metadata.version(name)
    except metadata.PackageNotFoundError:
        installed = 'not installed'
    if installed != wanted:
        issues.append(f'{name}: {installed}; required {wanted}')
if issues:
    print('\n'.join(issues))
else:
    print('All required library versions are installed.')
raise SystemExit(1 if issues else 0)
'@
    & $script:ProjectPython -c $dependencyProbe
    if ($LASTEXITCODE -ne 0) {
        if ($CheckOnly) { throw 'Some required libraries are missing or have different versions. Double-click Run_Project.bat to install them.' }
        Write-Host 'Installing the required libraries. Internet access is needed for downloads.' -ForegroundColor Yellow
        Invoke-ProjectPython -PythonArguments @('-m', 'pip', 'install', '--disable-pip-version-check', '--progress-bar', 'on', '-r', 'requirements.txt')
    }

    if ($CheckOnly) {
        Write-Host 'Launcher checks passed. No packages were installed and no analysis was run.' -ForegroundColor Green
        exit 0
    }

    Write-Host ''
    Write-Host '[3/4] Running the project tests...'
    Invoke-ProjectPython -PythonArguments @('-m', 'pytest', '-q')

    Write-Host ''
    Write-Host '[4/4] Running the analysis. Please keep this window open...'
    Invoke-ProjectPython -PythonArguments @('-u', 'run_analysis.py')

    Write-Host ''
    Write-Host 'ANALYSIS COMPLETED SUCCESSFULLY.' -ForegroundColor Green
    Write-Host ('Results: ' + (Join-Path $PSScriptRoot 'results'))
    Write-Host 'Tables, forecasts and figures have been updated. The raw data are unchanged.'
    exit 0
} catch {
    Write-Host ''
    Write-Host ('ERROR: ' + $_.Exception.Message) -ForegroundColor Red
    Write-Host 'Copy the error message if you need help. The analysis stops when a required step fails.'
    exit 1
}
