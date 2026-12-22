/* Bilingual (English / Persian) UI strings. */
(function () {
  const STRINGS = {
    en: {
      appTitle: "Local File Converter",
      appSubtitle: "Offline · private · on your machine",
      engines: "Engines",
      theme: "Toggle light / dark theme",
      heroTitle: "Local File Converter",
      heroText: "Files are detected automatically and converted locally. Select several files at once and download them all as a single ZIP.",
      dropTitle: "Drag & drop your files here",
      dropHint: "or click to choose — you can select multiple files",
      addMoreFiles: "Add more files",
      combineZip: "Combine results into one ZIP",
      convert: "Convert",
      convertN: "Convert {n} files",
      convertTo: "Convert to",
      detecting: "Detecting…",
      converting: "Converting…",
      doneFile: "Done",
      download: "Download",
      remove: "Remove",
      failed: "Failed",
      moreFormats: "More formats",
      downloadZip: "Download all (.zip)",
      chooseFormat: "Choose output format",
      searchFormats: "Search formats…",
      popular: "Popular",
      allFormats: "All formats",
      noTargets: "No output format available",
      noMatch: "No matching formats.",
      engine: "Engine",
      engineTitle: "Conversion engine status",
      status: "Status",
      inputs: "Inputs",
      outputs: "Outputs",
      available: "Available",
      unavailable: "Unavailable",
      install: "Install",
      downloading: "Downloading…",
      extracting: "Extracting…",
      finalizing: "Finishing…",
      installFailed: "Install failed",
      retry: "Retry",
      errorGeneric: "Something went wrong.",
      footer: "Runs entirely offline. Powered by Pillow, FFmpeg, LibreOffice and more.",
      "cat.image": "Image",
      "cat.audio": "Audio",
      "cat.video": "Video",
      "cat.document": "Document",
      "cat.spreadsheet": "Spreadsheet",
      "cat.presentation": "Presentation",
      "cat.ebook": "Ebook",
      "cat.archive": "Archive",
      "cat.data": "Data",
      "cat.text": "Text",
      "cat.font": "Font",
      "cat.vector": "Vector",
      "cat.encoding": "Encoding",
      "cat.other": "Other",
    },
    fa: {
      appTitle: "مبدل فایل محلی",
      appSubtitle: "آفلاین · خصوصی · روی سیستم خودت",
      engines: "موتورها",
      theme: "تغییر تم روشن / تاریک",
      heroTitle: "مبدل فایل محلی",
      heroText: "فایل‌ها به‌صورت خودکار تشخیص داده می‌شوند و محلی تبدیل می‌گردند. می‌توانی چند فایل را هم‌زمان انتخاب کنی و همه را در یک فایل ZIP دانلود کنی.",
      dropTitle: "فایل‌ها را اینجا بکشید و رها کنید",
      dropHint: "یا برای انتخاب کلیک کنید — می‌توانید چند فایل را انتخاب کنید",
      addMoreFiles: "افزودن فایل بیشتر",
      combineZip: "ترکیب نتایج در یک فایل ZIP",
      convert: "تبدیل کن",
      convertN: "تبدیل {n} فایل",
      convertTo: "تبدیل به",
      detecting: "در حال تشخیص…",
      converting: "در حال تبدیل…",
      doneFile: "انجام شد",
      download: "دانلود",
      remove: "حذف",
      failed: "ناموفق",
      moreFormats: "فرمت‌های بیشتر",
      downloadZip: "دانلود همه (ZIP)",
      chooseFormat: "انتخاب فرمت خروجی",
      searchFormats: "جست‌وجوی فرمت…",
      popular: "پرکاربرد",
      allFormats: "همهٔ فرمت‌ها",
      noTargets: "فرمت خروجی موجود نیست",
      noMatch: "فرمتی پیدا نشد.",
      engine: "موتور",
      engineTitle: "وضعیت موتورهای تبدیل",
      status: "وضعیت",
      inputs: "ورودی‌ها",
      outputs: "خروجی‌ها",
      available: "فعال",
      unavailable: "غیرفعال",
      install: "نصب",
      downloading: "در حال دانلود…",
      extracting: "در حال استخراج…",
      finalizing: "در حال نهایی‌سازی…",
      installFailed: "نصب ناموفق بود",
      retry: "تلاش دوباره",
      errorGeneric: "مشکلی پیش آمد.",
      footer: "کاملاً آفلاین اجرا می‌شود. با پشتیبانی Pillow، FFmpeg، LibreOffice و بیشتر.",
      "cat.image": "تصویر",
      "cat.audio": "صدا",
      "cat.video": "ویدیو",
      "cat.document": "سند",
      "cat.spreadsheet": "صفحه‌گسترده",
      "cat.presentation": "ارائه",
      "cat.ebook": "کتاب الکترونیکی",
      "cat.archive": "آرشیو",
      "cat.data": "داده",
      "cat.text": "متن",
      "cat.font": "فونت",
      "cat.vector": "وکتور",
      "cat.encoding": "کدگذاری",
      "cat.other": "سایر",
    },
  };

  const I18N = {
    lang: "fa",
    t(key) {
      const table = STRINGS[this.lang] || STRINGS.en;
      return table[key] !== undefined ? table[key] : (STRINGS.en[key] || key);
    },
    setLang(lang) {
      this.lang = STRINGS[lang] ? lang : "en";
      localStorage.setItem("converter.lang", this.lang);
      document.documentElement.lang = this.lang;
      document.documentElement.dir = this.lang === "fa" ? "rtl" : "ltr";
      this.apply();
      document.dispatchEvent(new CustomEvent("langchange"));
    },
    apply() {
      document.querySelectorAll("[data-i18n]").forEach((el) => {
        el.textContent = this.t(el.getAttribute("data-i18n"));
      });
      document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        el.setAttribute("placeholder", this.t(el.getAttribute("data-i18n-placeholder")));
      });
      document.querySelectorAll("[data-i18n-title]").forEach((el) => {
        el.setAttribute("title", this.t(el.getAttribute("data-i18n-title")));
      });
    },
    init() {
      const saved = localStorage.getItem("converter.lang");
      this.lang = saved || "en";
      document.documentElement.lang = this.lang;
      document.documentElement.dir = this.lang === "fa" ? "rtl" : "ltr";
      this.apply();
    },
  };

  window.I18N = I18N;
})();
