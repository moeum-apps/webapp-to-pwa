# webapp-to-pwa

단일 HTML이나 정적 웹앱을 PWA로 바꿔, 안드로이드 크롬과 PC 크롬·엣지에서 "앱 설치"(홈 화면 추가)가 뜨게 만드는 Claude 스킬입니다.

## 하는 일

- `manifest.json`, 서비스워커(`sw.js`), 아이콘 3종(192·512·512-maskable) 생성
- `index.html`의 head와 서비스워커 등록 코드 정리
- 배포 후 실제 URL로 manifest·서비스워커·아이콘 응답 확인
- 로그인·외부 API를 쓰는 앱에서 서비스워커가 요청을 가로채지 않도록 same-origin GET만 처리

## 설치

```bash
git clone https://github.com/moeum-apps/webapp-to-pwa.git ~/.claude/skills/webapp-to-pwa
```

Windows PowerShell:

```powershell
git clone https://github.com/moeum-apps/webapp-to-pwa.git "$env:USERPROFILE\.claude\skills\webapp-to-pwa"
```

## 사용

Claude에서 "PWA로 만들어줘", "홈 화면에 추가되게", "앱처럼 설치되게", "서비스워커 넣어줘"처럼 말하면 됩니다. 전체 절차는 [SKILL.md](SKILL.md)에 있습니다.

## 포함 파일

- `SKILL.md`
- `assets/manifest.template.json`
- `assets/sw.template.js`
- `scripts/make_icons.py` — 아이콘 3종 생성기 (Pillow, woff2→ttf 자동 변환, maskable 안전영역)

## 참고

- 아이콘 생성에는 Python과 Pillow가 필요합니다.
- 배포와 라이브 확인은 Vercel CLI 기준으로 적혀 있습니다.
- 앱 설치와 서비스워커 활성화는 실제 HTTPS 폰에서 확인해야 합니다.
