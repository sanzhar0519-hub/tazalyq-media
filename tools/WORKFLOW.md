# @tazalyq_kz — бір видео жасау және жариялау тәртібі

Бұл файл жоспарлы тапсырмалар үшін. Барлық стиль ережелері — `STYLE.md`.
Жарияланған видеолар — `../LOG.md` (фактілер қайталанбауы керек).

## 1. Факт таңдау
- `../LOG.md` ішінде жоқ, `STYLE.md` факт банкінен келесі фактіні ал.
- Банк таусылса — WebSearch арқылы жаңа тазалық/гигиена фактісін тауып, кемінде 1 сенімді дереккөзбен тексер (ғылыми зерттеу, ДДҰ, ресми ақпарат). Тексерілмеген фактіні ҚОЛДАНБА.

## 2. Сценарий (қазақша, 30–45 сек, ~90–110 сөз)
Хук-сұрақ → «Онда тыңда!» → факт/зерттеу → сан → «Яғни...» → кеңес → «Рас па, өтірік пе? Комментке жаз!»
- Сандарды сөзбен жаз. eleven_v3 эмоция тегтерін қос: [curious], [excited], [surprised], [serious], [warm], [laughs] т.б.
- Абзацтар арасында бос жол (кідіріс табу үшін).

## 3. Дауыс — ElevenLabs (ТЕК дауыс үшін)
- `creative_generate_speech`: voice_id `5Vp0RlwW50Qljjz3LC4k` («qalqan qulaq»), model `eleven_v3`, generations_count 1.
- `creative_get_generations` → full_res_url.
- Жүктеу: алдымен бұлттан `curl`. 403 болса → Санжардың Mac-індегі Claude браузерінде (mcp__remote-devices__Claude_Browser__*) сілтемені аш, JS: `const b=await fetch(location.href).then(r=>r.blob());const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='vo_NN.mp3';document.body.appendChild(a);a.click()` → ~/Downloads → `device_bash` арқылы «Новая папка/tazalyq_kz» папкасына көшір → `device_stage_files`.

## 4. Анимация және рендер
- `tools/scene.html` — үлгі: `RENDERERS.toilet / hands / japan` — әр видео — `RENDERERS.<атауы>=function(t,k,lt){...}` (k — көрініс нөмірі, lt — көрініс ішіндегі уақыт), seg.json ішінде "video":"<атауы>". Қосымша фондар: `bathroom()`, `restroom()`, `classroom()`, `street()`, `darkLab()`; кейіпкерлер: `student()`; құралдар: `plume()`, `clockFace()`, `pie()`, `personIcon()`, `notes()`, `broom()`, `qEnd()`. Функциялар: `kitchen()`, `lab()`, `host()` (тақия+шапан жігіт — ЖАЛҒЫЗ жүргізуші), `scientist()`, `bacterium()`, `sponge()`, `stamp()`, `cap()`, `card()`. Жаңа видеоға `render(t)` ішіндегі `switch` көріністерін және керек жаңа фондарды (дәретхана, аурухана, стадион, метро, мектеп...) жаз. Әйел кейіпкер, әже, кимешек, хиджаб — ЖОҚ.
- `ffmpeg silencedetect` (n=-32dB:d=0.15) → сөйлем шекаралары → `seg.json` {"seg":[[t,0],...],"dur":D}.
- Амплитуда (30 fps RMS, max→0.6) → `amp.json`.
- Поп сәттері → `pops.json`; `python3 tools/audio.py seg.json pops.json vo.mp3 mix.wav` (әуен + жұмсақ whoosh + поп).
- `python3 tools/render.py seg.json amp.json out.mp4 mix.wav` (1080×1920, 30fps, CRF 20 — СЫҚПА).
- 8–9 кадрды шығарып ӨЗІҢ ҚАРА: мәтін қиылмаған, кейіпкер дұрыс, логотип астында кішкентай.

## 5. GitHub-қа салу
- `videos/tazalyq_NN_<slug>.mp4` → commit → `git -c push.negotiate=true push origin HEAD`.
- URL: `https://raw.githubusercontent.com/sanzhar0519-hub/tazalyq-media/main/videos/<файл>`

## 6. Мақұлдау (МІНДЕТТІ)
- Видеоны (SendUserFile) + описаниені (SendUserMessage) жібер, push хабарлама жібер, «Жариялайын ба?» деп сұра.
- Санжар «иә» демейінше Buffer-ге ЕШТЕҢЕ жіберме.

## 7. Жариялау — Buffer
- Ұйым `6b0eda7046f1b6d34361b5d3`, арна `6b0edb528541f09ecb09dffb` (@tazalyq_kz).
- `create_post`: schedulingType automatic, metadata.instagram {type: reel, shouldShareToFeed: true}, assets [{video:{url, metadata:{thumbnailOffset:1500}}}].
- Белгіленген уақыт әлі келмесе: mode customScheduled, dueAt = слот уақыты (+05:00). Өтіп кетсе: shareNow.
- ~70 сек кейін `get_post` → status sent, externalLink.

## 8. Журнал
- `../LOG.md`-ге жол қос: күн, слот, файл, факт, Instagram сілтемесі. Commit+push.
