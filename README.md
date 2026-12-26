# Terminal Buffer

Terminals are stateful because the same character stream can overwrite a line, wrap it or move the cursor. This emulator focuses on that relationship between input, viewport and history.

[![Tests](https://github.com/Ykpern/terminal-buffer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/terminal-buffer/actions/workflows/tests.yml)

## The cursor does not own scrollback

The screen model consumes text chunks and exposes current rows and cursor state. The scrollback engine keeps bounded line history in a deque; carriage returns reset the column, newlines append a row and printable characters overwrite or extend the line. Paging selects a viewport without discarding prior rows.

A carriage return overwrites from column zero rather than appending another row. Separating bounded history from the current viewport lets paging reveal old rows without changing the incoming stream.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`terminal_screen.py`](terminal_screen.py) | Replay cursor and screen updates | `Screen` |
| [`screen_replay.py`](screen_replay.py) | Visible rows and cursor state (scenario orchestration) | `base_run`, `run` |
| [`scrollback_engine.py`](scrollback_engine.py) | Maintain scrollback history | `Scrollback`, `analyze` |

## Wrapping, scrolling and carriage return

A five-column, two-row terminal receives `hello`, a wrapped exclamation mark, `abc`, and a carriage return followed by X. The visible rows end at `!` and `Xbc`, with `hello` retained in history.

`width` and `height` define the viewport; `chunks` contains text including newline and carriage-return characters.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Final core screen | `["!    ", "Xbc  "]` | `screen` |
| Viewport from the scrollback model | `["!", "Xbc"]` | `engineering_analysis.visible` |
| Retained non-visible rows | `["hello"]` | `engineering_analysis.history` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/terminal-buffer.git
cd terminal-buffer
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Feed a long line, newline and carriage return. Compare the resulting viewport with the retained scrollback.

## Model assumptions and limits

This is not an ANSI/VT terminal emulator and does not implement all escape sequences, Unicode display widths or process attachment.

## Algorithm verification

[`test_scrollback_engine.py`](test_scrollback_engine.py) checks the sample invariants, including:

```python
self.assertEqual(report['visible'][-1], 'Xbc')
self.assertTrue(report['history'])
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_terminal_screen.py
python test_screen_replay.py
python test_server.py
python test_scrollback_engine.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
