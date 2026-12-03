# 포트폴리오 사이트 (GitHub Pages / Netlify 공용)

## GitHub Pages로 올리기
1. GitHub에서 새 저장소(Repository)를 만듭니다. 무료 계정은 **Public** 저장소여야 Pages를 쓸 수 있습니다.
2. 저장소에서 **Add file → Upload files**를 눌러 이 폴더 안의 `index.html`, `data.js`, `img` 폴더, `translate.py`, `README.md`를 끌어다 놓고 **Commit changes**를 누릅니다. (`.nojekyll`은 보이지 않으면 생략해도 됩니다.)
3. **Settings → Pages**에서 Branch를 `main`, 폴더를 `/ (root)`로 두고 **Save**합니다.
4. 1~2분 뒤 `https://계정명.github.io/저장소명/` 에서 열립니다.
5. `index.html` 위쪽의 `USERNAME`, `REPO`를 실제 계정명·저장소명으로 바꿔야 링크 미리보기 이미지가 나옵니다.

Netlify는 이 폴더를 그대로 끌어다 놓으면 됩니다.

## 내용 수정
- 글과 작품 목록은 모두 `data.js`에서 고칩니다. 쉼표(,)와 큰따옴표(")를 지우지 않도록 주의하세요.
- 글은 `"ko"`(한국어) `"ja"`(일본어) `"en"`(영어) 세 칸으로 되어 있고, 비어 있으면 다른 언어로 대신 표시됩니다.
- 작품 추가: `works` 안에 `{ "src": "img/파일명.jpg" }` 한 줄을 더합니다. 제목을 직접 정하려면 `"title": {"ko":"…","ja":"…","en":"…"}`을 넣으세요(없으면 카테고리 이름+번호).
- 작품 상세(선택): `tools`, `summary`, `process`(제작 순서 목록), `before`(비포 이미지). 첫 작품이 예시입니다.
- 언어를 지정한 링크: `…/?lang=ja`, `?lang=ko`, `?lang=en`

## 자동 번역
`ko` 칸만 채우고 `python3 translate.py`를 실행하면 비어 있는 `ja`·`en` 칸이 채워집니다(파이썬 필요).
DeepL 키가 있으면 `DEEPL_KEY=키 python3 translate.py`로 더 자연스럽게 번역됩니다. 번역 결과는 꼭 직접 검수하세요.

## 주의
GitHub 저장소는 공개라서 올린 이미지는 누구나 내려받을 수 있습니다. 우클릭 방지는 억지력일 뿐이니, 워터마크를 넣은 이미지만 올리세요.

## 영상 넣기
- 데모릴: `data.js`의 `"reel"`에 영상 주소 또는 `video/reel.mp4` 같은 파일 경로를 넣습니다.
- 작업별 영상: 각 작업(`works`의 항목)에 `"videos"`를 추가하면 상세 페이지에서 이미지/영상을 골라 볼 수 있습니다.
  `"videos": [ { "src": "video/cleanup.mp4", "title": {"ko":"메이킹","ja":"メイキング","en":"Making"} } ]`
  (title은 생략 가능, 여러 개 넣을 수 있습니다)
- 외부 영상은 YouTube는 `https://www.youtube-nocookie.com/embed/영상ID`, Vimeo는 `https://player.vimeo.com/video/숫자` 형태의 퍼가기 주소를 씁니다.
- MP4를 직접 올릴 때: GitHub 웹 업로드는 파일당 25MB까지입니다. H.264로 짧게(30~40초) 압축하세요.
