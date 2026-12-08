<div dir="rtl">

# FitWell

[English](README.md) · [Français](README.fr.md) · **עברית**

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

אפליקציית ווב לכושר ובריאות שנבנתה ב-Django: אימונים, תזונה, תוכנית אישית ומעקב התקדמות בחשבון אחד.

**דמו חי:** https://app-fitwell.onrender.com (שרת חינמי: הביקור הראשון עשוי לקחת עד דקה). לחצו על **Try the demo, no sign-up**: תקבלו חשבון זמני משלכם, שכבר מלא בשלושה שבועות של פעילות.

## למה בניתי את זה

אימונים, אוכל ומוטיבציה נמצאים בדרך כלל בשלוש אפליקציות שונות; FitWell מאחד אותם בחשבון אחד. מהצד הטכני, הוא מחבר דפים שמרונדרים בשרת, ‏REST API ומודל נתונים רלציוני באותו קוד Django.

## יכולות עיקריות

- **הצטרפות בארבעה שלבים** שיוצרת תוכנית ראשונה לפי המטרה, רמת הפעילות ונתוני הגוף.
- **מתכנן מבוסס חוקים**: ‏BMR ‏(Mifflin-St Jeor), ‏TDEE ומאקרו, שהופכים לתוכנית שבועית. אלה נוסחאות, לא למידת מכונה.
- **מעקב אימונים**: סטים, חזרות ומשקל, עם חישוב אוטומטי של הנפח והמשך.
- **התקדמות**: יומן יומי (מים, שינה, מצב רוח, משקל), שישה גרפים, ‏XP, רמות, 20 תגים, רצפים וטבלת מובילים.
- **תוכן**: מתכונים עם מאקרו, תוכניות אימון, בלוג עם תגובות ולייקים, מועדפים עם הערות.
- **חנות עם תשלום הדגמה**: אין תשלום אמיתי.
- אנגלית וצרפתית.

## טכנולוגיות

Python 3.11, ‏Django 5.2, ‏Django REST Framework ‏(SimpleJWT), ‏PostgreSQL בפרודקשן (Neon), ‏SQLite מקומית, ‏Gunicorn, ‏WhiteNoise, תבניות Django, ‏Chart.js, ‏GitHub Actions, ‏Render.

## איך זה עובד

- `backend/web`: האתר שמרונדר בשרת (תבניות Django, התחברות עם סשן).
- `backend/api/views`: ה-REST API ‏(DRF viewsets, ‏JWT).
- `backend/api/services`: הלוגיקה של המתכנן, הניקוד והגיימיפיקציה, משותפת לשניהם.
- `backend/api/models`: משתמשים, אימונים, תוכניות, תזונה, חנות, תגים ותוכן.

## הרצה מקומית

</div>

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # SECRET_KEY; DATABASE_URL is optional (SQLite by default)
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

<div dir="rtl">

## בדיקות

</div>

```bash
cd backend
python manage.py test api web
```

<div dir="rtl">

73 הבדיקות מכסות את ה-API, את התהליכים העיקריים באתר, את חשבונות הדמו ואת ההגנה על חשבונות ברירת מחדל. הן רצות בכל push, יחד עם CodeQL.

## הערות אבטחה

- בפרודקשן האפליקציה מסרבת לעלות בלי `SECRET_KEY`.
- אין מנהל ברירת מחדל: חשבון המנהל קיים רק אם `ADMIN_PASSWORD` מוגדר, וחשבונות שעדיין משתמשים בסיסמה שפורסמה במאגר הזה מושבתים בכל פריסה.
- כל מבקר בדמו מקבל חשבון זמני משלו. חשבונות דמו לא יכולים לפרסם תגובות ציבוריות.

## מגבלות ידועות

- המתכנן משתמש בנוסחאות ובחוקים, לא במודל מאומן, והוא לא ייעוץ רפואי.
- התשלומים הם סימולציה.
- ‏Tailwind CSS נטען מ-CDN במקום מגרסה מקומפלת.
- השרת החינמי נרדם כשאין בו שימוש.

## איך עבדתי

FitWell היה אחד מפרויקטי הפול־סטאק הראשונים שלי. הגרסאות האחרונות (תיקוני אבטחה, חשבונות הדמו, בדיקות, המעבר ל-Django 5.2) נעשו בעזרת עוזרי קוד מבוססי AI ‏(Claude). אני עובר על כל שינוי, בודק אותו ומעלה אותו לאוויר.

רישיון MIT (ראו `LICENSE`).

</div>
