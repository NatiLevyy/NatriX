# NatriX Observatory

Mission Control for Claude Code Agents -- a real-time monitoring dashboard.

## Architecture

Observatory is a Next.js micro-frontend embedded in the NatriX Reflex app via iframe.

```
NatriX (Reflex, :3000) --> iframe --> Observatory (Next.js, :3001)
                                         |
                          Socket.IO <--- FastAPI Backend (:8000)
```

### Views

- **The Hive** -- Live terminal grid showing agent activity (xterm.js)
- **The Constellation** -- Interactive agent hierarchy graph (React Flow)
- **Flow Board** -- Kanban-style stage progression (dnd-kit)
- **Mission Timeline** -- Gantt chart of parallel execution (gantt-task-react)

## Prerequisites

- Node.js 18+
- Python 3.11+ (for NatriX backend)
- npm or pnpm

## Setup

```bash
cd natrix/observatory
npm install
```

## Development

Start the Observatory dev server:

```bash
npm run dev
```

This starts on **http://localhost:3001**.

## Running with NatriX

1. Start the NatriX backend + frontend:
   ```bash
   # From project root
   reflex run
   ```
   This starts NatriX on **http://localhost:3000** and the API on **http://localhost:8000**.

2. Start Observatory (in a separate terminal):
   ```bash
   cd natrix/observatory
   npm run dev
   ```

3. Open **http://localhost:3000/observability** to see Observatory embedded in NatriX.

Both servers must be running simultaneously. They communicate via:
- **Socket.IO** (Observatory <-> Backend on :8000)
- **postMessage** (NatriX host <-> Observatory iframe)

## Testing with Simulated Events

A test script simulates a realistic multi-agent scenario:

```bash
# Requires the 'requests' package
pip install requests

# Run the simulation (backend must be running on :8000)
python test-events.py
```

The script creates:
1. A main agent session
2. Tool events (Read, Grep, Glob, Edit, Write, Bash)
3. Two sub-agent spawns (Explore, Plan)
4. Sub-agent events and completions
5. A test error event
6. Session completion

Watch all 4 views update in real-time as events flow in.

### Custom backend URL

```bash
python test-events.py --url http://localhost:9000
```

## Project Structure

```
src/
  app/              # Next.js app router
    page.tsx        # Main dashboard layout
    layout.tsx      # Root layout (fonts, providers)
    providers.tsx   # Socket.IO + postMessage setup
    globals.css     # Design system + animations
  components/
    shell/          # Layout: KPI bar, nav, sidebar, timeline strip
    hive/           # Terminal grid view
    constellation/  # Agent graph view
    flow-board/     # Kanban board view
    timeline/       # Gantt timeline view
    ui/             # shadcn/ui primitives
  stores/           # Zustand state management
  lib/              # Socket.IO client, formatters, utils
  types/            # TypeScript interfaces
```

## Port Configuration

| Service      | Port  |
|-------------|-------|
| NatriX      | 3000  |
| Observatory | 3001  |
| Backend API | 8000  |

## Theme Sync

Observatory receives theme (dark/light) and language (en/he) from the NatriX host via `postMessage`. RTL layout is supported when language is Hebrew.
