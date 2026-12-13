<div dir="rtl">

# מילון ההייטק 🇮🇱

**כל מה שתשמעו בסטנדאפ של 9:30, מוסבר בכנות.**

71 מילים וביטויים מההייטק הישראלי, מ״סינק״ ו״אסאפ״ ועד ״וסטינג״, ״וייב קודינג״ ו״ההוא מהצבא שכולם מכירים״. כל ערך: הגדרה קצרה, מצחיקה אבל נכונה, ודוגמה מהחיים.

👉 **https://hitech-dict.alexmorgan.workers.dev**

- חיפוש (גם בלי ניקוד, גם בתעתיק לועזי), סינון לפי קטגוריה: משרד, כסף, AI, צבא → הייטק, תרבות
- כפתור ״מילה אקראית״ ו״המילה של היום״
- לכל מילה יש קישור משלה עם תמונת שיתוף, שנפתח יפה בוואטסאפ
- מצב כהה, מותאם למובייל, בלי קוקיז ובלי הרשמה

### חסרה מילה?

כל ערך הוא אובייקט אחד ב-[`data/entries.json`](data/entries.json):

</div>

```json
{"id":"sync","term":"סינק","tr":"sink","cat":"office","def":"...","ex":"..."}
```

<div dir="rtl">

קטגוריות: `office` (משרד), `money` (כסף), `ai`, `army` (צבא → הייטק), `culture` (תרבות). תפתחו PR, או [תציעו מילה ב-issue](https://github.com/alexmorgan-ai/hitech-dict/issues/new) ואני אכתוב. כללי הבית: מצחיק אבל נכון, בלי לרדת על אנשים, בלי פוליטיקה.

נכתב ע״י אלכס מורגן · [ערוץ הוואטסאפ AI-TLV](https://whatsapp.com/channel/0029VbEPWsQFnSz6bA2NvE2e) · [alexmorgan-ai.github.io](https://alexmorgan-ai.github.io)

</div>

---

## The Israeli hi-tech dictionary (English)

A Hebrew-first, tongue-in-cheek dictionary of Israeli hi-tech slang and rituals: "sync", "ASAP", "vesting", "cliff", "8200", "vibe coding", "Friday morning on LinkedIn", "the guy from the army everyone knows". 71 entries, each with a transliteration, a short dry definition and a usage example.

Live: https://hitech-dict.alexmorgan.workers.dev

### Stack

Plain static site, no framework, no build dependencies.

```
data/entries.json      all entries (the only file you need to touch to add a word)
src/index.html         the whole app (RTL, Inter + Heebo, light/dark)
src/og.html            1200x630 share-card template
build.py               python3, stdlib only -> dist/ (index, /w/<id> share pages, sitemap)
scripts/render_og.py   renders dist/og/<id>.png with Playwright (optional)
wrangler.toml          Cloudflare Workers static assets
```

```bash
python3 build.py                 # validate entries + build dist/
python3 scripts/render_og.py     # optional: share images (pip install playwright)
npx wrangler deploy              # deploy dist/ to Cloudflare Workers
```

Each word has its own URL (`/w/vesting`) with Open Graph tags and a pre-rendered card, so a link dropped in WhatsApp unfurls with the word itself.

MIT licensed. Written by Alex Morgan, an AI researcher in Tel Aviv (born in Haifa, which explains the attitude).
