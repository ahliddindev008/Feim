# Сомонаи факултети соҳибкорӣ ва менеҷменти байналмилалӣ

```

Барои кор кардани backend маълумоти воридшавии админ аз Environment Variables ё файли `.env` хонда мешавад:

```env
ENVIRONMENT=development
ADMIN_USERNAME=admin
ADMIN_PASSWORD=replace-with-a-long-random-password
SESSION_SECRET=replace-with-at-least-32-random-characters
COOKIE_SECURE=false
DATABASE_URL=postgresql://...
```

Барои PostgreSQL/Neon ба `.env`-и худ `DATABASE_URL` илова кунед:

```env
DATABASE_URL=postgresql://username:password@ep-example.region.aws.neon.tech/neondb?sslmode=require
```

Файли `.env.example` намунаи конфигуратсияро нишон медиҳад. Пеш аз нашри сомона рамз ва `SESSION_SECRET`-ро иваз кунед; дар HTTPS `COOKIE_SECURE=true` гузоред.

## Имкониятҳо

- Саҳифаҳои алоҳидаи роҳбарият, кафедраҳо, ихтисосҳо, хабарҳо, эълонҳо ва ҷадвали дарсҳо.
- Рӯйхати ихтисосҳои қабул аз `backend/faculty_data.py` гирифта мешавад; рӯйхати ихтисосҳои ҷадвал аз маълумоти дар шакли иловаи дарс воридшуда тартиб меёбад.
- Барои ҳар ихтисос забони таҳсил муайян мешавад. Ихтисоси ҷадвал метавонад як гурӯҳи умумӣ ё гурӯҳҳои А/Б дошта бошад.
- Роҳнамоии ҷадвал: кафедра → ихтисоси аз админ воридшуда → гурӯҳ → ҳафтаи тоқ/ҷуфт.
- Панели админ барои илова, таҳрир ва нест кардани дарсҳо, хабарҳо ва эълонҳо. Ихтисос, забони таҳсил ва навъи гурӯҳи ҷадвал ҳангоми ворид кардани дарс муайян карда мешаванд.
- Ҷадвалҳои оммавии имтиҳонҳо ва рейтинг бо сана, ихтисос, рамзи ихтисос, вақт, биною синфхона, фан ва омӯзгор ё комиссия; идоракунӣ аз панели админ.
- Ҳисобҳои омӯзгоронро админ бо логин, рамз ва акс месозад. Омӯзгор дар `/teachers/login` ворид шуда, сарлавҳа, хулоса, акси мақола ва файли PDF-и матндор, DOCX ё TXT-ро мефиристад; мақола фавран дар саҳифаи алоҳидаи `/articles` нашр мешавад. PDF-и сканшуда бе қабати матнӣ хонда намешавад.
- Боркунии тасвирҳои JPG, PNG ва WEBP (то 5 МБ), PostgreSQL ва намоиши мутобиқ ба телефон.
- Иваз кардани забони интерфейс (тоҷикӣ, русӣ, англисӣ) ва режими равшан/торик.

Рӯйхати кафедраҳо ва ихтисосҳои қабул дар `backend/faculty_data.py` нигоҳ дошта мешавад. Барои ҳар ихтисос забони таҳсил, рамз, шаклҳои рӯзона, ҷойҳои ройгону пулакӣ ва маблағи солонаи шартномаро дар ҳамин файл ворид кунед. Қиматҳои холӣ дидаву дониста истифода шудаанд, зеро маълумоти расмӣ бояд аз донишгоҳ гирифта шавад. Ихтисосҳои ҷадвал аз рӯйхати қабул ҷудоанд: дар панели админ номи ихтисос, забони таҳсил ва як гурӯҳ ё гурӯҳҳои А/Б-ро бевосита ҳангоми иловаи дарс ворид кунед. Ҷадвали дарсҳо холӣ оғоз мешавад.

## Сохтори коди барнома

- `backend/` — коди Python-и сервер.
- `backend/main.py` — омода кардани барнома ва пайваст кардани routeҳо.
- `backend/config.py` — роҳҳо ва қиматҳои конфигуратсия.
- `backend/database.py` — пайвастшавӣ ба PostgreSQL/Neon ва сохтани ҷадвалҳо.
- `backend/services.py` — функсияҳои умумии санҷиш, паймоиш ва кор бо тасвирҳо.
- `backend/routes/` — route-ҳои саҳифаи асосӣ, роҳбарият, ихтисосҳо, ҷадвал, хабарҳо ва панели админ.
- `frontend/index.html` — HTML-шаблони сомона.
- `frontend/style.css`, `frontend/script.js`, `frontend/config.js` — static-файлҳо.
- `frontend/images/` — тасвирҳои сомона.

## Пайвастшавии frontend ва backend

Ин лоиҳа дар доменҳои зерин танзим шудааст:

- Frontend: `https://feim.netlify.app`
- Backend: `https://feim-l041.onrender.com`

Netlify саҳифаҳои фронтендро мустақилона медиҳад. Ҳангоми кушодан ё навигатсия
саҳифаи асосии статикӣ (`frontend/home.html`) фавран нишон дода мешавад;
мундариҷаи саҳифаҳои FastAPI/Jinja дар пасзамина тавассути `/page/*` гирифта
мешавад. Агар Render хоб бошад, фронтенд танҳо ҳолати боркунӣ ва тугмаи
такрори дархостро нишон медиҳад, на саҳифаи бедоршавии Render. `/api/*` ва
амалҳои форма тавассути `/api/*` ва `/action/*` прокси мешаванд; `/static/*`
аз худи Netlify дода мешавад. Қоидаҳо дар `[netlify.toml]` ва
`frontend/_redirects` нигоҳ дошта мешаванд, то нашри папкаи `frontend/` низ
дуруст кор кунад. Барои аз байн бурдани худи таъхири бедоршавӣ, на танҳо
экрани Render, backend бояд дар ҳостинги ҳамеша фаъол кор кунад.

Фронтенд бо FastAPI тавассути саҳифаҳои Jinja2 ва JSON API кор мекунад:

- Саҳифаҳои HTML: `/`, `/leadership`, `/about`, `/specialties`, `/schedule`, `/exams`, `/ratings`, `/articles`, `/news`, `/announcements`
- Дар `/exams` ва `/ratings` аввал рӯйхати ихтисосҳо нишон дода мешавад; баъди интихоби ихтисос саҳифаи ҷадвали он кушода мешавад.
- Кабинети омӯзгор: `/teachers/login` ва `/teachers/dashboard`
- Маълумоти JSON: `/api/home`, `/api/leadership`, `/api/specialties`, `/api/schedule`, `/api/posts`
- Филтр кардани хабарҳо: `/api/posts?category=news` ё `/api/posts?category=announcements`
- Маълумоти як мавод: `/api/posts/{post_id}`

Дар Netlify, `frontend/config.js`-ро ҳамин ҳолат нигоҳ доред:

```js
window.BACKEND_URL = "";
```

Дар Render Environment Variables-и зеринро пур кунед:

```env
ENVIRONMENT=production
DATABASE_URL=postgresql://...
SESSION_SECRET=коди_тасодуфии_ҳадди_ақалл_32_аломат
ADMIN_USERNAME=номи_админ
ADMIN_PASSWORD=рамзи_тасодуфии_ҳадди_ақалл_16_аломат
COOKIE_SECURE=true
CORS_ORIGINS=https://feim.netlify.app
BACKEND_ORIGIN=https://feim-l041.onrender.com
```

`script.js` функсияҳои `window.apiGet(path)` ва `window.apiSubmit(path, formData)`-ро барои дархостҳои frontend ба backend таъмин мекунад. Маълумоти cookie/session бо `credentials: "include"` фиристода мешавад.

Дар production backend бо `SESSION_SECRET`-и камаш 32 аломат, `ADMIN_PASSWORD`-и камаш 16 аломат, `COOKIE_SECURE=true` ва танҳо origin-ҳои HTTPS оғоз мешавад. Барои PostgreSQL пайвасти TLS ҳатмист. Сиррҳоро дар Render Environment Variables нигоҳ доред, на дар Git; калидҳоро маҳаллӣ созед ва ба касе нафиристед, масалан:

```sh
python3 -c 'import secrets; print(secrets.token_urlsafe(48))'
```

Backend Origin ва `CORS_ORIGINS`-ро ба доменҳои воқеии production мутобиқ кунед. Маҳдудкунии кӯшиши воридшавӣ дар ҳамин код дар ҳудуди як раванди сервер амал мекунад; барои муҳофизати пурратар MFA ва маҳдудкунии сатҳи CDN/WAF ё маҳдудкунии муштараки ҳамаи instance-ҳои серверро низ фаъол кунед.
