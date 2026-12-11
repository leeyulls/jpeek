# ⚡ jpeek — Zero-Dependency Streaming JSON / NDJSON / CSV Filter

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-green.svg)](https://www.python.org/)
[![Dependencies: 0](https://img.shields.io/badge/Dependencies-0-brightgreen.svg)](#)
[![Lines: 92](https://img.shields.io/badge/Lines%20of%20Code-92-orange.svg)](#)

**Filter, extract nested keys, and convert massive JSON / NDJSON / CSV streams in a single command — in 92 lines of pure Python with zero third-party dependencies.**

---

## 🧠 Architecture

```mermaid
flowchart LR
    A["Input Stream (File / stdin)"] --> B["Auto-Detect Format (NDJSON / JSON / CSV)"]
    B --> C["Streaming Filter (--where key=val)"]
    C --> D["Nested Extractor (--select a.b.0)"]
    D --> E["Output Formatter (NDJSON / JSON / CSV)"]
```

---

## 🚀 30-Second Quickstart

No `pip install` needed. Just download `jpeek.py` and run:

### 1. Filter 500 errors from massive NDJSON logs & export to CSV
```bash
python jpeek.py logs.ndjson -w status=500 -s timestamp,user.email,path -o csv > errors.csv
```

### 2. Pipe API responses directly from `curl`
```bash
curl -s https://api.example.com/events | python jpeek.py -w env!=dev -n 10 -o json
```

### 3. Extract specific columns from a CSV file as NDJSON
```bash
python jpeek.py users.csv -s id,plan -w plan=pro -o ndjson
```

---

## 📊 Real Benchmark (Measured)

Tested on **100,000 NDJSON records (6.76 MB)** filtering 10,000 matching rows with nested field extraction (`-w status=500 -s id,user.tier`):

| Metric | `jpeek.py` | Typical Pandas Script |
| :--- | :--- | :--- |
| **External Dependencies** | **0 (Stdlib only)** | `pandas`, `numpy` (~100 MB+) |
| **Code Size** | **92 lines (single file)** | Multi-file setup |
| **100k Rows Filter + Extract** | **0.456 sec** | Startup + DataFrame load overhead |
| **Supply-Chain Risk** | **Minimal (Auditable in 1 min)** | Transitive dependency tree |

---

## 🤝 Contributing

Issues and PRs are welcome! Please keep `jpeek.py` **under 100 lines** with **zero external dependencies** and run the test suite before submitting:

```bash
python -m unittest discover -v
```

---

## 🛠️ Looking for More Local Automation? (Pro Suite)

If you love zero-cloud, privacy-first utilities on your work laptop, check out **[Offline Privacy Toolkit](https://jjht7user.gumroad.com/l/yimkud)** — our offline desktop & browser productivity bundle featuring:
- **Image & Screenshot Redactor** (black box / mosaic, runs locally in Chrome/Edge)
- **Text & CSV Cleaner** (mask emails, phone numbers, IDs, card numbers, and prices)
- **Folder Organizer & SHA-256 Duplicate Quarantine** with **1-Click Undo**
