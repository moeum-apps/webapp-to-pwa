# -*- coding: utf-8 -*-
"""
PWA 아이콘 3종 생성기 — icon-192.png / icon-512.png / icon-512-maskable.png
로컬 PIL로만 그린다(유료 API 0). 테마색 배경 + 강조색 원 + 라벨(1~2글자 권장).
브랜드 폰트가 woff2여도 fontTools로 자동 ttf 변환해서 쓴다(brotli 필요).

사용:
  python make_icons.py --out <폴더> --bg "#f4ede0" --accent "#2f5bd7" --label "모음" [--font 폰트.woff2]

--font 생략 시 시스템 폰트 폴백(Windows=맑은고딕 볼드). maskable은 원을
안전영역(중앙 80%) 안에 넣어 안드로이드 마스크에 안 잘리게 한다.
"""
import argparse, pathlib, io, sys
from PIL import Image, ImageDraw, ImageFont

def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def load_font(font_arg, size):
    """woff2/ttf/otf 모두 받는다. woff2는 ttf로 변환. 실패 시 시스템 폰트."""
    tmp = None
    if font_arg:
        p = pathlib.Path(font_arg)
        try:
            if p.suffix.lower() == ".woff2":
                from fontTools.ttLib import TTFont
                f = TTFont(str(p)); f.flavor = None
                buf = io.BytesIO(); f.save(buf); buf.seek(0)
                tmp = p.with_suffix(".pwatmp.ttf")
                tmp.write_bytes(buf.getvalue())
                return ImageFont.truetype(str(tmp), size), tmp
            return ImageFont.truetype(str(p), size), None
        except Exception as e:
            print(f"폰트 로드 실패({e}) — 시스템 폰트 폴백", file=sys.stderr)
    # 폴백
    for cand in (r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\malgun.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if pathlib.Path(cand).exists():
            return ImageFont.truetype(cand, size), None
    return ImageFont.load_default(), None

def draw_icon(size, bg, accent, label, font_arg, maskable):
    img = Image.new("RGBA", (size, size), bg + (255,))
    d = ImageDraw.Draw(img)
    c = size / 2
    r = size * (0.30 if maskable else 0.38)   # maskable은 더 작게(안전영역)
    d.ellipse([c-r, c-r, c+r, c+r], fill=accent + (255,))
    if label:
        fs = int(r * (1.0 if maskable else 1.05))
        # 라벨이 원 안에 들어갈 때까지 축소
        while fs > 8:
            font, tmp = load_font(font_arg, fs)
            bb = d.textbbox((0, 0), label, font=font)
            tw, th = bb[2]-bb[0], bb[3]-bb[1]
            if tw <= r*1.7 and th <= r*1.7:
                break
            if tmp and tmp.exists(): tmp.unlink()
            fs = int(fs*0.9)
        d.text((c - tw/2 - bb[0], c - th/2 - bb[1]), label, font=font, fill=(255, 253, 247, 255))
        if tmp and tmp.exists(): tmp.unlink()
    return img

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="아이콘을 저장할 폴더(배포 루트)")
    ap.add_argument("--bg", default="#f4ede0", help="배경 hex")
    ap.add_argument("--accent", default="#2f5bd7", help="원 색 hex")
    ap.add_argument("--label", default="", help="가운데 글자(1~2자 권장, 생략 가능)")
    ap.add_argument("--font", default="", help="브랜드 폰트 경로(woff2/ttf/otf)")
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    bg, accent = hex2rgb(a.bg), hex2rgb(a.accent)
    for size, name in [(192, "icon-192.png"), (512, "icon-512.png")]:
        draw_icon(size, bg, accent, a.label, a.font, False).save(out / name)
        print("생성:", (out / name))
    draw_icon(512, bg, accent, a.label, a.font, True).save(out / "icon-512-maskable.png")
    print("생성:", (out / "icon-512-maskable.png"))

if __name__ == "__main__":
    main()
