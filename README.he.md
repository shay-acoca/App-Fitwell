# FitWell

[English](README.md) · [Français](README.fr.md) · **עברית**

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

<div dir="rtl">

אפליקציית ווב לכושר ותזונה שנבנתה ב-Django. אימונים, ארוחות, תוכנית אישית והתקדמות בחשבון אחד.

<a href="https://app-fitwell.onrender.com"><img src="docs/screenshot.jpg" alt="דף הבית של FitWell" width="100%"></a>

**[הדגמה חיה ← app-fitwell.onrender.com](https://app-fitwell.onrender.com)** · שרת חינמי: הביקור הראשון יכול לקחת עד דקה, ואז ללחוץ על הדגמה

## סקירה

בדרך כלל עוקבים אחרי אימונים באפליקציה אחת, אחרי אוכל באחרת, ואחרי מוטיבציה בשום מקום. FitWell מאחדת את השלושה. משתמש חדש עונה על ארבע שאלות, מקבל תוכנית ראשונה, ואז רושם אימונים והרגלים יומיים. האפליקציה הופכת את הרישומים לגרפים, רמות ותגים.

זה גם פרויקט ה-Python העיקרי שלי: דפים שמרונדרים בשרת, REST API ומודל נתונים רלציוני באותו קוד Django.

## יכולות עיקריות

- **הרשמה בארבעה שלבים** שבונה תוכנית ראשונה לפי המטרה, רמת הפעילות ונתוני הגוף.
- **מתכנן**: BMR (נוסחת Mifflin-St Jeor), TDEE ומאקרו, שהופכים לחלוקת אימונים שבועית. אלה נוסחאות, לא למידת מכונה.
- **יומן אימונים**: סטים, חזרות ומשקל. הנפח והמשך של כל אימון מחושבים.
- **התקדמות**: מעקב יומי (מים, שינה, מצב רוח, משקל), גרפים, XP, רמות, תגים, רצפים וטבלת מובילים.
- **תוכן**: מתכונים עם מאקרו, תוכניות אימון, בלוג עם תגובות ולייקים.
- **דמו בלחיצה אחת**: כל מבקר מקבל חשבון זמני פרטי עם שלושה שבועות של פעילות.
- אנגלית וצרפתית.

## טכנולוגיות

</div>

<p><img src="https://skillicons.dev/icons?i=py,django,postgres,sqlite,html,tailwind,js,githubactions" alt="Python, Django, PostgreSQL, SQLite, HTML, Tailwind CSS, JavaScript, GitHub Actions" height="40"></p>

<div dir="rtl">

| שכבה | טכנולוגיות |
| --- | --- |
| צד שרת | Python 3.11, Django 5.2, Django REST Framework, SimpleJWT, Gunicorn |
| דפים | תבניות Django, Tailwind CSS (CDN), Alpine.js, Chart.js |
| מסד נתונים | PostgreSQL ב-Neon בפרודקשן, SQLite מקומית |
| אחסון | Render (שירות ווב), WhiteNoise לקבצים סטטיים |

## איך זה עובד

1. **הרשמה או דמו.** `api/services/demo.py` (`create_demo_user`) יוצר חשבון זמני וממלא אותו באימונים ובמעקב יומי. חשבונות דמו שפג תוקפם נמחקים אוטומטית.
2. **תוכנית ראשונה.** טופס הקליטה שולח גיל, גובה, משקל, מטרה ורמת פעילות. `generate_wellness_plan` (`api/services/wellness.py`) מפעיל את כללי התזונה (BMR, TDEE, מאקרו) ואז את כללי האימון. התוצאה נשמרת כ-`WellnessPlan`.
3. **שימוש יומי.** כל סט שנרשם הופך לשורת `ExerciseSet`. אחרי כל שמירה, `api/services/gamification.py` בודק תגים ורצפים.
4. **לוחות מחוונים.** ה-views של Django קוראים את הנתונים דרך ה-ORM ומעבירים אותם לתבניות. Chart.js מצייר את הגרפים בדפדפן.

אותם נתונים זמינים גם דרך JSON API ‏(`/api/…`) עם אימות JWT: אימונים, תוכניות, מתכונים, מאמרים ותגובות.

## ארכיטקטורה

</div>

```
backend/
├── config/            settings, URLs, WSGI
├── web/               server-rendered website (templates, session login, static files)
└── api/
    ├── models/        users, workouts, plans, nutrition, shop, badges, content
    ├── views/         DRF viewsets (auth, users, workouts, wellness, content)
    └── services/      business rules shared by the website and the API
```

<div dir="rtl">

כללי העסק נמצאים ב-`api/services`, כך שהאתר וה-API נותנים את אותן תוצאות.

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

### עם Docker ‏(Django + PostgreSQL 16)

```bash
cp .env.docker.example .env     # למלא SECRET_KEY ו-POSTGRES_PASSWORD
docker compose up --build       # http://localhost:8000 · תיעוד API: ‏/swagger/ · בריאות: ‏/healthz/
```

האימג׳ מריץ gunicorn כמשתמש ללא הרשאות root, מריץ מיגרציות בהפעלה וטוען תוכן דמו. הסביבה הזו מגישה HTTP רגיל לשימוש מקומי בלבד (`SECURE_SSL=False`); בפרודקשן נשארים HTTPS, ‏HSTS ו-cookies מאובטחים.

## בדיקות

</div>

```bash
cd backend
python manage.py test api web
```

<div dir="rtl">

90 בדיקות מכסות את ה-API, הדפים העיקריים, חשבונות הדמו וההגנה על חשבונות ברירת מחדל. GitHub Actions מריץ אותן בכל push, ו-CodeQL סורק את קוד ה-Python וה-JavaScript.

## מצב הפרויקט

**אפליקציה עובדת, באוויר.** זה אחד מפרויקטי הפול־סטאק הראשונים שלי. גרסאות 2026 (תיקוני אבטחה, חשבונות דמו, בדיקות, Django 5.2) נעשו בעזרת עוזרי קוד מבוססי AI; אני עובר על כל שינוי, בודק אותו ומעלה אותו לאוויר.

מגבלות ידועות: המתכנן אינו ייעוץ רפואי, התשלומים בחנות מדומים, Tailwind נטען מ-CDN, והשרת החינמי נרדם כשאין תנועה.

## דמו חי

**https://app-fitwell.onrender.com** — לחצו על **Try the demo, no sign-up**. הביקור הראשון יכול לקחת עד דקה, עד שהשרת החינמי מתעורר.

רישיון MIT (ראו `LICENSE`).

</div>
