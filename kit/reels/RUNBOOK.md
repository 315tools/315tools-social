# 315tools 릴스(사용법 영상) 주간 제작 RUNBOOK

@315tools_official 에 매일 낮 12시(KST) 올라가는 사용법 릴스 7편을 매주 한 번에 만드는 방법. 카드뉴스와는 별개.
발행은 이 저장소의 GitHub Actions(`publish.yml`, 시간당 여러 번 예약 + 게시 시각 전 5시간 15분 안이면 기다렸다가 발행)가 한다. Business Suite 예약은 더 이상 쓰지 않는다.

## 규칙

- 매주 7편(하루 1편). 게시 기간 = 작업일(금) 다음 날 토요일 ~ 그다음 금요일, 매일 12:00 KST.
- 1080×1920 세로 MP4, 30fps, H.264/AAC, 30~45초 목표(최대 50초), 30MB 이하.
- 영어 AI 내레이션(Kokoro `af_heart`) + 영어 자막 + 효과음.
- **양식 v3 (2026-12-23 사용자 요청: 더 세련되고 부드럽고 자세하게)**. 남색 배경 하나로 끊김 없이 이어짐: 제목(휴대폰이 아래에서 대기) → 휴대폰이 올라오며 실제 사이트 조작 3~5단계(위쪽에 진행 막대 + 큰 제목 + 작은 설명 한 줄, 자막이 사이트 화면을 가리지 않음) → 정리 화면(체크 3줄 + 주소 버튼 + Link in bio) → 브랜드 마무리(315tools 로고 + three one five tools + 음성).
- **새 시나리오에는 자세한 설명을 꼭 넣기**: 장면마다 `note`(제목 아래 작은 글 한 줄, 45자 안팎: 왜 하는지·무엇이 달라지는지), `outro.recap`(이 도구로 할 수 있는 것 3줄, 각 34자 이내), `say`는 장면마다 1~3문장(누르는 법 + 왜/결과). 이미 화면에 보이는 말만 되풀이하지 않기. 사실만(도구에서 확인한 것).
- `intro.title` 은 38자 안팎(4줄 이내), `sub` 는 2줄 이내(`<br>` 로 나눔). 주소는 휴대폰 주소창과 음성에 나오므로 `sub` 에 주소를 쓰지 않아도 됨.
- **표지**: 영상과 함께 만들어지는 `<이름>.cover.jpg` 를 `cover.jpg` 로 같이 올리고 post.json 에 `"cover":"cover.jpg"` 를 꼭 넣기. 빠지면 프로필 목록에 제목 없는 사이트 화면만 보임(12/22까지의 문제).
- **발음 규칙**: 315tools 는 영어로도 "three one five tools"(한글 삼일오툴즈). `say`에 숫자 `315` 금지 — Kokoro가 "three hundred fifteen"으로 읽음. 주소는 "p d f dot three one five tools dot com"처럼 풀어 쓰기. 자막(`sub`)·화면 글자는 그대로 315tools.
- **누를 곳은 반드시 `point` → `press`**: 스포트라이트 + 앰버 테두리 + 손가락 + 말풍선("Tap ~"). 입력은 `type`으로 한 글자씩.
- 사이트(pdf·image·calc·paperwork·font·game·qr·text, 새 사이트가 생기면 포함)를 고르게. text = 315tools.com/text (2026-11-26 추가), game에는 팀 나누기·사다리타기가 추가됨. 같은 주에 한 사이트 최대 2편. 아래 "사용한 주제"와 겹치지 않게.
- 사이트에 실제로 있는 기능만. 영상 속 결과 수치(예: 3.5 MB → 199 KB)는 실제로 녹화된 값만 말하기.
- 데모 파일은 가상 데이터만(가상 회사 "Blue Peak Trading" 등). 실존 브랜드·인물 금지.

## 파일

| 경로 | 역할 |
| --- | --- |
| `kit/reels/rec/record.js` | 사이트를 실제로 조작하며 화면만 깨끗하게 저장 + 움직임 기록(timeline.json) |
| `kit/reels/rec/tts.py` | 시나리오의 `say` 문장 → 음성 wav |
| `kit/reels/rec/compose.py` | 휴대폰·확대·강조·제목·정리 화면을 그리고 음성·효과음·잔잔한 배경음을 합쳐 MP4 + 표지 |
| `kit/reels/rec/make_reel.sh` | 위 3개를 순서대로 실행 (한 편 만들기) |
| `kit/reels/rec/serve.py` | 사이트 저장소의 각 사이트를 로컬 포트로 띄움 |
| `kit/reels/rec/probe.js`, `probe_tab.js` | 새 시나리오용 버튼·입력칸 선택자 찾기 |
| `kit/reels/rec/contact.sh` | 여러 장면 PNG 를 한 장으로 모아 보기 |
| `kit/reels/rec/sheet.sh`, `bigsheet.sh` | 영상 10장 미리보기(검사용). bigsheet = 2줄×5장, 더 크게 |
| `kit/reels/rec/make_samples.py` | 데모 파일(가상 PDF·사진·로고) 생성 |
| `kit/reels/rec/make_qr_sample.js` | QR 읽기 편용 `samples/qr-menu.png` 생성 (serve.py 띄운 뒤 `node make_qr_sample.js`) |
| `kit/reels/rec/font_sheet.js`, `make_font_sheet.py` | 손글씨 시트 편용 `samples/handwriting-sheet.jpg` 생성: 사이트 시트 PDF 를 `sheet_dl/` 로 받고 오픈 폰트(`npm pack @fontsource/patrick-hand`)로 칸을 채운 사진 만들기 |
| `kit/reels/rec/make_product_samples.py` | 배경 제거·HEIC 편용 `samples/product-mug.jpg`, `IMG_0412~0414.heic` 생성 (`pillow-heif` 필요, make_samples.py 다음에 실행) |
| `kit/reels/rec/try.js` | 새 도구 미리 실행해 보기: `node try.js <url> steps.json` (단계: `{m:js}` 본문 · `{t:js}` 도구 칸 · `{up:sel,files}` · `{w:ms}` · `{shot:경로,full}` · `{ctl:1}` 보이는 칸 목록) |
| `kit/reels/scn/*.json` | 검증된 시나리오 84편 (1~12주차) |

## 만드는 순서

1. 사이트 저장소 `315tools/315tools` 준비 (녹화용, **쓰기 금지**). 예약 작업에 리포지토리로 붙어 있으면 이미 clone 돼 있으니 그 경로를 쓰고(`ls ..` 로 확인), 없으면:
   ```bash
   git clone --depth 1 https://github.com/315tools/315tools /home/claude/315tools
   ```
   아래 `serve.py` 인자는 그 저장소의 `sites` 폴더 경로로 바꿔 쓴다.
2. 작업 폴더 준비 (저장소 밖, 예: `/home/claude/rec`)
   ```bash
   mkdir -p /home/claude/rec && cp -r kit/reels/rec/* /home/claude/rec/ && cp -r kit/reels/scn /home/claude/rec/
   cd /home/claude/rec
   npm init -y && npm i @sparticuz/chromium@131 puppeteer-core@23
   npm pack @fontsource/noto-sans@5.1.0 && tar xzf fontsource-noto-sans-5.1.0.tgz
   python3 -m pip install --break-system-packages kokoro-onnx soundfile reportlab fonttools cairocffi opencv-python-headless pypdf cryptography pymupdf
   mkdir -p dl
   curl -L -o dl/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
   curl -L -o dl/voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
   python3 make_samples.py .
   python3 serve.py /home/claude/315tools/sites &   # 백그라운드
   ```
   - 포트: home 8080 · pdf 8081 · image 8082 · calc 8083 · paperwork 8084 · font 8085 · game 8086 · qr 8087
   - 텍스트 도구는 home 사이트 안에 있음: `http://localhost:8080/text/` (도구 바로가기 `#count` `#case` `#clean` `#lines` `#replace` `#compare`). 아웃트로 주소는 `315tools.com/text`.
   - `ls /home/claude/315tools/sites` 에 새 사이트가 있으면 `serve.py` 의 PORTS 에 추가하고 소개 편을 넣기.
   - 작업 환경에서는 *.315tools.com 직접 접속이 막혀 있어 저장소 원본을 띄워 녹화함(= 최신 main과 같은 화면).
3. 이번 주 7편 고르기: `scn/` 에서 안 쓴 것 우선, 모자라면 새 시나리오 작성
   - `node probe.js http://127.0.0.1:<포트>/ shot.png` 로 버튼·입력칸 선택자 확인 후 작성
   - 결과 화면 문구는 미리 한 번 실행해 확인해서 `waitFor` 에 사용
   - 사이트가 여러 언어/나라 블록을 숨겨 두고 있어(예: paperwork 국가 가이드) `text` 선택자는 화면에 보이는 요소만 잡음. 대문자로 보이는 제목도 실제 textContent는 소문자일 수 있음(CSS uppercase)
4. 한 편씩 **순서대로** 만들기 (한 편에 3~4분. 움직임은 컴퓨터 속도와 상관없이 항상 고른 30fps)
   ```bash
   KOKORO_DIR=dl ./make_reel.sh scn/<id>.json reels/<id>.mp4
   ```
5. **검사**: `./bigsheet.sh reels/<id>.mp4 sheet.png` 와 표지를 직접 열어 확인 — 강조 테두리가 누르는 버튼 위에 있는지, 결과 화면이 나오는지, 제목·설명이 두 줄을 넘지 않는지, 길이 50초 이하. `WARN target outside the safe area` 가 나오면 그 동작 앞에 `scroll` 을 넣기. 문구만 고칠 때는 `KEEP=폴더` 로 만든 뒤 `python3 compose.py scn/<id>.json 폴더/rec 폴더/vo reels/<id>.mp4` 만 다시(장면 수가 같을 때). 인스타 화면에 가려지는 아래쪽 1/4 에는 중요한 것이 오지 않게.
   - 화면 아래쪽 대상은 `point` 가 알아서 위로 스크롤함. 누른 뒤 결과가 다른 곳에 나오면 `scroll` 로 결과를 보여 주기(예: `scn/game-wheel.json`)
   - v2 시나리오에 있는 `rv-sub` 관련 `mainEval` 은 이제 필요 없음(있어도 문제없음)
   - game 사이트는 사이트 애니메이션도 영상 시계에 맞춰 돌아감. 다른 사이트에서 필요하면 시나리오에 `"clock":true`. 배경음을 빼려면 `"music":false`
6. 날짜별 폴더에 넣기: `docs/posts/<YYYY-MM-DD>/reel/reel.mp4` + `cover.jpg` + `post.json`
   ```json
   {"date":"2026-11-07","type":"reel","topic":"<시나리오 id>","video":"reel.mp4","cover":"cover.jpg","caption":"<영문 본문>","status":"ready"}
   ```
   - caption: 영문만, 이모지 약간, 단계 번호, "Link in bio", 해시태그 5~6개, **마지막 해시태그 뒤 공백 1개**. 한국어 번역은 넣지 않음.
7. `python3 scripts/publish.py --dry-run` → 7편이 대기 목록에 있는지 확인
8. `git add` / `commit` / `pull --rebase` / `push` (카드뉴스가 먼저 push 했을 수 있으니 pull --rebase 필수)
9. 확인용 `reels-captions-weekN.txt`(날짜·파일명·영문 본문·[한국어 번역])를 사용자에게 보내고, 녹화 중 사이트 버그를 발견하면 함께 알리기. 문제 있는 편은 그 `post.json` 의 `status` 를 `"hold"` 로.
10. 아래 "사용한 주제"에 이번 주 추가, 새 시나리오는 `kit/reels/scn/` 에 추가, 고친 스크립트는 `kit/reels/rec/` 에 반영 후 commit.

**이미 그 주 `docs/posts/<날짜>/reel/` 이 있으면 새로 만들지 말고**, 7일이 다 있는지만 확인한다.

## 시나리오 형식 (`scn/<id>.json`)

- `url`(로컬 포트), `frame`(도구가 iframe 안이면 생략 = `#tool-frame`, calc·game처럼 본문에 있으면 `false`), `prep`(녹화 전 동작)
- `intro{kicker,title,sub,url,say}` · `scenes[{say,sub,note,actions}]` · `outro{title,recap[3],chips[3],url,say}` (본보기: `scn/image-blur.json`, `scn/image-wallpaper.json`, `scn/game-wheel.json`)
- `say` = 읽는 문장(주소는 풀어서, 숫자 315 금지), `sub` = 자막(`<em>`은 앰버, `<br>` 줄바꿈). 장면 길이는 음성 길이에 자동으로 맞춤.
- 동작: `scroll{sel,main?,text?,offset,ms}` · `point{sel,main?,text?,up?,label,ms}` · `press{noclick?,keep?,ms}` · `type{sel,main?,text,cps,nochange?}` · `select{sel,main?,value}` · `upload{sel,files:["$SAMPLES/..."]}` · `waitFor{text|re|gone,timeout,ms}` · `draw{sel,glyphs:["A","B","C"] 또는 ["sig"],next}` · `drag{sel,label,from?:{fx,fy},to:{sel,fx,fy}}` · `unpoint` · `wait{ms}` · `frameEval{js}` · `mainEval{js}` · `clickLoop{sel}`
  - `main:true` = 본문(도구 선택 패널 등), 없으면 도구 칸(iframe). `text` = 그 글자를 포함한 가장 안쪽의 보이는 요소, `up:n` = 부모로 n단계
  - 탭 버튼을 누르면 사이트가 스스로 스크롤하므로 press 뒤 강조는 자동으로 걷힘(`keep:true`로 유지)
  - qr 사이트 탭(`a.tab`)은 누르면 다른 페이지(/wifi/, /vcard/ 등)로 이동 → `url`을 그 페이지로 시작하고 탭은 `press{noclick:true}`. 연락처 카드 경로는 `/vcard/`
  - pdf 사이트는 도구마다 SAMPLE 파일이 미리 들어 있음 → 여러 파일 도구(merge·split)는 prep `clickLoop button[data-a=rm]`, 안내 상자는 `details.guide` 닫기
  - `point` 에 `fin:"corner"` 를 주면 손가락이 요소 오른쪽 아래에 놓여 QR·미리보기를 가리지 않음
  - pdf 이미지→PDF 는 clickLoop 로 SAMPLE 이 안 지워짐(숨은 다른 도구의 버튼을 먼저 누름) → 탭을 누른 뒤 `frameEval` 로 보이는 `button[data-a=rm]` 만 눌러 지움 (`scn/pdf-img2pdf.json` 참고)
  - 결과 숫자를 point 할 때 `fin:"corner"` 를 주면 손가락이 숫자를 가리지 않음. game 세계 미니게임의 가위바위보 결과는 매번 달라지므로 승패를 말하지 않기
  - `brand:false` 면 브랜드 마무리 생략, `brand_say` 로 마무리 음성 변경

  - text 도구(2026-11-26): 탭은 바깥 페이지의 `a.tab#tab-count` … `#tab-compare`, 도구는 밀폐 프레임 `#tool-frame` 안. 프레임 안 선택자: 글 상자 `#txt`, 예시 넣기 `#b-sample`, 글자수 `#c-chars`·`#c-nospace`, 제한 `#limit`, 대소문자 `[data-case=upper|lower|title|sentence]`, 정리 `#n-breaks` + `#n-run`, 줄 `[data-line=az|dedupe|number|shuffle]`, 찾아 바꾸기 `#r-find` `#r-with` `#r-run`, 비교 `#d-sample` `#d-run`. 탭을 누른 직후에는 프레임 높이가 바뀌므로 다음 동작 전에 잠깐 기다리기
  - game 새 탭(2026-11-26): `.tab[data-tab=team]` → `#tNames` `#tCount` `#tRun`(결과 `#tOut .team`), `.tab[data-tab=ladder]` → `#lNames` `#lResults` `#lRun`, 이름 버튼 `#lTop .lname`(누르면 약 2초 애니메이션), 모두 보기 `#lReveal`. 주소 `#team` `#ladder` 로 바로 열림
  - (2026-12-04) paperwork: 탭을 바꾼 뒤 `frameEval` 로 `#btn-sample` 을 한 번 더 누르면 문서 번호가 그 서류 것(DN-… 등)으로 바뀜. "Shipment & terms"(`#sec-ship`)는 접혀 있어 그 안의 칸(`#f_meta_tracking` 등)은 `#sec-ship summary` 를 먼저 press 해야 point 가 맞음
  - (2026-12-04) pdf 페이지 정리: 타일 버튼 `#o-tiles .tile:nth-child(n) button[data-a=rotr|rotl|del|left|right]`, 저장 `#organize-go`(글자가 "Save N pages"로 바뀜), 완료 `#organize-msg`. qr 읽기: `/reader/`, `#scan-file` `#scan-goes` `#scan-copy`(처음엔 사이트 예시 QR 이 들어 있음). text 비교: `#d-a` `#d-b` `#d-run` `#d-out`. calc 인플레이션: `#infl_amount` `#infl_years` `#infl_rate` `#r_infl div.rbig`
  - 이미지 변환은 JPG→PNG 로 하면 "671% larger" 가 빨갛게 나옴 → PNG→JPG(`samples/trip-photo.png`)로 보여 주기
  - (2026-12-11) text 정리: 체크칸은 `#n-trim` `#n-spaces` `#n-empty` `#n-breaks` `#n-para` `#n-tabs`(label 은 `up:1`), 실행 `#n-run`. `type` 의 text 에 `\n` 을 넣으면 여러 줄 붙여넣기처럼 보임(cps 40). 글 상자를 point 하기 전에 자막 `top` 을 걷어야 첫 줄이 안 가려짐
  - (2026-12-11) pdf 비교: `#tab-compare`, `label[for=in-compareA]`·`#in-compareA`(원본), `#in-compareB`(바뀐 버전), `#compare-go`, 결과 문구 "N lines removed, N lines added". 데모 파일 `samples/agreement.pdf` + `agreement-v2.pdf`
  - (2026-12-11) image 콜라주: `#tab-collage`, 배치 `#clLayout`(auto·c2·c3·row·col·big1), 만들기 `#process`, 결과 그림 `#resimg`(만든 뒤에는 `#view` 가 숨겨짐), 결과 줄 `li.combo`. 데모 사진 `samples/photo-lake|desert|night.jpg`
  - (2026-12-11) calc 실수령액: `#salary_gross` `#run_salary` `#r_salary div.rbig`, 표 `#r_salary table`. 녹화 환경 기본값은 United States · California(나라·주에 따라 결과가 달라지므로 말할 때 주 이름 포함)
  - (2026-12-11) paperwork 세금계산서: 양식 `#f_taxCountry`(KR·JP·EU·UK·AU·US·GENERIC·ID·BR·MX·CN·VN). 예시 데이터는 한국어·KRW 로 들어오므로 EU 양식을 보여 줄 땐 `frameEval` 로 `#f_docLang`=en, `#f_meta_currency`=EUR 로 맞춤
  - (2026-12-11) game 윷놀이: 나라 검색 "Korea" → 카드에 id 를 붙여(`mainEval`) 찾기, 던지기 `#ythrow`(약 1.5초), 결과 `#yres`(매번 다름 — 결과를 말하지 않기). 술자리(Drinking) 게임은 릴스 주제로 쓰지 않기

  - (2026-12-18) drag 에 `from:{fx,fy}` 를 주면 요소 가운데가 아니라 그 비율 지점에서 끌기 시작(사진 위에 상자 그리기). image 얼굴 흐리기: `#tab-blur`, 사진 `#view` 위를 drag 하면 모자이크 상자, 적용 `#process`(글자 "Apply"), 결과 `#resimg`. 데모 `samples/parcel.jpg`(가상 송장, 상자 from 0.205,0.31 → to 0.475,0.5)
  - (2026-12-18) image 배경화면: `#tab-wall`, 기종 `#fBrand` `#fModel`, `button` text "Show whole photo", 폰 미리보기 `#fPrev`, 저장 `#process` 글자는 **"Convert"**(도구마다 Apply/Convert 로 다름 — 자막 맞추기), 결과 `#resimg`. 이미지 편은 prep 에서 `#autoSave` 체크 해제
  - (2026-12-18) pdf 양식 채우기: `#tab-form`, `#in-form`, 칸 `#ff-0`… (select·checkbox 포함, checkbox 는 `up:1`), 저장 `#form-go`, 완료 `#form-msg` "Done. Your file is ready." 데모 `samples/signup-form.pdf`(AcroForm)
  - (2026-12-18) calc 은퇴: `button.tab` text "Retirement", `#retire_age` `#retire_mon` … `#run_retire`, 결과 `#r_retire div.rbig` `.rlist`. qr 코드 아래 문구 `#d-caption`. game Bầu Cua: 칸 `.bc-cell[data-b=0~5]`, 흔들기 `#sheet button` text "Shake", 주사위 `#bdice`(결과 매번 다름)

  - (2026-12-25) 음성(tts.py)은 한 편에 40초쯤, 녹화·합치기는 3편을 동시에 돌려도 됨(4코어에서 7편 약 5분). 음성만 먼저 다 만들어 길이를 확인하면 빠름
  - (2026-12-25) image GIF: `#tab-gif`, `#gfDelay` `#gfWidth` `#gfLoop` `#files`, 만들기 `#process`, 결과 `#resimg`. 움직이는 결과는 `point` 대신 `wait` 로 보여 줘야 영상에서도 움직임
  - (2026-12-25) pdf 암호 해제: `#tab-protect` 에 잠긴 파일(`samples/agreement-locked.pdf`)을 넣으면 `button[data-v=unlock]` 로 자동 전환, 암호 `#p-pw3`, 실행 `#protect-go`, 완료 `#protect-msg`
  - (2026-12-25) qr: 주소·색 칸은 `type` 으로 한 글자씩 넣으면 중간에 빨간 오류가 뜨고 칸이 밀림 → `select` 동작으로 한 번에 넣기(붙여넣기처럼). 전체 화면 `#big-btn` → `#big-img`
  - (2026-12-25) paperwork 디자인: 로고 `label` text "Choose logo"·`#logo-file`·`#logo-box`, `#sec-design summary`, 색 조합 `button.preset[data-idx="0~8"]`, 미리보기 머리글 `#sheet .hdr`. 예시 데이터에 실제 은행 이름이 있으니 prep 에서 은행 칸을 비우기
  - (2026-12-25) font 시트: 글자 묶음 `button.pk`, `#pdfBtn`, 사진 `#fileinput`, 인식 결과 "65 of 65 boxes", 시험 입력 `#ptext`, 만들기 `#build`, 완료 `#status` "Saved:". Latin 만 고르면 숫자·느낌표는 기본 글꼴로 나오므로 입력하지 않기
  - (2026-12-25) game 아래에서 올라오는 창의 버튼은 화면 맨 아래라 가려짐 → `mainEval` 로 `#sheet .sheet-box` 의 paddingBottom 을 190px 로(`scn/game-stop.json`). Stop: `#lgo` `#ll` `#lstop`, 결과 문구 `#sheetBody #msg`

  - (2027-01-01) image HEIC: `#tab-heic`, `#process`(글자 "Convert"), 완료 문구 "Done: 3", 묶음 저장은 글자에 ZIP 이 있는 버튼. 배경 제거: `#tab-bgremove`, `#process`(글자 "Remove background"), 완료 "Done: 1"(AI 모델은 사이트 저장소에 있어 녹화 환경에서도 됨)
  - (2027-01-01) pdf 서명 글자 입력: `button[data-v=type]` `#g-name`, 서명 그림 `#g-stage .sig`(끌기 to fx 0.27, fy 0.728 이면 agreement.pdf 서명 줄 위), 완료 `#sign-msg`
  - (2027-01-01) calc 복리: `#comp_init` `#comp_monthly` `#comp_rate` `#comp_years`, 결과 `#r_comp div.rbig`(입력하면 바로 바뀜). qr 인쇄 설정: `#d-ecc`(L·M·Q·H) `#d-size`(512~4096) `#dl-svg`
  - (2027-01-01) game Generala: `#hroll`, 주사위 `#hrow .hdie`(누르면 Kept), 안내 `#sheetBody #msg`. 결과가 매번 달라 남길 주사위는 `mainEval` 로 고름
  - (2027-01-01) paperwork 는 서류 탭을 바꿔도 입력한 내용(문서 번호 포함)이 그대로 남음. 예시 데이터에는 실제 은행·선사 이름이 있으니 가상 데이터를 prep 에서 직접 넣기(`scn/paperwork-convert.json`)

## 알려진 사이트 버그 (2026-10-23)

- paperwork 패킹리스트: 포장 수량 입력 중에는 CBM 칸이 맞게(예: 4.32) 나오지만 칸을 벗어나면(change) 0으로 돌아감. 미리보기 합계는 정확. → 영상은 `type{nochange:true}` 로 입력 중 상태를 보여 줌. 사이트가 고쳐지면 nochange 빼도 됨.
- (2026-10-30) paperwork 영수증(Receipt): 기본 세율 10%가 "Amount received"에 더해지는데(예: 품목 $1,200 → $1,320) 미리보기에 소계·세금 줄이 없음. 고쳐지기 전엔 영수증 편 만들지 않기.

- (2026-11-13) pdf: 도구 선택 패널에서 탭을 바꾸면 주소는 /protect/ 등으로 바뀌지만 아래 안내 글은 "How to merge PDF files"(병합) 그대로 남음. 영상엔 큰 지장 없음.
- (2026-11-27) game 사다리타기: 폰 폭(390px 이하)에서 이름·결과 입력칸 두 개가 카드 오른쪽 테두리 밖으로 8px쯤 삐져나옴(360px 에서는 양쪽으로 더 나옴). 영상엔 큰 지장 없음.
- (2026-12-04) text 글 비교: 한 줄만 바뀌어도 요약이 "1 lines added, 1 lines removed" 로 나옴(단수형 line 이어야 함). 영상엔 큰 지장 없음.
- (2026-12-11) game 세계 미니게임 Lotería: 규칙 설명은 "54 picture cards" 인데 폰으로 하기 화면은 "Deck of 52"(카드 목록이 52장). 영상에는 쓰지 않음.
- (2026-12-25) paperwork: 폰 폭(640px 이하)에서 문서 미리보기의 품목 표가 깨짐(머리줄이 사라지고 칸이 2열 상자로 쌓임). 입력 표를 카드로 바꾸는 `@media (max-width:640px) table.items` 규칙이 같은 class 를 쓰는 미리보기 표에도 걸림. 내려받은 PDF 는 정상. → 영상은 미리보기 머리글(`#sheet .hdr`)을 강조.
- (2026-12-25) font: 한 장일 때 "1 sheets", "Download sheet PDF (1 pages)" 로 나옴(단수형이어야 함). 영상엔 큰 지장 없음.
- 작업 환경 메모: `pip` 과 `python3` 이 서로 다른 파이썬을 가리킬 수 있음 → `python3 -m pip install --break-system-packages ...` 로 설치. 시스템 PIL 이 깨져 있으면 `python3 -m pip install --break-system-packages --ignore-installed pillow numpy`. paperwork 는 networkidle0 가 끝나지 않아 probe_tab.js 대신 waitUntil:'load' 로 확인.

## 사용한 주제

- **1주차** 10/17~10/23: pdf-merge(토) / game-wheel(일) / image-compress-kb(월) / calc-vat(화) / paperwork-quote(수) / font-handwriting(목) / pdf-compress(금)
- **2주차** 10/24~10/30 (로고 마무리·'three one five' 발음 첫 적용, 첫 GitHub 자동 발행): qr-wifi(토) / game-namedraw(일) / pdf-sign(월) / image-social(화) / calc-tip(수) / paperwork-packing(목) / qr-logo(금)
- **3주차** 10/31~11/6 (10/30 예약 실행은 push 403 → 10/31 대화에서 같은 시나리오로 다시 녹화해 등록): pdf-split(토) / game-dice(일) / image-exif(월) / calc-discount(화) / qr-contact(수) / paperwork-customs(목) / pdf-watermark(금)
- **4주차** 11/7~11/13: qr-email(토) / game-coin(일) / pdf-numbers(월) / image-resize(화) / calc-loan(수) / paperwork-po(목) / calc-margin(금)
- **5주차** 11/14~11/20 (scn 28편 소진 → 새 시나리오 7편): pdf-protect(토) / game-number(일) / image-favicon(월) / calc-compound(화) / qr-sms(수) / paperwork-invoice(목) / pdf-to-image(금)
- **6주차** 11/21~11/27 (새 시나리오 7편): image-crop(토) / game-world(일) / pdf-img2pdf(월) / calc-percent(화) / qr-barcode(수) / paperwork-proforma(목) / calc-savings(금)
- **7주차** 11/28~12/4 (새 시나리오 7편, text 사이트·game 새 탭 첫 소개): text-count(토) / game-team(일) / pdf-text(월) / image-colors(화) / calc-breakeven(수) / game-ladder(목) / qr-text(금)
- **8주차** 12/5~12/11 (새 시나리오 7편): text-case(토) / qr-scan(일) / pdf-organize(월) / image-convert(화) / calc-inflation(수) / paperwork-delivery(목) / text-compare(금)
- **9주차** 12/12~12/18 (새 시나리오 7편): text-clean(토) / game-yut(일) / pdf-compare(월) / image-collage(화) / calc-takehome(수) / paperwork-tax(목) / text-lines(금)
- **10주차** 12/19~12/25 (새 시나리오 7편): text-replace(토) / game-baucua(일) / pdf-fillform(월) / calc-retire(화) / qr-sign(수) / image-blur(목) / image-wallpaper(금) — 목·금 2편은 12/23 대화에서 v3 양식으로 다시 만들어 교체
- **11주차** 12/26~1/1 (새 시나리오 7편, 모두 v3): image-gif(토) / game-stop(일) / pdf-unlock(월) / calc-loan-years(화) / qr-screen(수) / paperwork-brand(목) / font-sheet(금)
- **12주차** 1/2~1/8 (새 시나리오 7편): calc-start-early(토) / game-generala(일) / pdf-sign-type(월) / image-heic(화) / qr-print(수) / paperwork-convert(목) / image-bgremove(금)

### 아직 안 쓴 기능 (아이디어)

이미지 증명사진(실제 얼굴 사진 필요 — 보류) / 서류 영수증(버그 고쳐진 뒤 — 2027-01-01 확인 시 아직 소계·세금 줄 없음) / 게임 세계 미니게임의 다른 나라·게임(Mölkky·Antakshari 등) / 폰트 한글
