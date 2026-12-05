"""
Japanese Word Explorer — Python Desktop App (Tkinter + Standard Library)
No external pip packages required.

Features:
- Search English, Romaji, Hiragana, Katakana, or Kanji
- Filter by All Styles, Hiragana Only, Katakana Only, or Kanji Only
- Loads 7,811 JLPT N5-N1 words from OpenJLPT (https://github.com/evanclan/OpenJLPT)
  with local caching and instant offline starter fallback
- Built-in Romaji -> Hiragana & Katakana converter for custom words
- Personal Study List saved to JSON
- Interactive Quick Quiz mode & Writing Practice Pad
"""

import json
import os
import random
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import urllib.request

# ---------------------------------------------------------------------------
# 1. BUILT-IN STARTER DICTIONARY (Instant offline fallback)
# ---------------------------------------------------------------------------
STARTER_WORDS = [
    {
        "english": "mountain",
        "all_meanings": "mountain",
        "romaji": "yama",
        "hiragana": "やま",
        "katakana": "ヤマ",
        "kanji": "山",
        "level": "N5",
        "example": {
            "kanji": "あの山は高いです。",
            "hiragana": "あのやまはたかいです。",
            "katakana": "アノヤマハタカイデス。",
            "romaji": "Ano yama wa takai desu.",
            "english": "That mountain is tall.",
        },
    },
    {
        "english": "water",
        "all_meanings": "water",
        "romaji": "mizu",
        "hiragana": "みず",
        "katakana": "ミズ",
        "kanji": "水",
        "level": "N5",
        "example": {
            "kanji": "水をください。",
            "hiragana": "みずをください。",
            "katakana": "ミズヲクダサイ。",
            "romaji": "Mizu o kudasai.",
            "english": "Water, please.",
        },
    },
    {
        "english": "sky",
        "all_meanings": "sky",
        "romaji": "sora",
        "hiragana": "そら",
        "katakana": "ソラ",
        "kanji": "空",
        "level": "N5",
        "example": {
            "kanji": "空が青いです。",
            "hiragana": "そらがあおいです。",
            "katakana": "ソラガアオイデス。",
            "romaji": "Sora ga aoi desu.",
            "english": "The sky is blue.",
        },
    },
    {
        "english": "flower",
        "all_meanings": "flower",
        "romaji": "hana",
        "hiragana": "はな",
        "katakana": "ハナ",
        "kanji": "花",
        "level": "N5",
        "example": {
            "kanji": "花が咲きました。",
            "hiragana": "はながさきました。",
            "katakana": "ハナガサキマシタ。",
            "romaji": "Hana ga sakimashita.",
            "english": "The flowers bloomed.",
        },
    },
    {
        "english": "cat",
        "all_meanings": "cat",
        "romaji": "neko",
        "hiragana": "ねこ",
        "katakana": "ネコ",
        "kanji": "猫",
        "level": "N5",
        "example": {
            "kanji": "猫が好きです。",
            "hiragana": "ねこがすきです。",
            "katakana": "ネコガスキデス。",
            "romaji": "Neko ga suki desu.",
            "english": "I like cats.",
        },
    },
    {
        "english": "coffee",
        "all_meanings": "coffee",
        "romaji": "koohii",
        "hiragana": "こーひー",
        "katakana": "コーヒー",
        "kanji": "珈琲",
        "level": "N5",
        "example": {
            "kanji": "コーヒーを飲みます。",
            "hiragana": "こーひーをのみます。",
            "katakana": "コーヒーヲノミマス。",
            "romaji": "Koohii o nomimasu.",
            "english": "I drink coffee.",
        },
    },
    {
        "english": "hello",
        "all_meanings": "hello, good afternoon",
        "romaji": "konnichiwa",
        "hiragana": "こんにちは",
        "katakana": "コンニチハ",
        "kanji": "今日は",
        "level": "N5",
        "example": {
            "kanji": "こんにちは、元気ですか。",
            "hiragana": "こんにちは、げんきですか。",
            "katakana": "コンニチハ、ゲンキデスカ。",
            "romaji": "Konnichiwa, genki desu ka.",
            "english": "Hello, how are you?",
        },
    },
]

OPENJLPT_LEVELS = ["n5", "n4", "n3", "n2", "n1"]
OPENJLPT_BASE = "https://cdn.jsdelivr.net/gh/evanclan/OpenJLPT@main/data/json/vocab"
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
USER_DATA_FILE = os.path.join(DATA_DIR, "japanese_study_data.json")
CACHE_FILE = os.path.join(DATA_DIR, "openjlpt_cache.json")

# ---------------------------------------------------------------------------
# 2. ROMAJI & KANA HELPERS
# ---------------------------------------------------------------------------
ROMAJI_TABLE = [
    ("kya", "きゃ"), ("kyu", "きゅ"), ("kyo", "きょ"),
    ("sha", "しゃ"), ("shu", "しゅ"), ("sho", "しょ"),
    ("cha", "ちゃ"), ("chu", "ちゅ"), ("cho", "ちょ"),
    ("nya", "にゃ"), ("nyu", "にゅ"), ("nyo", "にょ"),
    ("hya", "ひゃ"), ("hyu", "ひゅ"), ("hyo", "ひょ"),
    ("mya", "みゃ"), ("myu", "みゅ"), ("myo", "みょ"),
    ("rya", "りゃ"), ("ryu", "りゅ"), ("ryo", "りょ"),
    ("gya", "ぎゃ"), ("gyu", "ぎゅ"), ("gyo", "ぎょ"),
    ("bya", "びゃ"), ("byu", "びゅ"), ("byo", "びょ"),
    ("pya", "ぴゃ"), ("pyu", "ぴゅ"), ("pyo", "ぴょ"),
    ("ja", "じゃ"), ("ju", "じゅ"), ("jo", "じょ"),
    ("shi", "し"), ("chi", "ち"), ("tsu", "つ"), ("fu", "ふ"),
    ("ka", "か"), ("ki", "き"), ("ku", "く"), ("ke", "け"), ("ko", "こ"),
    ("sa", "さ"), ("su", "す"), ("se", "せ"), ("so", "そ"),
    ("ta", "た"), ("te", "て"), ("to", "と"),
    ("na", "な"), ("ni", "に"), ("nu", "ぬ"), ("ne", "ね"), ("no", "の"),
    ("ha", "は"), ("hi", "ひ"), ("he", "へ"), ("ho", "ほ"),
    ("ma", "ま"), ("mi", "み"), ("mu", "む"), ("me", "め"), ("mo", "も"),
    ("ya", "や"), ("yu", "ゆ"), ("yo", "よ"),
    ("ra", "ら"), ("ri", "り"), ("ru", "る"), ("re", "れ"), ("ro", "ろ"),
    ("wa", "わ"), ("wo", "を"),
    ("ga", "が"), ("gi", "ぎ"), ("gu", "ぐ"), ("ge", "げ"), ("go", "ご"),
    ("za", "ざ"), ("ji", "じ"), ("zu", "ず"), ("ze", "ぜ"), ("zo", "ぞ"),
    ("da", "だ"), ("de", "で"), ("do", "ど"),
    ("ba", "ば"), ("bi", "び"), ("bu", "ぶ"), ("be", "べ"), ("bo", "ぼ"),
    ("pa", "ぱ"), ("pi", "ぴ"), ("pu", "ぷ"), ("pe", "ぺ"), ("po", "ぽ"),
    ("a", "あ"), ("i", "い"), ("u", "う"), ("e", "え"), ("o", "お"),
    ("-", "ー"),
]


def romaji_to_hiragana(text: str) -> str:
    s = text.lower().strip()
    out = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == " ":
            out.append(" ")
            i += 1
            continue
        if i + 1 < len(s) and ch == s[i + 1] and ch in "bcdfghjklmpqrstvwxyz":
            out.append("っ")
            i += 1
            continue
        if ch == "n":
            nxt = s[i + 1] if i + 1 < len(s) else ""
            if not nxt or nxt not in "aiueoyn":
                out.append("ん")
                i += 1
                continue
            if nxt == "n" and (i + 2 >= len(s) or s[i + 2] not in "aiueoy"):
                out.append("ん")
                i += 2
                continue
        matched = False
        for rom, hira in ROMAJI_TABLE:
            if s.startswith(rom, i):
                out.append(hira)
                i += len(rom)
                matched = True
                break
        if not matched:
            out.append(ch)
            i += 1
    return "".join(out)


def katakana_to_hiragana(text: str) -> str:
    return "".join(
        chr(ord(ch) - 0x60) if "\u30A1" <= ch <= "\u30F6" else ch
        for ch in text
    )


def hiragana_to_katakana(text: str) -> str:
    return "".join(
        chr(ord(ch) + 0x60) if "\u3041" <= ch <= "\u3096" else ch
        for ch in text
    )


def normalize_openjlpt_item(item: dict) -> dict:
    meanings = item.get("meanings") or ["—"]
    raw_reading = item.get("reading") or item.get("word") or ""
    hira = katakana_to_hiragana(raw_reading)
    kata = hiragana_to_katakana(hira)
    examples = item.get("examples") or []
    ex = examples[0] if examples else None
    return {
        "english": meanings[0],
        "all_meanings": ", ".join(meanings),
        "romaji": item.get("romaji", ""),
        "hiragana": hira,
        "katakana": kata,
        "kanji": item.get("word") or hira,
        "level": item.get("level", ""),
        "example": {
            "kanji": ex.get("ja", ""),
            "hiragana": "",
            "katakana": "",
            "romaji": "",
            "english": ex.get("en", ""),
        }
        if ex
        else None,
    }


# ---------------------------------------------------------------------------
# 3. MAIN APPLICATION
# ---------------------------------------------------------------------------
class JapaneseWordExplorerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Japanese Word Explorer — Python Edition")
        self.root.geometry("760x740")
        self.root.configure(bg="#fafaf9")

        self.style_mode = tk.StringVar(value="all")
        self.search_var = tk.StringVar(value="mountain")
        self.saved_words = []
        self.custom_words = []
        self.jlpt_words = []
        self.current_match = None
        self.last_draw_point = None

        self.quiz_score = 0
        self.quiz_total = 0
        self.quiz_current = None
        self.quiz_answered = False

        self._load_user_data()
        self._build_ui()
        self.refresh_search()
        self._start_dictionary_loader()

    def _load_user_data(self):
        if os.path.exists(USER_DATA_FILE):
            try:
                with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.saved_words = data.get("saved", [])
                self.custom_words = data.get("custom_words", [])
            except Exception:
                pass

    def _save_user_data(self):
        try:
            with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(
                    {"saved": self.saved_words, "custom_words": self.custom_words},
                    f,
                    ensure_ascii=False,
                    indent=2,
                )
        except Exception:
            pass

    def all_words(self):
        return self.custom_words + STARTER_WORDS + self.jlpt_words

    # --- UI Construction ---
    def _build_ui(self):
        top = tk.Frame(self.root, bg="#fafaf9", padx=18, pady=12)
        top.pack(fill="x")

        header_row = tk.Frame(top, bg="#fafaf9")
        header_row.pack(fill="x")
        tk.Label(
            header_row,
            text="Japanese Word Explorer",
            font=("Helvetica", 20, "bold"),
            bg="#fafaf9",
            fg="#1c1917",
        ).pack(side="left")

        self.status_label = tk.Label(
            header_row,
            text="Loading JLPT N5–N1...",
            font=("Helvetica", 10, "bold"),
            bg="#ffe4e6",
            fg="#9f1239",
            padx=10,
            pady=4,
        )
        self.status_label.pack(side="right")

        # Writing Style Filter
        filter_frame = tk.Frame(top, bg="#fafaf9", pady=8)
        filter_frame.pack(fill="x")
        tk.Label(
            filter_frame,
            text="Writing Style:",
            font=("Helvetica", 10, "bold"),
            bg="#fafaf9",
            fg="#57534e",
        ).pack(side="left", padx=(0, 8))

        for label, val in [
            ("All Styles", "all"),
            ("Hiragana Only", "hiragana"),
            ("Katakana Only", "katakana"),
            ("Kanji Only", "kanji"),
        ]:
            tk.Radiobutton(
                filter_frame,
                text=label,
                variable=self.style_mode,
                value=val,
                command=self._on_style_change,
                bg="#fafaf9",
                fg="#1c1917",
                font=("Helvetica", 10),
                selectcolor="#ffe4e6",
            ).pack(side="left", padx=6)

        # Notebook Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(0, 14))

        self.tab_explore = tk.Frame(self.notebook, bg="#fafaf9")
        self.tab_practice = tk.Frame(self.notebook, bg="#fafaf9")
        self.tab_quiz = tk.Frame(self.notebook, bg="#fafaf9")

        self.notebook.add(self.tab_explore, text="  Explore Words  ")
        self.notebook.add(self.tab_practice, text="  Writing Practice  ")
        self.notebook.add(self.tab_quiz, text="  Quick Quiz  ")

        self._build_explore_tab()
        self._build_practice_tab()
        self._build_quiz_tab()

    def _build_explore_tab(self):
        search_box = tk.Frame(self.tab_explore, bg="#ffffff", bd=1, relief="solid", padx=12, pady=10)
        search_box.pack(fill="x", pady=(10, 10))

        row = tk.Frame(search_box, bg="#ffffff")
        row.pack(fill="x")
        entry = tk.Entry(row, textvariable=self.search_var, font=("Helvetica", 13))
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self.refresh_search())

        tk.Button(
            row,
            text="Search",
            command=self.refresh_search,
            bg="#e11d48",
            fg="#ffffff",
            font=("Helvetica", 11, "bold"),
            padx=14,
            pady=4,
            relief="flat",
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            row,
            text="+ Add Word",
            command=self._open_add_word_dialog,
            bg="#1c1917",
            fg="#ffffff",
            font=("Helvetica", 10, "bold"),
            padx=10,
            pady=5,
            relief="flat",
        ).pack(side="left")

        quick_row = tk.Frame(search_box, bg="#ffffff", pady=6)
        quick_row.pack(fill="x")
        tk.Label(quick_row, text="Try:", bg="#ffffff", fg="#78716c", font=("Helvetica", 9)).pack(side="left", padx=(0, 4))
        for w in ["mountain", "flower", "sky", "water", "hello", "coffee"]:
            tk.Button(
                quick_row,
                text=w,
                command=lambda word=w: self._pick_word(word),
                bg="#f5f5f4",
                fg="#292524",
                font=("Helvetica", 9),
                relief="flat",
                padx=8,
                pady=2,
            ).pack(side="left", padx=2)

        # Result Display
        self.result_frame = tk.Frame(self.tab_explore, bg="#ffffff", bd=1, relief="solid", padx=14, pady=12)
        self.result_frame.pack(fill="x", pady=(0, 10))

        # Study List
        study_box = tk.Frame(self.tab_explore, bg="#ffffff", bd=1, relief="solid", padx=14, pady=10)
        study_box.pack(fill="both", expand=True)
        tk.Label(
            study_box,
            text="My Study List (Saved Words)",
            font=("Helvetica", 11, "bold"),
            bg="#ffffff",
            fg="#1c1917",
        ).pack(anchor="w")
        self.study_list_frame = tk.Frame(study_box, bg="#ffffff", pady=6)
        self.study_list_frame.pack(fill="x")

    def _build_practice_tab(self):
        controls = tk.Frame(self.tab_practice, bg="#fafaf9", pady=10)
        controls.pack(fill="x")
        self.practice_label = tk.Label(
            controls,
            text="Trace: やま",
            font=("Helvetica", 13, "bold"),
            bg="#fafaf9",
            fg="#1c1917",
        )
        self.practice_label.pack(side="left")

        tk.Button(
            controls,
            text="Clear Pad",
            command=self._clear_pad,
            bg="#1c1917",
            fg="#ffffff",
            font=("Helvetica", 10, "bold"),
            padx=12,
            pady=4,
            relief="flat",
        ).pack(side="right")

        self.canvas = tk.Canvas(self.tab_practice, bg="#ffffff", height=360, bd=1, relief="solid", cursor="crosshair")
        self.canvas.pack(fill="both", expand=True, pady=(0, 10))
        self.canvas.bind("<Button-1>", self._start_draw)
        self.canvas.bind("<B1-Motion>", self._draw_motion)
        self.canvas.bind("<ButtonRelease-1>", lambda _e: setattr(self, "last_draw_point", None))

    def _build_quiz_tab(self):
        top_q = tk.Frame(self.tab_quiz, bg="#fafaf9", pady=10)
        top_q.pack(fill="x")
        self.quiz_score_label = tk.Label(
            top_q,
            text="Score: 0 / 0",
            font=("Helvetica", 11, "bold"),
            bg="#fafaf9",
            fg="#1c1917",
        )
        self.quiz_score_label.pack(side="right")

        self.quiz_prompt_label = tk.Label(
            self.tab_quiz,
            text="",
            font=("Helvetica", 36, "bold"),
            bg="#ffffff",
            fg="#1c1917",
            pady=28,
            bd=1,
            relief="solid",
        )
        self.quiz_prompt_label.pack(fill="x", pady=(6, 12))

        self.quiz_options_frame = tk.Frame(self.tab_quiz, bg="#fafaf9")
        self.quiz_options_frame.pack(fill="x")

        self.quiz_feedback_label = tk.Label(
            self.tab_quiz,
            text="",
            font=("Helvetica", 11, "bold"),
            bg="#fafaf9",
            pady=10,
        )
        self.quiz_feedback_label.pack(fill="x")

        tk.Button(
            self.tab_quiz,
            text="Next Word →",
            command=self._next_quiz_question,
            bg="#1c1917",
            fg="#ffffff",
            font=("Helvetica", 11, "bold"),
            padx=16,
            pady=6,
            relief="flat",
        ).pack(pady=8)

        self._next_quiz_question()

    # --- Dictionary Loading & Search ---
    def _start_dictionary_loader(self):
        def worker():
            # Try local cache first
            if os.path.exists(CACHE_FILE):
                try:
                    with open(CACHE_FILE, "r", encoding="utf-8") as f:
                        cached = json.load(f)
                    if isinstance(cached, list) and len(cached) > 100:
                        self.jlpt_words = cached
                        self.root.after(0, self._on_dict_loaded, True)
                        return
                except Exception:
                    pass

            # Fetch OpenJLPT N5-N1 JSON files from jsDelivr
            try:
                starter_kanji = {w["kanji"] for w in STARTER_WORDS}
                combined = []
                for lvl in OPENJLPT_LEVELS:
                    url = f"{OPENJLPT_BASE}/{lvl}.json"
                    with urllib.request.urlopen(url, timeout=15) as resp:
                        items = json.loads(resp.read().decode("utf-8"))
                    for item in items:
                        if item.get("word") not in starter_kanji:
                            combined.append(normalize_openjlpt_item(item))
                self.jlpt_words = combined
                try:
                    with open(CACHE_FILE, "w", encoding="utf-8") as f:
                        json.dump(combined, f, ensure_ascii=False)
                except Exception:
                    pass
                self.root.after(0, self._on_dict_loaded, True)
            except Exception:
                self.root.after(0, self._on_dict_loaded, False)

        threading.Thread(target=worker, daemon=True).start()

    def _on_dict_loaded(self, success: bool):
        total = len(self.all_words())
        if success:
            self.status_label.config(text=f"{total:,} words loaded (JLPT N5–N1)", bg="#dcfce7", fg="#166534")
        else:
            self.status_label.config(text=f"Offline mode · {total} local words", bg="#e7e5e4", fg="#44403c")
        self.refresh_search()

    def _pick_word(self, word: str):
        self.search_var.set(word)
        self.refresh_search()

    def _on_style_change(self):
        self.refresh_search()
        self._next_quiz_question()

    def _find_best_match(self, query: str):
        q = query.strip().lower()
        if not q:
            return None
        for w in self.all_words():
            if (
                w["english"].lower() == q
                or w["romaji"].lower() == q
                or w["hiragana"] == q
                or w["katakana"] == q
                or w["kanji"] == q
            ):
                return w
        for w in self.all_words():
            if (
                q in w.get("all_meanings", w["english"]).lower()
                or q in w["romaji"].lower()
                or q in w["hiragana"]
                or q in w["katakana"]
                or q in w["kanji"]
            ):
                return w
        return None

    def refresh_search(self):
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        match = self._find_best_match(self.search_var.get())
        self.current_match = match

        if not match:
            tk.Label(
                self.result_frame,
                text="Word not found. Try another word or click '+ Add Word'.",
                bg="#ffffff",
                fg="#57534e",
                font=("Helvetica", 11),
            ).pack(pady=16)
            return

        header = tk.Frame(self.result_frame, bg="#ffffff")
        header.pack(fill="x", pady=(0, 8))

        lvl = f" [{match['level']}]" if match.get("level") else ""
        tk.Label(
            header,
            text=f"{match['english'].capitalize()}{lvl}  —  /{match['romaji']}/",
            font=("Helvetica", 15, "bold"),
            bg="#ffffff",
            fg="#1c1917",
        ).pack(side="left")

        is_saved = match["english"] in self.saved_words
        tk.Button(
            header,
            text="★ Saved" if is_saved else "☆ Save",
            command=lambda: self._toggle_save(match["english"]),
            bg="#ffe4e6" if is_saved else "#f5f5f4",
            fg="#be123c" if is_saved else "#292524",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            padx=10,
            pady=3,
        ).pack(side="right")

        style = self.style_mode.get()
        scripts = ["hiragana", "katakana", "kanji"] if style == "all" else [style]
        cards = tk.Frame(self.result_frame, bg="#ffffff")
        cards.pack(fill="x", pady=4)

        colors = {"hiragana": "#ecfdf5", "katakana": "#f0f9ff", "kanji": "#fffbeb"}
        for key in scripts:
            card = tk.Frame(cards, bg=colors[key], bd=1, relief="solid", padx=12, pady=10)
            card.pack(side="left", fill="both", expand=True, padx=4)
            tk.Label(card, text=key.upper(), font=("Helvetica", 9, "bold"), bg=colors[key], fg="#57534e").pack(anchor="w")
            tk.Label(card, text=match[key] or "—", font=("Helvetica", 24, "bold"), bg=colors[key], fg="#1c1917").pack(pady=6)

        if match.get("example"):
            ex = match["example"]
            ex_key = "kanji" if style == "all" else style
            ex_text = ex.get(ex_key) or ex.get("kanji", "")
            ex_box = tk.Frame(self.result_frame, bg="#fafaf9", padx=10, pady=8)
            ex_box.pack(fill="x", pady=(8, 0))
            tk.Label(ex_box, text=f"Example: {ex_text}", font=("Helvetica", 11, "bold"), bg="#fafaf9", fg="#1c1917").pack(anchor="w")
            if ex.get("english"):
                tk.Label(ex_box, text=ex["english"], font=("Helvetica", 10), bg="#fafaf9", fg="#57534e").pack(anchor="w")

        self._render_study_list()
        self._clear_pad()

    def _toggle_save(self, english_word: str):
        if english_word in self.saved_words:
            self.saved_words.remove(english_word)
        else:
            self.saved_words.append(english_word)
        self._save_user_data()
        self.refresh_search()

    def _render_study_list(self):
        for w in self.study_list_frame.winfo_children():
            w.destroy()
        if not self.saved_words:
            tk.Label(
                self.study_list_frame,
                text="No saved words yet. Click '☆ Save' on any word above.",
                bg="#ffffff",
                fg="#78716c",
                font=("Helvetica", 10),
            ).pack(anchor="w")
            return
        for word in self.saved_words[:20]:
            tk.Button(
                self.study_list_frame,
                text=word,
                command=lambda w_name=word: self._pick_word(w_name),
                bg="#f5f5f4",
                fg="#1c1917",
                font=("Helvetica", 9, "bold"),
                relief="flat",
                padx=8,
                pady=3,
            ).pack(side="left", padx=3, pady=2)

    # --- Add Custom Word Dialog ---
    def _open_add_word_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Add Custom Word")
        win.geometry("380x280")
        win.configure(bg="#ffffff")

        eng_var = tk.StringVar()
        rom_var = tk.StringVar()
        hira_var = tk.StringVar()
        kata_var = tk.StringVar()
        kanji_var = tk.StringVar()

        def on_romaji_change(*_args):
            hira = romaji_to_hiragana(rom_var.get())
            hira_var.set(hira)
            kata_var.set(hiragana_to_katakana(hira))

        rom_var.trace_add("write", on_romaji_change)

        fields = [
            ("English Word *", eng_var),
            ("Pronunciation (Romaji) *", rom_var),
            ("Hiragana (auto-filled) *", hira_var),
            ("Katakana (auto-filled)", kata_var),
            ("Kanji (optional)", kanji_var),
        ]
        for idx, (lbl, var) in enumerate(fields):
            tk.Label(win, text=lbl, bg="#ffffff", fg="#44403c", font=("Helvetica", 10)).grid(row=idx, column=0, sticky="w", padx=14, pady=6)
            tk.Entry(win, textvariable=var, font=("Helvetica", 11)).grid(row=idx, column=1, sticky="ew", padx=14, pady=6)
        win.columnconfigure(1, weight=1)

        def save_custom():
            eng = eng_var.get().strip().lower()
            rom = rom_var.get().strip()
            hira = hira_var.get().strip()
            kata = kata_var.get().strip() or hiragana_to_katakana(hira)
            kanji = kanji_var.get().strip() or "—"
            if not eng or not rom or not hira:
                messagebox.showwarning("Missing fields", "Please fill in English, Romaji, and Hiragana.", parent=win)
                return
            self.custom_words.insert(0, {
                "english": eng,
                "all_meanings": eng,
                "romaji": rom,
                "hiragana": hira,
                "katakana": kata,
                "kanji": kanji,
                "level": "Custom",
                "example": None,
            })
            self._save_user_data()
            win.destroy()
            self._pick_word(eng)

        tk.Button(win, text="Save Word", command=save_custom, bg="#1c1917", fg="#ffffff", font=("Helvetica", 10, "bold"), padx=14, pady=5, relief="flat").grid(row=5, column=1, sticky="e", padx=14, pady=12)

    # --- Writing Pad ---
    def _clear_pad(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 600)
        h = max(self.canvas.winfo_height(), 320)
        self.canvas.create_line(0, h // 2, w, h // 2, fill="#e7e5e4", dash=(4, 4))
        self.canvas.create_line(w // 2, 0, w // 2, h, fill="#e7e5e4", dash=(4, 4))

        if self.current_match:
            style = self.style_mode.get()
            key = "hiragana" if style == "all" else style
            guide = self.current_match.get(key) or self.current_match["hiragana"]
            self.practice_label.config(text=f"Trace ({key.capitalize()}): {guide}")
            self.canvas.create_text(w // 2, h // 2, text=guide, font=("Helvetica", 96, "bold"), fill="#e7e5e4")

    def _start_draw(self, event):
        self.last_draw_point = (event.x, event.y)

    def _draw_motion(self, event):
        if self.last_draw_point:
            x0, y0 = self.last_draw_point
            self.canvas.create_line(x0, y0, event.x, event.y, width=5, fill="#1c1917", capstyle=tk.ROUND, smooth=True)
            self.last_draw_point = (event.x, event.y)

    # --- Quiz ---
    def _next_quiz_question(self):
        all_w = self.all_words()
        if not all_w:
            return
        self.quiz_answered = False
        self.quiz_feedback_label.config(text="")
        target = random.choice(all_w)
        self.quiz_current = target

        style = self.style_mode.get()
        key = "hiragana" if style == "all" else style
        self.quiz_prompt_label.config(text=target.get(key) or target["hiragana"])

        distractors = []
        while len(distractors) < 3 and len(all_w) > 3:
            cand = random.choice(all_w)["english"]
            if cand != target["english"] and cand not in distractors:
                distractors.append(cand)
        options = [target["english"]] + distractors
        random.shuffle(options)

        for w in self.quiz_options_frame.winfo_children():
            w.destroy()

        for opt in options:
            tk.Button(
                self.quiz_options_frame,
                text=opt.capitalize(),
                command=lambda chosen=opt: self._answer_quiz(chosen),
                bg="#ffffff",
                fg="#1c1917",
                font=("Helvetica", 12, "bold"),
                pady=8,
                relief="solid",
                bd=1,
            ).pack(fill="x", pady=3)

    def _answer_quiz(self, chosen: str):
        if self.quiz_answered or not self.quiz_current:
            return
        self.quiz_answered = True
        self.quiz_total += 1
        correct = self.quiz_current["english"]
        if chosen == correct:
            self.quiz_score += 1
            self.quiz_feedback_label.config(text=f"Correct! ({self.quiz_current['romaji']})", fg="#15803d")
        else:
            self.quiz_feedback_label.config(text=f"Not quite — it's '{correct}' ({self.quiz_current['romaji']})", fg="#be123c")
        self.quiz_score_label.config(text=f"Score: {self.quiz_score} / {self.quiz_total}")


if __name__ == "__main__":
    root = tk.Tk()
    app = JapaneseWordExplorerApp(root)
    root.mainloop()
