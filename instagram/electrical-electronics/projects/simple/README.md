# Simple 연습 프로젝트 · 전기전자 인스타그램 콘텐츠 제작

한국어 원고 하나로 1080×1350 피드 카드, 1080×1920 무음 릴스, 출처와 해시태그가 포함된 캡션을 만듭니다. 릴스는 장면마다 7초 동안 자막 카드를 보여주는 H.264 MP4입니다. 제작은 로컬에서 실행하며 인스타그램 로그인이나 API 키는 필요하지 않습니다.

[첫 피드 카드](examples/led-resistor/feed-01.png) · [28초 릴스](examples/led-resistor/reel.mp4) · [게시용 캡션](examples/led-resistor/caption.txt) · [제작 도구 개선 아이디어](ideas/README.md)

## Windows에서 실행하기

저장소 루트에서 시작합니다. Python 3.11 이상이 필요합니다.

```powershell
cd instagram/electrical-electronics/projects/simple
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/produce.py stories/led-resistor.json
```

완료되면 콘솔에 새 출력 폴더 경로가 표시됩니다. 피드에는 `feed-01.png`부터 번호순으로 올리고, 릴스에는 `reel.mp4`를 선택합니다. 두 포맷 모두 `caption.txt`의 문구를 사용할 수 있습니다.

## 다음 편 제작하기

```powershell
.\.venv\Scripts\python.exe src/produce.py stories/button-pullup.json
```

새 콘텐츠를 제작하려면 [채널의 게시물 아이디어](../../ideas/README.md)에서 주제를 고르고 [샘플 원고](stories/led-resistor.json)를 `stories/` 안에 복사합니다. `series`는 시리즈 이름, `slides`는 순서대로 표시할 카드 2~10장입니다. 카드마다 `title`, `body`, 비교 항목 이름 두 개(`labels`), 표시할 값 두 개(`values`)를 작성합니다. 게시물 전체에 쓸 `caption`, `tags`, HTTPS 출처 `source`도 함께 입력합니다.

기본 출력은 `build/<원고 이름>-<생성 시각>/`입니다. 특정 경로로 저장하려면 `--output 새폴더`를 붙입니다. Windows에서는 맑은 고딕을 사용합니다. 다른 환경에서는 설치된 한글 글꼴 파일을 `--font`로, 필요하면 제목용 글꼴을 `--bold-font`로 지정합니다.
