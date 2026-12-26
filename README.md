# Terminal Buffer

[![Tests](https://github.com/Ykpern/terminal-buffer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/terminal-buffer/actions/workflows/tests.yml)

Terminals are stateful because the same character stream can overwrite a line, wrap it or move the cursor. This emulator focuses on that relationship between input, viewport and history.

## How it works

The screen model consumes text chunks and exposes current rows and cursor state. The scrollback engine keeps bounded line history in a deque; carriage returns reset the column, newlines append a row and printable characters overwrite or extend the line. Paging selects a viewport without discarding prior rows.

### Character stream and scrollback

The scrollback engine interprets the stream one character at a time and keeps bounded rows separate from viewport selection.

```mermaid
flowchart TD
    A["Viewport size and text chunks"] --> B{"Next character?"}
    B -->|No| J["Select last visible rows"]
    B -->|Yes| C{"Character kind"}
    C -->|Newline| D["Append new row and reset column"]
    C -->|Carriage return| E["Reset cursor column"]
    C -->|Printable| F{"Cursor reached width?"}
    C -->|Other control| B
    F -->|Yes| G["Append wrapped row"]
    F -->|No| H["Write or overwrite character"]
    G --> H
    H --> I["Advance cursor column"]
    I --> B
    D --> B
    E --> B
    J --> K["Report viewport and retained scrollback"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/terminal-buffer.git
cd terminal-buffer
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`width` and `height` define the viewport; `chunks` contains text including newline and carriage-return characters.

| Field | Shape in the fixture |
| --- | --- |
| `width` | integer |
| `height` | integer |
| `chunks` | array (4 items; string) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "width": 5,
  "height": 2,
  "chunks": [
    "hello",
    "!\n",
    "abc",
    "\rX"
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `screen` | Final core screen | `["!    ", "Xbc  "]` |
| `engineering_analysis.visible` | Viewport from the scrollback model | `["!", "Xbc"]` |
| `engineering_analysis.history` | Retained non-visible rows | `["hello"]` |

The `engineering_analysis` section comes from `scrollback_engine.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Feed a long line, newline and carriage return. Compare the resulting viewport with the retained scrollback.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`terminal_screen.py`](terminal_screen.py) | Replay cursor and screen updates. |
| [`screen_replay.py`](screen_replay.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`scrollback_engine.py`](scrollback_engine.py) | Maintain scrollback history. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `scrollback_engine.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_scrollback_engine.py`](test_scrollback_engine.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['visible'][-1], 'Xbc')
self.assertTrue(report['history'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_terminal_screen.py
python test_screen_replay.py
python test_server.py
python test_scrollback_engine.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is not an ANSI/VT terminal emulator and does not implement all escape sequences, Unicode display widths or process attachment.
