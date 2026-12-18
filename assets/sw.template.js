/* 서비스워커 — 캐시명 버전(예: myapp-v1)을 올리면 강제 갱신 배포됨 */
const CACHE = "APP-v1";                 // ← 앱 구분 + 버전으로 바꾼다
const CORE = [                          // ← 실제 존재하는 파일만! 단일 HTML 인라인 앱은 style.css/app.js 없음
  "/",
  "/icon-192.png",
  "/icon-512.png"
  // 필요 시: "/fonts/xxx.woff2", "/style.css", "/app.js", "/og.png"
];

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE).catch(() => {})));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;              // GET만 (로그인·동기화 POST는 그대로 통과)
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;    // Supabase·CDN 등 외부 요청은 건드리지 않음(로그인 안 깸)
  // network-first + 실패 시 캐시 폴백
  e.respondWith(
    fetch(req)
      .then((res) => {
        if (res && res.status === 200 && res.type === "basic") {
          const clone = res.clone();
          caches.open(CACHE).then((c) => c.put(req, clone));
        }
        return res;
      })
      .catch(() => caches.match(req).then((m) => m || caches.match("/")))
  );
});
