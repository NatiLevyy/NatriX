# ============================================================================
# NatriX Phase 5: Mission Control Observatory - Autonomous Overnight Build
# ============================================================================
#
# USAGE:
#   1. Make sure NatriX is running: cd g:\Projects\NatriX && reflex run
#   2. Run: powershell -ExecutionPolicy Bypass -File g:\Projects\NatriX\scripts\run-phase-5.ps1
#   3. Watch live in another terminal (see instructions printed on start)
#   4. Go to sleep.
#
# ============================================================================

$ErrorActionPreference = "Continue"

$PROJECT_DIR = "g:\Projects\NatriX"
$LOG_DIR     = "$PROJECT_DIR\scripts\logs\phase-5"
$TIMESTAMP   = Get-Date -Format "yyyy-MM-dd_HH-mm"
$MAX_TURNS   = 80

if (-not (Test-Path $LOG_DIR)) {
    New-Item -ItemType Directory -Path $LOG_DIR -Force | Out-Null
}

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "[$ts] [$Level] $Message"
    Write-Host $line
    Add-Content -Path "$LOG_DIR\orchestrator_$TIMESTAMP.log" -Value $line
}

function Run-Plan {
    param(
        [int]$PlanNumber,
        [string]$PlanTitle,
        [string]$Prompt
    )

    $logFile = "$LOG_DIR\PLAN-${PlanNumber}_$TIMESTAMP.log"

    Write-Log "========================================"
    Write-Log "Starting PLAN-${PlanNumber} - ${PlanTitle}"
    Write-Log "========================================"

    # Create log file header
    "=== PLAN-${PlanNumber} - ${PlanTitle} ===" | Out-File $logFile -Encoding UTF8
    "Started $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File $logFile -Append -Encoding UTF8
    "========================================" | Out-File $logFile -Append -Encoding UTF8

    $startTime = Get-Date

    # Native PowerShell pipe + Tee-Object writes to file AND shows on screen
    $Prompt | claude -p --dangerously-skip-permissions --max-turns $MAX_TURNS --verbose 2>&1 |
        Tee-Object -FilePath $logFile -Append
    $exitCode = $LASTEXITCODE

    $elapsed = (Get-Date) - $startTime
    $minutes = [math]::Round($elapsed.TotalMinutes, 1)

    "`n=== Finished in ${minutes} min, exit code ${exitCode} ===" | Out-File $logFile -Append -Encoding UTF8

    if ($exitCode -eq 0) {
        Write-Log "PLAN-${PlanNumber} OK (${minutes} min)" "OK"
    }
    else {
        Write-Log "PLAN-${PlanNumber} exit ${exitCode} (${minutes} min)" "WARN"
    }

    Start-Sleep -Seconds 5
    return $exitCode
}

# ============================================================================
Set-Location $PROJECT_DIR

Write-Log "NatriX Phase 5 Autonomous Build Started"
Write-Log "Project - $PROJECT_DIR"
Write-Log "Plans - 6 (16 tasks)"
Write-Log ""

$totalStart = Get-Date

# --- PLAN 1 ---
Run-Plan -PlanNumber 1 -PlanTitle "Foundation - Next.js Scaffold" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-1.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.

Execute ALL tasks in PLAN-1 (Task 1.1, 1.2, 1.3) in order.
Follow every step exactly as written.
Verify each acceptance criteria before moving to next task.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- For npm/npx commands, run them directly.
- If create-next-app asks interactive questions, use flags to skip them: --typescript --tailwind --eslint --app --src-dir --import-alias @/* --use-npm
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# --- PLAN 2 ---
Run-Plan -PlanNumber 2 -PlanTitle "Backend - WebSocket + Spans" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-2.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.
Read the existing files listed in the plan Load These Files section BEFORE editing.

Execute ALL tasks in PLAN-2 (Task 2.1, 2.2, 2.3) in order.
For Python packages use pip install. Update requirements.txt.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- Read existing source files BEFORE editing them.
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# --- PLAN 3 ---
Run-Plan -PlanNumber 3 -PlanTitle "Terminal Grid - The Hive" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-3.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.
Read existing files in natrix/observatory/src/ to understand current state.

Execute ALL tasks in PLAN-3 (Task 3.1, 3.2, 3.3) in order.
This is the PRIORITY view - make it look amazing.

DESIGN: Dark theme default, glassmorphism cards, status colors (Cyan=active, Amber=waiting, Emerald=success, Rose=error), JetBrains Mono for terminal, Framer Motion animations.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# --- PLAN 4 ---
Run-Plan -PlanNumber 4 -PlanTitle "Agent Graph - Constellation" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-4.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.
Read existing Observatory files to understand current state.

Execute ALL tasks in PLAN-4 (Task 4.1, 4.2) in order.
Use React Flow with dagre for auto-layout. Create glassmorphism node components.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# --- PLAN 5 ---
Run-Plan -PlanNumber 5 -PlanTitle "Kanban + Timeline" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-5.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.
Read existing Observatory files to understand current state.

Execute ALL tasks in PLAN-5 (Task 5.1, 5.2, 5.3) in order.
Use dnd-kit for Kanban. Use gantt-task-react for Timeline.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# --- PLAN 6 ---
Run-Plan -PlanNumber 6 -PlanTitle "Polish + Integration" -Prompt @"
You are executing a GSD build plan for the NatriX project at g:\Projects\NatriX.

Read .gsd/phases/phase-5/PLAN-6.md completely first.
Read .gsd/phases/phase-5/ARCHITECTURE.md for reference.
Read ALL existing Observatory files to understand the full state.

Execute ALL tasks in PLAN-6 (Task 6.1, 6.2, 6.3) in order.
Focus on visual polish, create test-events.py, ensure iframe integration works.

After committing, update g:\Projects\NatriX\.gsd\STATE.md - change Status to COMPLETE.

IMPORTANT RULES:
- This is Windows. Use Windows-compatible commands only.
- When all tasks are done, make a git commit with the message from the plan.

DO NOT ask any questions. DO NOT wait for approval. Execute everything autonomously.
"@

# ============================================================================
$totalElapsed = (Get-Date) - $totalStart
$totalMinutes = [math]::Round($totalElapsed.TotalMinutes, 1)

Write-Log ""
Write-Log "========================================"
Write-Log "Phase 5 Build Complete! (${totalMinutes} min)" "OK"
Write-Log "========================================"
Write-Log "  1. cd natrix\observatory && npm run dev"
Write-Log "  2. Open http://localhost:3000/observability"
Write-Log "  3. python natrix\observatory\test-events.py"
