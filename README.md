# Local File Converter

> **A fully offline, private, local alternative to CloudConvert.**  
> Drop files, let it detect the type, pick a target format, convert — everything runs on your machine. No uploads, no accounts, no telemetry, and it works with the internet disconnected.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)](#requirements)
[![Offline](https://img.shields.io/badge/Offline-100%25-15b371)](#privacy--offline)
[![License](https://img.shields.io/badge/License-MIT-635bff)](#license)

![Local File Converter screenshot](docs/screenshot.jpg)

**English** · [فارسی](README.fa.md)

---

## Table of Contents

- [Features](#features)
- [Supported formats](#supported-formats)
- [Conversion engines](#conversion-engines)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [How it works](#how-it-works)
- [HTTP API](#http-api)
- [Adding a new format](#adding-a-new-format)
- [Project structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Privacy & offline](#privacy--offline)
- [License](#license)

---

## Features

- 🔍 **Automatic file detection** using magic bytes, container inspection (ZIP / OLE2) and an extension fallback.
- 🎯 **126 formats** in the catalog and **3,196 source → target conversion pairs**.
- ⭐ **Popular formats first** — every file shows a few common targets as chips; the **More formats** dialog exposes every achievable target, grouped by category and searchable.
- 🗂️ **Multi-file workflow** — drag & drop or pick several files at once; each file has its own target format.
- 📦 **Download results** individually or **combine everything into a single ZIP** (built locally in the browser with JSZip).
- 🌐 **Bilingual UI** — English and Persian with automatic RTL/LTR.
- 🎨 **Dark / light theme** with your choice remembered.
- 🧩 **Pluggable engines** — Pillow, FFmpeg, PyMuPDF, openpyxl, fontTools, svglib, LibreOffice and more. Unavailable engines are disabled gracefully.
- 📴 **100% offline** — the server uses only the Python standard library, and every asset (including the ZIP library) is served locally.
- 🔒 **Private** — nothing ever leaves your computer.
- 🖥️ **Windows desktop app** — the same web UI packaged as a native app window with `LocalFileConverter.exe` and a per-user installer (see below).
- ⬇️ **In-app engine installer** — missing optional engines (LibreOffice, FFmpeg) can be downloaded and installed from the Engines popup with live progress, no admin rights needed.

---

## Supported formats

The catalog contains 126 formats across 14 categories. The UI only offers targets that are actually achievable for the detected source file.

| Category | Formats |
|---|---|
| **Image** | JPG, PNG, GIF, WebP, BMP, TIFF, ICO, TGA, PCX, PPM/PGM/PBM, DDS, AVIF, JPEG 2000, PSD, HDR, EXR, QOI, SGI, XBM, XPM, FITS, DICOM, HEIC, SVG |
| **Audio** | MP3, AAC, M4A, OGG, Opus, WAV, FLAC, WMA, AC3, AIFF, AU, AMR, M4B, APE, MP2, MKA, CAF, WV, RA, DTS, EAC3 |
| **Video** | MP4, M4V, MKV, WebM, AVI, MOV, WMV, FLV, MPG/MPEG, TS/M2TS, 3GP, OGV, VOB, RM, ASF, DV, MXF, Y4M, GIF |
| **Documents** | PDF, DOC, DOCX, ODT, RTF, TXT, HTML, Markdown, reStructuredText, LaTeX, DjVu |
| **Spreadsheets** | XLS, XLSX, ODS, CSV, TSV |
| **Presentations** | PPT, PPTX, ODP |
| **Ebooks** | EPUB, MOBI, AZW3, FB2, LIT, PDB |
| **Archives** | ZIP, TAR, GZ, TGZ, BZ2, TBZ2, XZ, TXZ, LZMA, 7Z, RAR, ZST, LZ4, CAB, ISO |
| **Data** | JSON, JSONL, YAML, XML, TOML, INI, Properties, SQL, CSV, TSV |
| **Fonts** | TTF, OTF, WOFF, WOFF2, EOT |
| **Vector** | SVG, EPS, AI |
| **Encoding** | Base64, Hex, binary |

> Some formats are read-only (no engine can write them). Those still work as **inputs** when a suitable engine supports them.

---

## Conversion engines

| Engine | What it does | Dependency |
|---|---|---|
| **Pillow** (`image`) | Images ↔ images, image → PDF, resize / rotate / flatten alpha | `Pillow` |
| **FFmpeg** (`media`) | Audio ↔ audio, video ↔ video, extract audio, grab frames, image → video, video → GIF | FFmpeg build in `tools/ffmpeg` or on `PATH` |
| **PDF** (`pdf`) | PDF ↔ text / HTML / images, rotate / extract / compress pages, images and text → PDF | `pypdf`, `pymupdf`, `reportlab` |
| **Spreadsheets** (`spreadsheet`) | XLSX ↔ CSV / TSV / JSON / HTML / TXT / XML | `openpyxl` |
| **Data & text** (`data`) | JSON ↔ YAML ↔ XML ↔ TOML ↔ INI ↔ Properties ↔ JSONL ↔ CSV ↔ TSV, Markdown ↔ HTML ↔ TXT | stdlib + `PyYAML`, `markdown`, `beautifulsoup4` |
| **Ebooks** (`ebook`) | EPUB ↔ HTML / TXT / Markdown | stdlib |
| **Archives** (`archive`) | ZIP / TAR / GZ / BZ2 / XZ / LZMA / 7z conversions; compress any file into ZIP/GZ/BZ2/XZ | stdlib + `py7zr` |
| **Fonts** (`font`) | TTF ↔ OTF ↔ WOFF ↔ WOFF2 | `fonttools`, `brotli` |
| **SVG** (`svg`) | SVG → PNG / JPG / PDF | `svglib`, `pymupdf` |
| **Base64 / Hex** (`encode`) | Encode / decode Base64 and hexadecimal | stdlib |
| **LibreOffice** (`office`) | DOC/DOCX/ODT/RTF, XLS/XLSX/ODS, PPT/PPTX/ODP, EPUB → PDF and between each other | Local LibreOffice installation |

Engines that cannot find their dependency report themselves as **unavailable**; the rest of the app keeps working.

---

## Requirements

- **Windows 10/11** (the helper scripts are PowerShell; the Python app itself is cross-platform).
- **Python 3.11+** (tested on Python 3.15).
- Optional: **FFmpeg** (downloaded by `setup.ps1`) and **LibreOffice** (for office documents).

---

## Installation

```powershell
git clone https://github.com/soroodi/local-file-converter.git
cd local-file-converter
```

### 1. One-shot setup (recommended)

Installs the Python dependencies and downloads a static FFmpeg build into `tools/ffmpeg`:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

### 2. Enable the Office engine (optional, ~360 MB)

Install LibreOffice **without administrator rights** by extracting the official MSI locally:

```powershell
powershell -ExecutionPolicy Bypass -File install_libreoffice.ps1
```

…or install it system-wide via winget (needs admin / UAC):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -InstallLibreOffice
```

Restart the app once afterwards so the Office engine is picked up.

### Manual install

```powershell
python -m pip install -r requirements.txt
```

Then either put an `ffmpeg.exe` under `tools\ffmpeg\bin\` or make sure `ffmpeg` is on your `PATH`.

---

## Windows desktop app (exe + installer)

The same web-based UI can be packaged as a native Windows application:

- **`LocalFileConverter.exe`** — starts the local server and opens the UI in a chromeless **Edge app window** (WebView-based). Closing the window stops the server.
- **`LocalFileConverter-Setup-1.2.0.exe`** — per-user installer that needs **no administrator rights**. It installs to `%LOCALAPPDATA%\Programs\LocalFileConverter`, creates Desktop and Start Menu shortcuts, registers an uninstaller, and bundles FFmpeg so audio/video conversion works out of the box.

### Build it yourself

```powershell
python -m pip install pyinstaller
python build\make_icon.py
powershell -ExecutionPolicy Bypass -File build\build_exe.ps1        # -> dist\LocalFileConverter\
powershell -ExecutionPolicy Bypass -File build\build_installer.ps1  # -> dist\LocalFileConverter-Setup-1.2.0.exe
```

`build_installer.ps1` needs **Inno Setup 6** (`ISCC.exe` in `build_tools\InnoSetup` or on `PATH`).

Notes:

- The UI stays 100% web-based: `web/` is bundled inside the app and served from `127.0.0.1`.
- FFmpeg is copied next to the executable (`tools\ffmpeg\bin\ffmpeg.exe`) by the installer build.
- **Missing optional engines can be installed from inside the app:** open the **Engines** popup and press **Install** next to LibreOffice (or FFmpeg). It downloads and installs locally into `%LOCALAPPDATA%\LocalFileConverter\tools` with a live progress bar — no admin rights needed. LibreOffice is not bundled because it is large.
- **Local web version (no .exe, no SmartScreen):** the installer also copies the Python source into `web\` and adds a **Local File Converter (Web)** shortcut (plus `run_web.bat` next to the executable). It starts the local server and opens your default browser. It needs Python 3.11+ (dependencies are installed automatically on first run). The release page also ships a standalone `LocalFileConverter-Web-1.2.0.zip`.
- `LocalFileConverter.exe --web` opens the UI in the default browser instead of the Edge app window.
- Writable data (temporary files, app log) lives in `%LOCALAPPDATA%\LocalFileConverter`.

---

## Usage

```bat
run.bat
```

or

```powershell
python app.py
```

The browser opens automatically at **http://127.0.0.1:8765/**.

Options:

```powershell
python app.py --port 9000 --no-browser
```

### Steps

1. Drag & drop one or **several files** onto the drop zone (or click to pick them).
2. Each file is detected automatically and shows its **most common target formats** as chips.
3. Pick a chip, or press **More formats** to search through every achievable target for that file.
4. Add more files at any time with **Add more files**.
5. Keep **Combine results into one ZIP** checked to receive a single archive, or uncheck it to download results individually.
6. Press **Convert**; the result downloads automatically, and every row also has its own download button.
7. Use the bottom bar to switch the **theme** (☀️/🌙), the **language** (EN/فا), or open the **Engines** popup.

---

## How it works

```
File bytes ──► detect.py ──► format id (e.g. "jpg")
                                  │
                                  ▼
                     registry.targets(fmt)  ◄── every engine declares
                                  │              what it can read/write
                                  ▼
                    UI shows popular chips + "More formats"
                                  │
                     user picks target format
                                  ▼
              registry.find_engine(src, dst).convert(...)
                                  │
                                  ▼
                       converted file (download / ZIP)
```

- **`converter/formats.py`** — the format catalog: ids, extensions, MIME types, categories, aliases.
- **`converter/detect.py`** — magic-byte signatures, RIFF/ISO/MP4/MPEG-TS sniffing, ZIP container inspection (docx/xlsx/pptx/odt/epub), OLE2 refinement and extension fallback.
- **`converter/engines/`** — independent engines, each implementing `input_formats()`, `output_formats()`, `targets_for()`, and `convert()`.
- **`converter/registry.py`** — aggregates all engines, builds the conversion graph per source format and picks the first capable engine (by priority) at conversion time.
- **`server.py`** — a `ThreadingHTTPServer` built only on the standard library. Uploads are sent as the raw request body, so there is no multipart parser and no framework.
- **`web/`** — a dependency-free single-page app (`index.html`, `style.css`, `app.js`, `i18n.js`) plus a locally hosted `vendor/jszip.min.js` for creating ZIP archives offline.

---

## HTTP API

The server also exposes a tiny local JSON/file API:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | `{"status": "ok"}` |
| `GET` | `/api/formats` | Format catalog, categories and engine status |
| `GET` | `/api/engines` | Engine availability |
| `POST` | `/api/detect?filename=NAME` | Body = raw file bytes. Returns detected format + all targets |
| `POST` | `/api/convert?filename=NAME&target=FMT&options={}` | Body = raw file bytes. Returns the converted file |

Example:

```powershell
curl.exe -X POST --data-binary "@photo.jpg" "http://127.0.0.1:8765/api/detect?filename=photo.jpg"
curl.exe -o photo.webp -X POST --data-binary "@photo.jpg" "http://127.0.0.1:8765/api/convert?filename=photo.jpg&target=webp&options=%7B%22quality%22%3A80%7D"
```

Common `options` keys: `quality`, `width`, `height`, `background`, `dpi`, `rotate`, `page`, `pages`, `compress`, `sheet`, `resolution`, `video_bitrate`, `audio_bitrate`, `crf`, `framerate`, `start`, `duration`, `scale`.

---

## Adding a new format

- **Images:** if Pillow supports it, it is picked up automatically — just add a record in `converter/formats.py`.
- **Audio / video:** add the format with category `audio` or `video` in `formats.py`; FFmpeg will handle it automatically.
- **Anything else:** subclass `BaseEngine` in `converter/engines/`, implement `convert()`, and register it in `converter/engines/__init__.py`.

---

## Project structure

```
Converter/
├─ app.py                     # entry point: start server + open app window
├─ paths.py                   # source / frozen (PyInstaller) path helpers
├─ installer.py               # on-demand download/install of LibreOffice & FFmpeg
├─ server.py                  # HTTP server & API (stdlib only)
├─ setup.ps1                  # install Python deps + download FFmpeg
├─ install_libreoffice.ps1    # install LibreOffice locally (no admin)
├─ run.bat                    # double-click launcher
├─ run_web.bat                # run as a local web app (Python + default browser)
├─ requirements.txt
├─ LICENSE
├─ README.md · README.fa.md
├─ assets/
│  └─ icon.ico · icon.png     # application icon
├─ build/
│  ├─ make_icon.py            # generate the icon
│  ├─ build_exe.ps1           # PyInstaller build -> dist\LocalFileConverter
│  ├─ installer.iss           # Inno Setup script (exe + local web version)
│  ├─ build_installer.ps1     # build the installer -> dist\*.exe
│  └─ build_web_zip.ps1       # standalone web zip -> dist\LocalFileConverter-Web-*.zip
├─ docs/
│  └─ screenshot.jpg
├─ converter/
│  ├─ formats.py              # format catalog & categories
│  ├─ detect.py               # file-type detection
│  ├─ registry.py             # engines registry & conversion graph
│  └─ engines/
│     ├─ base.py
│     ├─ image_engine.py      # Pillow
│     ├─ media_engine.py      # FFmpeg
│     ├─ pdf_engine.py        # pypdf / PyMuPDF / reportlab
│     ├─ spreadsheet_engine.py# openpyxl
│     ├─ data_engine.py       # JSON/YAML/XML/CSV/Markdown/HTML…
│     ├─ ebook_engine.py      # EPUB
│     ├─ archive_engine.py    # ZIP/TAR/GZ/BZ2/XZ/7z
│     ├─ encode_engine.py     # Base64 / Hex
│     ├─ font_engine.py       # fontTools
│     ├─ svg_engine.py        # svglib
│     └─ office_engine.py     # LibreOffice
├─ web/
│  ├─ index.html · style.css · app.js · i18n.js
│  └─ vendor/jszip.min.js     # offline ZIP creation
└─ tools/                     # downloaded at setup time (not in git)
   ├─ ffmpeg/
   └─ libreoffice/
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| FFmpeg engine is unavailable | Run `setup.ps1`, or place `ffmpeg.exe` in `tools\ffmpeg\bin\` |
| LibreOffice engine is unavailable | Run `install_libreoffice.ps1`, then restart the app |
| Port already in use | `python app.py --port 9000` |
| PDF → image fails | `python -m pip install pymupdf` |
| SVG → PNG fails | `python -m pip install pymupdf svglib` |
| Wrong language/theme on first open | Clear the saved preference in your browser (or open a private window) |

---

## Privacy & offline

- The server listens on `127.0.0.1` only.
- No analytics, no telemetry, no external requests at runtime.
- All front-end assets — including JSZip — are served from the local `web/` folder.
- Only `setup.ps1` and `install_libreoffice.ps1` need the internet, to download the optional tools.

---

## License

[MIT](LICENSE) © soroodi

Third-party tools keep their own licenses (FFmpeg GPL/LGPL, LibreOffice MPL, and the Python packages listed in `requirements.txt`).
