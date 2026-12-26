# 블랙 시계 (Black Clock PWA)

순수 검은 OLED 배경(`#000000`)에 큰 숫자만 빛나는 설치형 디지털 시계(PWA)입니다.
한 번 탭하면 아래에서 설정이 열리고, 설정은 자동 저장되며, 오프라인에서도 동작합니다.

## 설치

- Android(Chrome): https://spacelight408-byte.github.io/black-clock/ 를 연 뒤 메뉴 → "앱 설치" / "홈 화면에 추가"
- iPhone(Safari): 공유 → "홈 화면에 추가"
- PC(Chrome/Edge): 주소창 오른쪽 설치 아이콘

## 기능

- 화면 탭 → 설정 드로어 (24/12시간, 초 표시, 날짜 표시, 디지털/깔끔 글자 모양, 콜론 깜빡임, 숫자 색상 4종, 밝기 20~100%)
- 설정값 자동 저장 (`localStorage`, 키 `black-clock:settings:v1`) — 처음 열 때 기본값으로 덮어쓰지 않음
- 화면 켜짐 유지 (Screen Wake Lock API, 지원 기기에서)
- 가로·세로 반응형, 모든 해상도에서 숫자가 잘리지 않도록 자동 맞춤
- 오프라인 우선 Service Worker (`sw.js`) — 로컬 파일은 설치 시 미리 캐시, DSEG 웹폰트는 첫 온라인 로드 시 캐시되고 없으면 로컬 monospace로 대체

## 파일

| 파일 | 설명 |
| --- | --- |
| `index.html` | 시계 앱 본체 (HTML/CSS/JS 단일 파일) |
| `manifest.json` | PWA 매니페스트 (이름, 아이콘, 테마 `#000000`, standalone) |
| `sw.js` | 오프라인 우선 Service Worker |
| `icon.svg`, `icon-192.png`, `icon-512.png` | 앱 아이콘 (검은 배경 + 흰색 7세그먼트 "12:00") |
| `icon-maskable-192.png`, `icon-maskable-512.png` | 마스커블 아이콘 (안전 원 안에 배치) |
| `tools/make_icons.py` | 아이콘 재생성 스크립트 (Python + Pillow) |

## 수정 후 배포

파일을 고친 뒤 커밋·푸시합니다. `sw.js`를 바꿨다면 맨 위 `VERSION`을 올려야 설치된 앱이 새 파일을 받습니다.
