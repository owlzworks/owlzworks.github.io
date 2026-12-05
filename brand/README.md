# OwlzWorks 브랜드 에셋

> 이 폴더는 GitHub Pages로 함께 공개됩니다 (`owlzworks.github.io/brand/…`).

## 최종본 — Google Play 개발자 페이지

| 파일 | 용도 | 규격 |
|---|---|---|
| `google-play/developer-header.jpg` | **헤더 이미지 업로드용** | 4096×2304, JPG |
| `google-play/developer-header.png` | 헤더 무손실 원본 | 4096×2304, 24-bit PNG |
| `google-play/developer-icon.png` | **개발자 아이콘 업로드용** (황금비 부엉이) | 512×512, 32-bit PNG |
| `google-play/developer-icon-2048.png` | 아이콘 고해상도 | 2048×2048 |
| `google-play/developer-icon.svg` | 아이콘 벡터 (`icon/icon-light.svg`와 같음) | SVG |

## 아이콘 — icon/

황금비(φ)로 작도한 부엉이입니다. 원본은 `icon/build.py` 하나이고, 나머지 SVG는 모두 여기서 만들어집니다. 작도와 비율은 `icon/golden-spec.png`에 정리돼 있습니다.

| 파일 | 용도 |
|---|---|
| `icon/icon-light.svg`, `icon-light-rounded.svg` | 기본 아이콘 (꽉 찬 정사각 / 둥근 모서리) |
| `icon/icon-dark.svg`, `icon-dark-rounded.svg` | 다크 — 한 색만 사용 |
| `icon/icon-small-light.svg`, `icon-small-dark.svg` | 32px 이하용 (선·틈 굵게) |
| `icon/mark.svg` | 투명 배경 마크 (그라데이션) |
| `icon/mark-flat.svg` | 단색 마크 `#7A4122` — 인쇄·각인·자수 |
| `icon/mark-mono.svg` | 1색 마크 (다크 아이콘과 같은 도형, 색은 CSS `color`) |
| `icon/construction.svg`, `sheet.html`, `golden-spec.png` | 작도 그림과 스펙 시트 |

다시 만들기:

1. shapely를 설치합니다 (`pip install shapely`, 가상환경은 이 저장소 밖에 둡니다).
2. `python icon/build.py --deploy` — `icon/`의 SVG를 다시 쓰고, 사이트가 쓰는 복사본도 함께 갱신합니다. (`--explorations`를 붙이면 `explorations/golden/`의 시안도 다시 씁니다.)
   - `../assets/favicon.svg` (32px 이하용) · `../assets/logo.svg` (홈페이지 로고, `mark.svg`와 같음)
   - `../assets/owl_logo_master_black.svg` / `_white.svg` · `google-play/developer-icon.svg`
   - `google-play/source/header.html` 안의 부엉이 심볼 (`OWL-SYMBOLS` 주석 사이)
3. PNG·JPG는 브라우저로 캡처합니다.
   - `icon/sheet.html` 1600×1600 → `icon/golden-spec.png`
   - `icon/icon-light-rounded.svg` 180×180 (투명 배경) → `../assets/favicon.png`
   - `icon/icon-light.svg` 512·2048 → `google-play/developer-icon.png`, `-2048.png` (32-bit PNG)
   - `../assets/owl_logo_master_*.svg` 2508×2508 (투명 배경) → `*_transparent.png`
   - 헤더는 아래 "헤더 다시 만들기"대로
   - `../assets/og-image.png`는 원본 템플릿이 없어서, 기존 이미지에서 부엉이 자리만 `owl_logo_master_white`로 바꿔 넣었습니다

## 브랜드 기준

- **로고 원본**: `icon/build.py`. 한 색 로고는 `../assets/owl_logo_master_black.svg`(밝은 배경용) / `_white.svg`(어두운 배경용, 다크 아이콘과 같은 모양) + 투명 PNG
- **표기**: `OwlzWorks` (URL·도메인은 소문자 `owlzworks`)
- **아이콘 컬러**: 배경 `#FFF7E8` → `#FBE9CF` (위→아래), 부엉이는 왼쪽 위에서 빛을 받는 그라데이션 `#C2803C` → `#96572A` → `#6B381C`, 부리 `#E0A040`, 눈 `#4A2814`
  - 단색으로 쓸 때는 `#7A4122`, 다크는 배경 `#1E1A18` 위에 `#FBF6EE` 한 색
  - 홈페이지 파비콘(`../assets/favicon.svg`, `favicon.png`)도 같은 아이콘
- **홈페이지**: 배경 `#F9F0DF`, 로고 `#6E4421`
- **헤더 글씨·로고**: `#3D2A1C`, 보조 `#5B4636`
- **글꼴** (Google Fonts): 워드마크 Fredoka 600 · 태그라인 Fredoka 500 · 본문 Nunito 600/700

## 헤더 다시 만들기

`google-play/source/header.html`이 헤더 템플릿입니다 (배경: 같은 폴더의 `header-bg.png`, 16:9).

1. `google-play/source/`에서 로컬 서버를 띄우고 `header.html`을 2048×1152 뷰포트로 엽니다.
2. 2배율로 캡처하면 4096×2304가 됩니다 (Play 규격).
3. 배경을 바꿀 땐 `header-bg.png`를 교체하고, 노트북 로고(`LID` 좌표)와 머그 로고(`.mug` 위치)를 새 배경에 맞게 조정합니다.
4. 부엉이 모양은 `header.html`에서 직접 고치지 않습니다 — `icon/build.py --deploy`가 써 넣습니다 (노트북 뚜껑은 선이 굵은 작은 크기용 모양).

## explorations/

시안 기록입니다. 비교표와 시안별 SVG만 보관합니다 — PNG가 필요하면 SVG에서 다시 뽑으면 됩니다.

- `icons/studio/` — 헤더 그림에서 뽑은 팔레트. Honey Lamp(`honey-lamp.svg`)가 이전 아이콘
- `icons/heritage/`, `heritage-light/` — 클래식 컬러
- `icons/pantone/`, `pantone-light/` — 팬톤 올해의 색상
- `golden/` — 황금비 부엉이가 지금 모양이 되기까지의 시안. 각 폴더의 `compare.html`을 캡처한 것이 비교표 PNG입니다
  - `v1-geometric.svg` 첫 시안 · `icon-*.svg` v2 · `icon-*-v3.svg` v3 · `compare-v2-v3.png`
  - `laptop/` 노트북 확대 L1–L4 (채택 안 함)
  - `proposals/` 다듬기 제안 ①–⑤ (①②③ 채택, ④ 시선 거부, ⑤ 단색은 `mark-flat`으로)
  - `gradient/` 그라데이션 G1–G6 (G6 채택)
  - `highlight/` 눈 반사광 왼쪽/오른쪽 · `eyes/` 눈 E1–E6 (E3을 썼다가 교체)
  - `eyes2/` 눈 다시 고르기 R1–R8, 치켜올린 R7a–c · `eyes3/` "-ㅅ-" 눈 S1–S8과 각도 비교 (S6 8°를 썼다가 S1으로 교체 — 지금 눈은 S1)
  - `blink/` 눈 깜빡임 시안 (보류) — `demo.html`을 브라우저로 열면 움직입니다 (`mark-blink-*.svg`는 파일 하나가 스스로 깜빡이는 SVG)
