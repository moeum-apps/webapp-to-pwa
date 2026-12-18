---
name: webapp-to-pwa
description: >
  단일 HTML(또는 정적) 웹앱을 PWA로 바꿔 안드로이드·PC에서 "앱 설치"(홈 화면 추가)가
  뜨게 만드는 스킬. manifest.json·서비스워커(sw.js)·아이콘 3종을 만들고 head를 손봐서
  설치 조건을 채운 뒤 Vercel에 배포하고 라이브로 검증한다. "PWA로 만들어줘", "앱 설치 뜨게",
  "홈 화면에 추가되게", "모바일 앱처럼 설치", "add to home screen", "이거 PWA로",
  "서비스워커 넣어줘", "manifest 만들어줘"를 말하거나, 이미 배포된 웹앱을 폰에 설치해서
  쓰고 싶다고 하면 반드시 사용한다. APK/네이티브 포장이 아니라 웹 그대로 설치형으로 만들 때.
  네이티브 APK가 필요하면 web2apk, 새 앱 제작은 app-factory를 쓴다.
---

# webapp-to-pwa

일반 웹앱을 **PWA(Progressive Web App)**로 바꾼다. 목표는 딱 하나 — 안드로이드 크롬과 PC 크롬/엣지에서 **"앱 설치"** 가 떠서, 홈 화면 아이콘으로 전체화면 앱처럼 열리게 하는 것. 앱 코드는 그대로 두고 재료 3개(`manifest.json`·`sw.js`·아이콘)와 head 몇 줄만 더한다.

설치 안 한 사람은 여전히 브라우저에서 똑같이 쓴다 — PWA는 얹는 것이지 갈아엎는 게 아니다.

## 먼저 이해하고 시작 (게으름은 코드에만, 읽는 데는 아니다)

바꿀 앱의 **배포 구조**와 **인라인 스크립트 구조**를 먼저 파악한다. 이걸 건너뛰면 빌드가 죽거나(아래 함정 2) 로그인이 깨진다(함정 3). 순서:

1. 프로젝트 폴더를 본다: `index.html`, `build.py`, `dist/`, `vercel.json`, `.vercelignore`, `.vercel/project.json`, `fonts/`.
2. `vercel.json`의 `outputDirectory`를 확인해 **배포 루트가 어디인지** 정한다 (아래 "배포 구조 두 갈래").
3. `index.html`에서 `<style>`·`<script>` 개수, `</head>`·`</script>` 위치, 기존 favicon, 테마 색 CSS 변수를 찾는다.
4. 로그인/외부 API(Supabase·Firebase 등)를 쓰는지 본다 → 함정 3 대비.

## 배포 구조 두 갈래 (파일 놓을 위치가 갈린다)

PWA 파일(manifest·sw·아이콘)은 **배포되는 루트**에 있어야 한다. `sw.js`가 루트에 있어야 서비스워커 scope가 `/`가 되고, `manifest`·아이콘도 `/`에서 받아진다. 그런데 Vercel 프로젝트마다 루트가 다르다:

- **(A) 루트를 그대로 배포** — `vercel.json`에 `outputDirectory`가 없다(cleanUrls만 있거나 거의 빔). 빌드 스텝 없음. → PWA 파일을 **프로젝트 루트에 직접** 만든다. 그게 곧 배포물.
- **(B) 빌드형(원본→dist/)** — `build.py`가 단일 HTML을 `dist/{index.html,style.css,app.js,...}`로 쪼개고, `vercel.json`에 `"outputDirectory":"dist"`, `.vercelignore`가 원본을 가린다(소스보기 커튼). → PWA 파일을 **원본 위치에 두고 `build.py`가 `dist/`로 복사**하게 한다(og.png·fonts와 똑같이). `dist/`에 직접 떨구면 다음 빌드에서 관리가 어긋난다.

어느 쪽이든 **head 수정과 SW 등록 코드는 원본 `index.html`에** 넣는다 — (B)의 build.py는 `<style>`/`<script>` 블록만 갈아끼우고 나머지 head는 그대로 통과시키므로 head 태그가 dist로 따라간다.

## 함정 3개 (방금 두 번 배운 것 — 여기서 시간 아낀다)

### 함정 1 — 아이콘이 없다
파비콘은 보통 인라인 SVG 한 개뿐이라 **정사각 PNG 아이콘이 없다**. OG 이미지(og.png)는 가로 카드라 못 쓴다. → `scripts/make_icons.py`로 **로컬에서 무료 생성**(PIL). 테마색 배경 + 강조색 원 + 앱 첫 글자/이름. 유료 API 0.

### 함정 2 — build.py의 `<script>` 1개 가드
(B) 구조의 `build.py`는 보통 "`<style>` 정확히 1개, `<script>` 정확히 1개 아니면 중단" 가드가 있다. **SW 등록을 새 `<script>` 태그로 넣으면 빌드가 죽는다.** → SW 등록 코드는 **기존 `<script>` 블록 맨 끝에 병합**해서 app.js로 흘려보낸다. (인라인 SVG 파비콘의 `%3Cscript` 같은 건 안 세지므로 무시.)
(A) 구조엔 가드가 없어 아무렇게나 넣어도 되지만, 일관성을 위해 똑같이 기존 스크립트 끝에 병합한다.

### 함정 3 — 로그인/외부 API 앱은 서비스워커가 로그인을 깰 수 있다
서비스워커 `fetch` 핸들러가 **모든 요청을 가로채면** Supabase 로그인·OAuth 리다이렉트·동기화가 엉킨다. → `sw.js`는 **same-origin GET만** 처리하고, cross-origin(Supabase·CDN 등)과 GET이 아닌 요청(POST 등)은 `return`으로 **그대로 통과**시킨다. OAuth 콜백은 같은 오리진 "/"로 돌아오는 네비게이션이라 network-first로 신선하게 받으면 되고, 해시 토큰은 서버로 안 가니 캐시와 무관하다.

## 작업 순서

### 1. 아이콘 생성
`scripts/make_icons.py`를 쓴다. 인자로 출력 폴더·배경색·강조색·라벨(앱 첫 글자나 짧은 이름)·(선택)브랜드 폰트(woff2도 자동 ttf 변환)를 준다. 192·512·512-maskable 3장이 나온다. maskable은 원을 안전영역(중앙 80%) 안에 넣어 마스크에 안 잘리게 한다.

```
python <스킬경로>/scripts/make_icons.py --out <배포루트> --bg "#f4ede0" --accent "#2f5bd7" --label "모음" --font <경로/폰트.woff2>
```

폰트를 안 주면 시스템 폰트(Windows는 맑은고딕 볼드)로 떨어진다. 라벨은 1~2글자가 제일 깔끔하다. 생성 후 한 장을 **눈으로 확인**한다(Read).

### 2. manifest.json
배포 루트(또는 (B)면 원본 위치)에 만든다. `assets/manifest.template.json`을 복사해 채운다:
- `name`·`short_name`: 앱 이름. `start_url`·`scope`: `/`. `display`: `standalone`.
- `theme_color`·`background_color`: **앱 배경 실제 색**(대개 body 배경 CSS 변수). 파랑 같은 강조색보다 실제 배경색이 상태바와 자연스럽다.
- `icons`: 192(any)·512(any)·512(maskable) 셋 다.

### 3. sw.js
`assets/sw.template.js`를 복사한다. 손댈 곳:
- `CACHE` 이름에 **앱 구분 + 버전**(예: `myapp-v1`). 다음에 강제 갱신할 때 v2로 올린다.
- `CORE` 배열엔 **실제 존재하는 파일만**. 단일 HTML 인라인 앱은 `style.css`/`app.js`가 없다 — 넣지 마라(precache가 조용히 실패). 보통 `"/"`, 폰트, 아이콘, og.png 정도.
- fetch 핸들러(same-origin GET only, network-first, 캐시 폴백)는 **그대로 둔다** — 함정 3의 방어가 여기 들어 있다.

### 4. head + SW 등록 (원본 index.html)
head의 favicon 줄 근처에 추가:
```html
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#앱배경색">
<link rel="apple-touch-icon" href="/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="앱이름">
```
SW 등록은 **기존 `<script>` 맨 끝에** 병합(함정 2):
```js
/* PWA 서비스워커 등록 */
if("serviceWorker" in navigator){
  addEventListener("load", function(){
    navigator.serviceWorker.register("/sw.js").catch(function(){});
  });
}
```

### 5. 빌드 (B 구조만)
`build.py`가 PWA 정적 파일도 `dist/`로 복사하게 한다(og.png 복사 블록 옆에 한 덩어리 추가):
```python
for name in ["manifest.json", "sw.js", "icon-192.png", "icon-512.png", "icon-512-maskable.png"]:
    p = ROOT / name
    if p.exists():
        shutil.copy2(p, DIST / name)
    else:
        print(f"경고: {name} 없음 — PWA 설치 조건이 깨진다")
```
그다음 `python build.py` 실행, `dist/`에 6개 파일 다 있는지 확인.

### 6. 커밋
되돌릴 수 있는 로컬 작업이라 묻지 말고 커밋한다(저장 지점). 해당 앱 폴더만 스테이징(다른 폴더 변경분 섞지 말 것). **push·배포는 별개 — §7 아래**.

### 7. 배포 + 라이브 검증
Vercel 배포는 CLI로: 앱 폴더에서 `vercel --prod --yes`. **배포는 되돌리기 성격이라 사용자 승인을 먼저 받는다.**
배포 후 **실 URL을 curl로 눈으로 검증**:
```bash
for u in manifest.json sw.js icon-192.png icon-512-maskable.png; do
  curl -s -o /dev/null -w "%{http_code} %{content_type}\n" "https://<도메인>/$u"; done
```
**핵심 체크: `sw.js`가 `application/javascript`(또는 `text/javascript`)로 나와야 한다.** 서비스워커는 스크립트가 JS MIME이 아니면 등록을 거부한다. Vercel은 자동으로 맞다.

### 8. 사용자에게 폰 설치 체크리스트 전달
내가 못 하는 관통(실기기)이라 5분 안에 끝낼 준비물을 건넨다:
1. 안드로이드 크롬으로 URL 접속 (로그인 앱이면 먼저 로그인)
2. 잠깐 있다 새로고침 (서비스워커 첫 등록·활성화)
3. ⋮ → "앱 설치" (또는 하단 배너) / PC는 주소창 끝 설치 아이콘
4. 홈에 아이콘 뜨면 성공

## 설치 조건 체크리스트 (보고용)

작업 끝나면 이 표로 검증 결과를 **검증된 것/실기기 확인 필요**로 갈라 보고한다:

| 조건 | 확인 방법 |
|---|---|
| HTTPS | Vercel 자동 |
| manifest 연결·유효 | curl 200 + name/start_url/display/icons 파싱 |
| 아이콘 192·512·maskable | curl 200 셋 다 |
| theme-color meta | head에 존재 |
| 서비스워커 + fetch 핸들러 + JS MIME | sw.js 200 + `application/javascript` |
| apple-touch-icon | head에 존재 |
| 앱 안 깨짐 | 화면 렌더 확인 |
| **설치 배너·SW 활성화** | **실 HTTPS 폰에서만** (인앱 프리뷰 브라우저는 SW를 샌드박스로 막음 — 여기서 실패해도 코드 문제 아님) |

## 마무리
변경한 파일과 검증 결과를 작업 기록에 남기고, 실기기 확인만 사용자 몫으로 남긴다.

## 번들 파일
- `scripts/make_icons.py` — 아이콘 3종 생성기(PIL, woff2→ttf 자동, maskable 안전영역).
- `assets/manifest.template.json` — manifest 뼈대.
- `assets/sw.template.js` — 서비스워커(함정 3 방어 내장).
