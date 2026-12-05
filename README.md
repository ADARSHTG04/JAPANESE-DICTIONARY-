# Japanese Word Explorer

An interactive Japanese vocabulary learning web app (plus a Python desktop version) that lets you search words, view **Hiragana**, **Katakana**, and **Kanji** side by side, practice writing, and quiz yourself.

## Features

- **Multi-script lookup:** Search any English word, Romaji, Hiragana, Katakana, or Kanji and filter by **All Styles**, **Hiragana Only**, **Katakana Only**, or **Kanji Only**.
- **JLPT N5–N1 dictionary:** Loads 7,811 words from [OpenJLPT](https://github.com/evanclan/OpenJLPT) via jsDelivr CDN, with a built-in starter dictionary for offline use.
- **Audio & syllable guide:** Uses the browser's Web Speech API (`ja-JP`) alongside syllable breakdowns.
- **Custom words with Romaji auto-fill:** Type pronunciation in Romaji to generate Hiragana and Katakana automatically.
- **Writing Practice Pad:** Trace Hiragana, Katakana, or Kanji on an HTML canvas with a toggleable guide.
- **Quick Quiz & Study List:** Save words to your study list, track your daily practice streak, and export/import JSON backups.
- **Character Chart:** Browse all 46 basic Kana characters plus 20 starter Kanji.

## Hosting on GitHub Pages

1. Upload `index.html` and `README.md` to your GitHub repository.
2. Go to **Settings → Pages** in your repository.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**, choose `main` and `/ (root)`, and click **Save**.
4. Your live site will be available at `https://<your-username>.github.io/<your-repo-name>/`.

## Running the Python Desktop Version (Optional)

No extra packages are required—only Python 3's built-in `tkinter` and standard library:

```bash
python3 japanese_word_explorer.py
```
