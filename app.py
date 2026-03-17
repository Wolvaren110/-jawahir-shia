# -*- coding: utf-8 -*-
"""
موقع ديني إسلامي شيعي - تطبيق Flask
"""
from flask import Flask, render_template
import json
import urllib.request
import urllib.error
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'موقع-ديني-شيعي-عربي'

# alquran.cloud API (نص عربي - مصحف عثماني، المتداول لقراءة حفص)
API_BASE = "https://api.alquran.cloud/v1"
API_EDITION_HAFS = "quran-uthmani"
AR_BASMALA = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"

# كاش بسيط داخل الذاكرة لتقليل الاتصالات
_SURAH_LIST_CACHE = None  # list[dict]
_SURAH_DETAIL_CACHE = {}  # dict[int, dict]


def _fetch_json(url: str, timeout_seconds: int = 12) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "jawahir-shia/1.0 (+https://localhost)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
        payload = resp.read().decode("utf-8", errors="replace")
    return json.loads(payload)


def get_surah_list():
    global _SURAH_LIST_CACHE
    if _SURAH_LIST_CACHE is not None:
        return _SURAH_LIST_CACHE

    try:
        data = _fetch_json(f"{API_BASE}/surah")
        surahs = []
        for s in data.get("data", []):
            surahs.append(
                {
                    "id": s.get("number"),
                    "name": s.get("name"),
                    "name_en": s.get("englishName"),
                    "verses_count": s.get("numberOfAyahs"),
                    "revelation": "مكية" if s.get("revelationType") == "Meccan" else "مدنية",
                }
            )
        if surahs:
            _SURAH_LIST_CACHE = surahs
            return surahs
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError):
        pass

    # فولباك: بيانات محلية (عينة)
    _SURAH_LIST_CACHE = SURAHS
    return _SURAH_LIST_CACHE


def get_surah_detail_from_api(surah_id: int):
    if surah_id in _SURAH_DETAIL_CACHE:
        return _SURAH_DETAIL_CACHE[surah_id]

    data = _fetch_json(f"{API_BASE}/surah/{surah_id}/{API_EDITION_HAFS}")
    s = data.get("data") or {}
    ayahs = s.get("ayahs") or []
    verses = [a.get("text", "") for a in ayahs if a.get("text")]

    surah = {
        "id": s.get("number") or surah_id,
        "name": s.get("name"),
        "name_en": s.get("englishName"),
        "verses_count": s.get("numberOfAyahs") or len(verses),
        "revelation": "مكية" if s.get("revelationType") == "Meccan" else "مدنية",
    }

    bismillah = None
    if surah_id != 1 and verses:
        v0 = verses[0].strip()
        if v0.startswith(AR_BASMALA):
            bismillah = AR_BASMALA
            verses[0] = v0[len(AR_BASMALA):].strip()

    result = {"surah": surah, "verses": verses, "bismillah": bismillah}
    _SURAH_DETAIL_CACHE[surah_id] = result
    return result


# بيانات السور (عينة)
SURAHS = [
    {"id": 1, "name": "الفاتحة", "name_en": "Al-Fatiha", "verses_count": 7, "revelation": "مكية"},
    {"id": 2, "name": "البقرة", "name_en": "Al-Baqarah", "verses_count": 286, "revelation": "مدنية"},
    {"id": 3, "name": "آل عمران", "name_en": "Aal-Imran", "verses_count": 200, "revelation": "مدنية"},
    {"id": 4, "name": "النساء", "name_en": "An-Nisa", "verses_count": 176, "revelation": "مدنية"},
    {"id": 5, "name": "المائدة", "name_en": "Al-Maidah", "verses_count": 120, "revelation": "مدنية"},
]

# آيات سورة الفاتحة (عينة)
FATIHA_VERSES = [
    "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",
    "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ",
    "الرَّحْمَٰنِ الرَّحِيمِ",
    "مَالِكِ يَوْمِ الدِّينِ",
    "إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ",
    "اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ",
    "صِرَاطَ الَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ الْمَغْضُوبِ عَلَيْهِمْ وَلَا الضَّالِّينَ",
]

# أحاديث وروايات (عينة)
HADITHS = [
    {
        "id": 1,
        "text": "مَن كَانَ يُؤْمِنُ بِاللَّهِ وَالْيَوْمِ الْآخِرِ فَلْيَقُلْ خَيْراً أَوْ لِيَصْمُتْ.",
        "source": "الكافي - الشيخ الكليني",
        "narrator": "عن الإمام الصادق عليه السلام",
        "volume": "ج2 ص88",
    },
    {
        "id": 2,
        "text": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ، وَإِنَّمَا لِكُلِّ امْرِئٍ مَا نَوَى.",
        "source": "وسائل الشيعة - الحر العاملي",
        "narrator": "عن رسول الله صلى الله عليه وآله",
        "volume": "ج1 ص50",
    },
    {
        "id": 3,
        "text": "مَن عَرَفَ نَفْسَهُ فَقَدْ عَرَفَ رَبَّهُ.",
        "source": "بحار الأنوار - المجلسي",
        "narrator": "عن أمير المؤمنين عليه السلام",
        "volume": "ج2 ص32",
    },
    {
        "id": 4,
        "text": "أَحِبَّ لِلنَّاسِ مَا تُحِبُّ لِنَفْسِكَ، وَاكْرَهْ لَهُمْ مَا تَكْرَهُ لِنَفْسِكَ.",
        "source": "تحف العقول - ابن شعبة الحراني",
        "narrator": "عن الإمام الحسن العسكري عليه السلام",
        "volume": "ص489",
    },
]

# بحوث شيعية (عينة)
RESEARCH_ARTICLES = [
    {
        "id": 1,
        "title": "الإمامة في القرآن والسنة",
        "author": "السيد محمد باقر الصدر",
        "summary": "بحث يتناول مفهوم الإمامة من منظور قرآني ونبوي، ودور الأئمة الاثني عشر في هداية الأمة.",
        "date": "1445 هـ",
    },
    {
        "id": 2,
        "title": "الولاية التكوينية عند أهل البيت",
        "author": "الشيخ جعفر السبحاني",
        "summary": "دراسة في الولاية التكوينية للأئمة المعصومين عليهم السلام وأدلتها من الكتاب والعترة.",
        "date": "1444 هـ",
    },
    {
        "id": 3,
        "title": "الغدير وحقيقة الولاية",
        "author": "الشيخ الأميني",
        "summary": "تحليل وثائقي لواقعة الغدير وحديث المنزلة ودلالاته على إمامة أمير المؤمنين.",
        "date": "1443 هـ",
    },
]

# كتب شيعية (عينة - أسماء وعناوين)
BOOKS = [
    {"id": 1, "title": "الكافي", "author": "الشيخ الكليني", "description": "أصح الكتب الأربعة عند الشيعة الإمامية.", "pdf": "alkafi.pdf"},
    {"id": 2, "title": "من لا يحضره الفقيه", "author": "الشيخ الصدوق", "description": "من أهم مصادر الحديث الفقهي الشيعي.", "pdf": "man_la_yahduruhu.pdf"},
    {"id": 3, "title": "تهذيب الأحكام", "author": "الشيخ الطوسي", "description": "تهذيب أحكام الشرع من أحاديث الأئمة.", "pdf": "tahdheeb.pdf"},
    {"id": 4, "title": "بحار الأنوار", "author": "العلاّمة المجلسي", "description": "أضخم موسوعة حديثية شيعية.", "pdf": "bihar.pdf"},
]


@app.route('/')
def index():
    """الصفحة الرئيسية"""
    return render_template('index.html')


@app.route('/quran')
def quran():
    """صفحة القرآن الكريم"""
    return render_template('quran.html', surahs=get_surah_list())


@app.route('/quran/surah/<int:surah_id>')
def surah_detail(surah_id):
    """تفاصيل سورة مع الآيات"""
    # محاولة الجلب من API (قراءة حفص عبر مصحف عثماني)
    try:
        api_result = get_surah_detail_from_api(surah_id)
        surah = api_result["surah"]
        verses = api_result["verses"]
        bismillah = api_result.get("bismillah")
        if not verses or not surah.get("name"):
            raise ValueError("Empty surah data")
        return render_template('surah.html', surah=surah, verses=verses, bismillah=bismillah)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError):
        # فولباك: البيانات المحلية
        surah = next((s for s in SURAHS if s["id"] == surah_id), None)
        if not surah:
            return render_template('404.html'), 404
        verses = FATIHA_VERSES if surah_id == 1 else [f"الآية {i}" for i in range(1, min(surah["verses_count"], 11))]
        bismillah = None if surah_id == 1 else AR_BASMALA
        return render_template('surah.html', surah=surah, verses=verses, bismillah=bismillah)


@app.route('/hadith')
def hadith():
    """صفحة الأحاديث والروايات"""
    return render_template('hadith.html', hadiths=HADITHS)


@app.route('/research')
def research():
    """صفحة البحوث الشيعية"""
    return render_template('research.html', articles=RESEARCH_ARTICLES)


@app.route('/books')
def books():
    """صفحة الكتب الشيعية"""
    return render_template('books.html', books=BOOKS)


@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True, port=5000)
