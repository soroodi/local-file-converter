# مبدل فایل محلی

> **یک جایگزین کاملاً آفلاین، خصوصی و محلی برای CloudConvert.**  
> فایل را رها کن، نوعش خودکار تشخیص داده می‌شود، فرمت مقصد را انتخاب کن و تبدیل کن — همه‌چیز روی سیستم خودت اجرا می‌شود. بدون آپلود، بدون ثبت‌نام، بدون تلمتری، و حتی با اینترنت قطع هم کار می‌کند.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)](#پیش‌نیازها)
[![Offline](https://img.shields.io/badge/Offline-100%25-15b371)](#حریم-خصوصی--آفلاین)
[![License](https://img.shields.io/badge/License-MIT-635bff)](#مجوز)

![اسکرین‌شات مبدل فایل محلی](docs/screenshot.jpg)

[English](README.md) · **فارسی**

---

## فهرست مطالب

- [امکانات](#امکانات)
- [فرمت‌های پشتیبانی‌شده](#فرمت‌های-پشتیبانی‌شده)
- [موتورهای تبدیل](#موتورهای-تبدیل)
- [پیش‌نیازها](#پیش‌نیازها)
- [نصب](#نصب)
- [نحوهٔ استفاده](#نحوهٔ-استفاده)
- [معماری](#معماری)
- [API محلی](#api-محلی)
- [افزودن فرمت جدید](#افزودن-فرمت-جدید)
- [ساختار پروژه](#ساختار-پروژه)
- [عیب‌یابی](#عیب‌یابی)
- [حریم خصوصی و آفلاین](#حریم-خصوصی--آفلاین)
- [مجوز](#مجوز)

---

## امکانات

- 🔍 **تشخیص خودکار نوع فایل** با امضای باینری (magic bytes)، بررسی محتوای کانتینر (ZIP / OLE2) و پسوند.
- 🎯 **۱۲۶ فرمت** در کاتالوگ و **۳٬۱۹۶ جفت تبدیل** (مبدأ → مقصد).
- ⭐ **اول فرمت‌های پرکاربرد** — هر فایل چند مقصد رایج را به‌صورت چیپ نشان می‌دهد؛ دکمهٔ **«فرمت‌های بیشتر»** همهٔ مقصدهای ممکن را گروه‌بندی‌شده و قابل‌جست‌وجو نمایش می‌دهد.
- 🗂️ **چند فایل هم‌زمان** — با کشیدن‌ورهاکردن یا انتخاب چندتایی؛ هر فایل فرمت مقصد مستقل خودش را دارد.
- 📦 **دانلود تکی یا یکجا در ZIP** — همهٔ خروجی‌ها با JSZip به‌صورت محلی در مرورگر در یک فایل ZIP بسته‌بندی می‌شوند.
- 🌐 **رابط دوزبانه** — انگلیسی و فارسی با RTL/LTR خودکار.
- 🎨 **تم روشن / تاریک** با ذخیرهٔ انتخاب کاربر.
- 🧩 **موتورهای افزونه‌ای** — Pillow، FFmpeg، PyMuPDF، openpyxl، fontTools، svglib، LibreOffice و… موتورهای در دسترس نبودن خودکار غیرفعال می‌شوند.
- 📴 **۱۰۰٪ آفلاین** — سرور فقط با کتابخانهٔ استاندارد پایتون نوشته شده و همهٔ دارایی‌ها (از جمله کتابخانهٔ ZIP) محلی سرو می‌شوند.
- 🔒 **خصوصی** — هیچ چیزی از کامپیوترت خارج نمی‌شود.
- 🖥️ **برنامهٔ ویندوزی** — همان UI وب‌محور به‌صورت یک پنجرهٔ بومی با `LocalFileConverter.exe` و یک installer تک‌کاربره (پایین‌تر را ببین).
- ⬇️ **نصب موتور از داخل برنامه** — موتورهای اختیاری غایب (LibreOffice، FFmpeg) از پاپ‌آپ Engines با نمایش پیشرفت زنده دانلود و نصب می‌شوند؛ بدون نیاز به ادمین.

---

## فرمت‌های پشتیبانی‌شده

کاتالوگ شامل ۱۲۶ فرمت در ۱۴ دسته است. رابط کاربری فقط مقصدهایی را نشان می‌دهد که برای فایل تشخیص‌داده‌شده واقعاً قابل تولید باشند.

| دسته | فرمت‌ها |
|---|---|
| **تصویر** | JPG, PNG, GIF, WebP, BMP, TIFF, ICO, TGA, PCX, PPM/PGM/PBM, DDS, AVIF, JPEG 2000, PSD, HDR, EXR, QOI, SGI, XBM, XPM, FITS, DICOM, HEIC, SVG |
| **صدا** | MP3, AAC, M4A, OGG, Opus, WAV, FLAC, WMA, AC3, AIFF, AU, AMR, M4B, APE, MP2, MKA, CAF, WV, RA, DTS, EAC3 |
| **ویدیو** | MP4, M4V, MKV, WebM, AVI, MOV, WMV, FLV, MPG/MPEG, TS/M2TS, 3GP, OGV, VOB, RM, ASF, DV, MXF, Y4M, GIF |
| **اسناد** | PDF, DOC, DOCX, ODT, RTF, TXT, HTML, Markdown, reStructuredText, LaTeX, DjVu |
| **صفحه‌گسترده** | XLS, XLSX, ODS, CSV, TSV |
| **ارائه** | PPT, PPTX, ODP |
| **کتاب الکترونیکی** | EPUB, MOBI, AZW3, FB2, LIT, PDB |
| **آرشیو** | ZIP, TAR, GZ, TGZ, BZ2, TBZ2, XZ, TXZ, LZMA, 7Z, RAR, ZST, LZ4, CAB, ISO |
| **داده** | JSON, JSONL, YAML, XML, TOML, INI, Properties, SQL, CSV, TSV |
| **فونت** | TTF, OTF, WOFF, WOFF2, EOT |
| **وکتور** | SVG, EPS, AI |
| **کدگذاری** | Base64, Hex, باینری |

> بعضی فرمت‌ها فقط ورودی هستند (موتوری برای نوشتنشان وجود ندارد) اما در صورت پشتیبانی موتور، به‌عنوان **ورودی** کار می‌کنند.

---

## موتورهای تبدیل

| موتور | چه می‌کند | وابستگی |
|---|---|---|
| **Pillow** (`image`) | تصویر ↔ تصویر، تصویر → PDF، تغییر اندازه/چرخش/ترکیب شفافیت | `Pillow` |
| **FFmpeg** (`media`) | صدا ↔ صدا، ویدیو ↔ ویدیو، استخراج صدا، گرفتن فریم، تصویر → ویدیو، ویدیو → GIF | FFmpeg در `tools/ffmpeg` یا `PATH` |
| **PDF** (`pdf`) | PDF ↔ متن/HTML/تصویر، چرخش/استخراج/فشرده‌سازی صفحه، تصویر و متن → PDF | `pypdf`, `pymupdf`, `reportlab` |
| **صفحه‌گسترده** (`spreadsheet`) | XLSX ↔ CSV/TSV/JSON/HTML/TXT/XML | `openpyxl` |
| **داده و متن** (`data`) | JSON ↔ YAML ↔ XML ↔ TOML ↔ INI ↔ Properties ↔ JSONL ↔ CSV ↔ TSV، Markdown ↔ HTML ↔ TXT | استاندارد + `PyYAML`, `markdown`, `beautifulsoup4` |
| **کتاب الکترونیکی** (`ebook`) | EPUB ↔ HTML/TXT/Markdown | استاندارد |
| **آرشیو** (`archive`) | تبدیل ZIP/TAR/GZ/BZ2/XZ/LZMA/7z و فشرده‌سازی هر فایل به ZIP/GZ/BZ2/XZ | استاندارد + `py7zr` |
| **فونت** (`font`) | TTF ↔ OTF ↔ WOFF ↔ WOFF2 | `fonttools`, `brotli` |
| **SVG** (`svg`) | SVG → PNG/JPG/PDF | `svglib`, `pymupdf` |
| **Base64 / Hex** (`encode`) | کدگذاری/رمزگشایی Base64 و هگز | استاندارد |
| **LibreOffice** (`office`) | DOC/DOCX/ODT/RTF، XLS/XLSX/ODS، PPT/PPTX/ODP، EPUB → PDF و بین هم | نصب محلی LibreOffice |

موتوری که وابستگی‌اش را پیدا نکند خودش را **غیرفعال** اعلام می‌کند و بقیهٔ برنامه بدون مشکل کار می‌کند.

---

## پیش‌نیازها

- **ویندوز ۱۰/۱۱** (اسکریپت‌ها PowerShell هستند؛ خود برنامهٔ پایتون چندسکویی است).
- **پایتون ۳٫۱۱ به بالا** (تست‌شده روی ۳٫۱۵).
- اختیاری: **FFmpeg** (با `setup.ps1` دانلود می‌شود) و **LibreOffice** (برای اسناد آفیس).

---

## نصب

```powershell
git clone https://github.com/soroodi/local-file-converter.git
cd local-file-converter
```

### ۱) نصب یک‌مرحله‌ای (پیشنهادی)

وابستگی‌های پایتون نصب و FFmpeg استاتیک داخل `tools/ffmpeg` دانلود می‌شود:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

### ۲) فعال‌سازی موتور آفیس (اختیاری، حدود ۳۶۰ مگابایت)

نصب LibreOffice **بدون نیاز به دسترسی ادمین** با استخراج محلی MSI رسمی:

```powershell
powershell -ExecutionPolicy Bypass -File install_libreoffice.ps1
```

یا نصب سیستمی از طریق winget (نیاز به ادمین/UAC):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -InstallLibreOffice
```

پس از نصب، یک‌بار برنامه را دوباره اجرا کن تا موتور آفیس فعال شود.

### نصب دستی

```powershell
python -m pip install -r requirements.txt
```

سپس `ffmpeg.exe` را در `tools\ffmpeg\bin\` بگذار یا مطمئن شو `ffmpeg` روی `PATH` است.

---

## برنامهٔ ویندوزی (exe + installer)

همین رابط وب‌محور را می‌توان به‌صورت یک برنامهٔ بومی ویندوز بسته‌بندی کرد:

- **`LocalFileConverter.exe`** — سرور محلی را اجرا و UI را در یک پنجرهٔ **Edge در حالت app** (بدون نوار آدرس، WebView-based) باز می‌کند. با بستن پنجره، سرور هم متوقف می‌شود.
- **`LocalFileConverter-Setup-1.2.0.exe`** — installer تک‌کاربره که **به دسترسی ادمین نیاز ندارد**. در `%LOCALAPPDATA%\Programs\LocalFileConverter` نصب می‌کند، شورت‌کات دسکتاپ و منوی استارت می‌سازد، Uninstaller ثبت می‌کند و FFmpeg را هم داخلش دارد تا تبدیل صدا/ویدیو از همان اول کار کند.

### ساخت دستی

```powershell
python -m pip install pyinstaller
python build\make_icon.py
powershell -ExecutionPolicy Bypass -File build\build_exe.ps1        # -> dist\LocalFileConverter\
powershell -ExecutionPolicy Bypass -File build\build_installer.ps1  # -> dist\LocalFileConverter-Setup-1.2.0.exe
```

`build_installer.ps1` به **Inno Setup 6** نیاز دارد (`ISCC.exe` در `build_tools\InnoSetup` یا روی `PATH`).

نکته‌ها:

- رابط کاربری ۱۰۰٪ وب‌محور می‌ماند: پوشهٔ `web/` داخل برنامه بسته‌بندی و از `127.0.0.1` سرو می‌شود.
- FFmpeg هنگام ساخت installer کنار exe قرار می‌گیرد (`tools\ffmpeg\bin\ffmpeg.exe`).
- **موتورهای اختیاریِ غایب را می‌توان از داخل خود برنامه نصب کرد:** پاپ‌آپ **Engines** را باز کن و کنار LibreOffice (یا FFmpeg) روی **Install** بزن. برنامه آن را با نوار پیشرفت زنده دانلود و به‌صورت محلی در `%LOCALAPPDATA%\LocalFileConverter\tools` نصب می‌کند — بدون نیاز به دسترسی ادمین. LibreOffice به‌خاطر حجم زیاد داخل installer نیست.
- **نسخهٔ وب‌محور (بدون exe و بدون SmartScreen):** installer علاوه بر برنامهٔ اصلی، سورس پایتون را در پوشهٔ `web\` کپی می‌کند و یک شورت‌کات **Local File Converter (Web)** می‌سازد (و فایل `run_web.bat` کنار exe قرار می‌گیرد). این نسخه سرور محلی را اجرا و UI را در مرورگر پیش‌فرض باز می‌کند و به پایتون ۳٫۱۱+ نیاز دارد (وابستگی‌ها در نخستین اجرا خودکار نصب می‌شوند). در صفحهٔ Releases یک فایل مستقل `LocalFileConverter-Web-1.2.0.zip` هم برای همین حالت قرار دارد.
- اجرای `LocalFileConverter.exe --web` هم UI را به‌جای پنجرهٔ برنامه در مرورگر پیش‌فرض باز می‌کند.
- داده‌های موقت و لاگ برنامه در `%LOCALAPPDATA%\LocalFileConverter` ذخیره می‌شوند.

---

## نحوهٔ استفاده

```bat
run.bat
```

یا

```powershell
python app.py
```

مرورگر خودکار روی **http://127.0.0.1:8765/** باز می‌شود.

گزینه‌ها:

```powershell
python app.py --port 9000 --no-browser
```

### مراحل

1. یک یا **چند فایل** را روی ناحیهٔ رهاکردن بکش (یا کلیک کن و انتخاب کن).
2. نوع هر فایل خودکار تشخیص داده می‌شود و **فرمت‌های پرکاربرد** آن به‌صورت چیپ نمایش داده می‌شوند.
3. یک چیپ انتخاب کن، یا روی **«فرمت‌های بیشتر»** بزن تا همهٔ مقصدهای ممکن را با جست‌وجو ببینی.
4. هر زمان خواستی با **«افزودن فایل بیشتر»** فایل جدید اضافه کن.
5. تیک **«ترکیب نتایج در یک ZIP»** را نگه دار تا همه در یک آرشیو دانلود شوند، یا بردار تا تکی دانلود شوند.
6. روی **تبدیل کن** بزن؛ نتیجه خودکار دانلود می‌شود و هر ردیف هم دکمهٔ دانلود تکی دارد.
7. از نوار پایین برای تغییر **تم** (☀️/🌙)، **زبان** (EN/فا) یا باز کردن پاپ‌آپ **موتورها** استفاده کن.

---

## معماری

```
بایت‌های فایل ──► detect.py ──► شناسهٔ فرمت (مثلاً "jpg")
                                     │
                                     ▼
                        registry.targets(fmt)  ◄── هر موتور اعلام می‌کند
                                     │              چه چیزی را می‌خواند/می‌نویسد
                                     ▼
                       UI چیپ‌های پرکاربرد + «فرمت‌های بیشتر» را نشان می‌دهد
                                     │
                          کاربر فرمت مقصد را انتخاب می‌کند
                                     ▼
                 registry.find_engine(src, dst).convert(...)
                                     │
                                     ▼
                          فایل تبدیل‌شده (دانلود / ZIP)
```

- **`converter/formats.py`** — کاتالوگ فرمت‌ها: شناسه، پسوند، MIME، دسته و نام‌های جایگزین.
- **`converter/detect.py`** — امضای باینری، تشخیص RIFF/ISO/MP4/MPEG-TS، بررسی محتوای ZIP (docx/xlsx/pptx/odt/epub)، تشخیص OLE2 و پسوند.
- **`converter/engines/`** — موتورهای مستقل که هرکدام `input_formats()`، `output_formats()`، `targets_for()` و `convert()` را پیاده می‌کنند.
- **`converter/registry.py`** — همهٔ موتورها را جمع می‌کند، گراف تبدیل را برای هر فرمت مبدأ می‌سازد و هنگام تبدیل اولین موتور توانمند (بر اساس اولویت) را انتخاب می‌کند.
- **`server.py`** — یک `ThreadingHTTPServer` فقط با کتابخانهٔ استاندارد. فایل به‌صورت بدنهٔ خام درخواست ارسال می‌شود، پس نه پارسر multipart لازم است نه فریم‌ورک.
- **`web/`** — اپ تک‌صفحه‌ای بدون وابستگی (`index.html`, `style.css`, `app.js`, `i18n.js`) به‌همراه `vendor/jszip.min.js` محلی برای ساخت آفلاین ZIP.

---

## API محلی

سرور یک API کوچک محلی هم دارد:

| متد | مسیر | توضیح |
|---|---|---|
| `GET` | `/api/health` | `{"status": "ok"}` |
| `GET` | `/api/formats` | کاتالوگ فرمت‌ها، دسته‌ها و وضعیت موتورها |
| `GET` | `/api/engines` | در دسترس بودن موتورها |
| `POST` | `/api/detect?filename=NAME` | بدنه = بایت‌های خام فایل. فرمت تشخیص‌داده‌شده + همهٔ مقصدها |
| `POST` | `/api/convert?filename=NAME&target=FMT&options={}` | بدنه = بایت‌های خام فایل. فایل تبدیل‌شده را برمی‌گرداند |

نمونه:

```powershell
curl.exe -X POST --data-binary "@photo.jpg" "http://127.0.0.1:8765/api/detect?filename=photo.jpg"
curl.exe -o photo.webp -X POST --data-binary "@photo.jpg" "http://127.0.0.1:8765/api/convert?filename=photo.jpg&target=webp&options=%7B%22quality%22%3A80%7D"
```

کلیدهای رایج `options`: `quality`, `width`, `height`, `background`, `dpi`, `rotate`, `page`, `pages`, `compress`, `sheet`, `resolution`, `video_bitrate`, `audio_bitrate`, `crf`, `framerate`, `start`, `duration`, `scale`.

---

## افزودن فرمت جدید

- **تصویر:** اگر Pillow پشتیبانی کند خودکار اضافه می‌شود — فقط یک رکورد در `converter/formats.py` اضافه کن.
- **صدا / ویدیو:** فرمت را با دستهٔ `audio` یا `video` در `formats.py` تعریف کن؛ FFmpeg خودکار پشتیبانی می‌کند.
- **سایر:** در `converter/engines/` از `BaseEngine` ارث‌بری کن، `convert()` را پیاده کن و در `converter/engines/__init__.py` ثبتش کن.

---

## ساختار پروژه

```
Converter/
├─ app.py                     # نقطهٔ ورود: اجرای سرور + باز کردن پنجرهٔ برنامه
├─ paths.py                   # مسیرهای حالت سورس و حالت frozen (PyInstaller)
├─ installer.py               # دانلود/نصب درخواستی LibreOffice و FFmpeg
├─ server.py                  # سرور HTTP و API (فقط استاندارد)
├─ setup.ps1                  # نصب وابستگی‌ها + دانلود FFmpeg
├─ install_libreoffice.ps1    # نصب محلی LibreOffice (بدون ادمین)
├─ run.bat                    # اجرا با دوبار کلیک
├─ run_web.bat                # اجرای نسخهٔ وب‌محور (پایتون + مرورگر پیش‌فرض)
├─ requirements.txt
├─ LICENSE
├─ README.md · README.fa.md
├─ assets/
│  └─ icon.ico · icon.png     # آیکون برنامه
├─ build/
│  ├─ make_icon.py            # ساخت آیکون
│  ├─ build_exe.ps1           # بیلد PyInstaller -> dist\LocalFileConverter
│  ├─ installer.iss           # اسکریپت Inno Setup (exe + نسخهٔ وب)
│  ├─ build_installer.ps1     # ساخت installer -> dist\*.exe
│  └─ build_web_zip.ps1       # ساخت zip مستقل نسخهٔ وب -> dist\LocalFileConverter-Web-*.zip
├─ docs/
│  └─ screenshot.jpg
├─ converter/
│  ├─ formats.py              # کاتالوگ فرمت‌ها و دسته‌ها
│  ├─ detect.py               # تشخیص نوع فایل
│  ├─ registry.py             # رجیستری موتورها و گراف تبدیل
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
│  └─ vendor/jszip.min.js     # ساخت آفلاین ZIP
└─ tools/                     # هنگام نصب دانلود می‌شود (در گیت نیست)
   ├─ ffmpeg/
   └─ libreoffice/
```

---

## عیب‌یابی

| مشکل | راه‌حل |
|---|---|
| موتور FFmpeg غیرفعال است | `setup.ps1` را اجرا کن یا `ffmpeg.exe` را در `tools\ffmpeg\bin\` بگذار |
| موتور LibreOffice غیرفعال است | `install_libreoffice.ps1` را اجرا کن و برنامه را دوباره باز کن |
| پورت اشغال است | `python app.py --port 9000` |
| تبدیل PDF → تصویر خطا می‌دهد | `python -m pip install pymupdf` |
| تبدیل SVG → PNG خطا می‌دهد | `python -m pip install pymupdf svglib` |
| زبان/تم اول اشتباه است | ترجیح ذخیره‌شده را در مرورگر پاک کن (یا پنجرهٔ ناشناس باز کن) |

---

## حریم خصوصی و آفلاین

- سرور فقط روی `127.0.0.1` گوش می‌دهد.
- بدون آنالیتیکس، بدون تلمتری، بدون درخواست خارجی در زمان اجرا.
- همهٔ دارایی‌های فرانت‌اند — از جمله JSZip — از پوشهٔ محلی `web/` سرو می‌شوند.
- فقط `setup.ps1` و `install_libreoffice.ps1` برای دانلود ابزارهای اختیاری به اینترنت نیاز دارند.

---

## مجوز

[MIT](LICENSE) © soroodi

ابزارهای شخص ثالث مجوز خودشان را دارند (FFmpeg با GPL/LGPL، LibreOffice با MPL و بسته‌های پایتون فهرست‌شده در `requirements.txt`).
