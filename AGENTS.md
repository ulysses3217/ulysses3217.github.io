# Hugo 블로그 작업 가이드

- 사이트는 [ulysses3217.github.io](https://ulysses3217.github.io/)에 배포된다. 저장소는 [ulysses3217/ulysses3217.github.io](https://github.com/ulysses3217/ulysses3217.github.io)이고 기본 브랜치는 `main`이다.
- Hugo의 사이트 주소, 제목, 작성자, GitHub 링크는 `hugo.yaml`에서 관리한다. 글의 작성자 표기는 `ulysses3217`을 사용한다.
- `themes/PaperMod/`는 Git 서브모듈이다. 블로그 전용 CSS는 `assets/css/extended/`에, 테마 템플릿을 덮어쓰는 파일은 `layouts/`에 둔다. `public/`과 `resources/_gen/`은 Hugo가 생성한다.

## 글 작성

해당 디렉터리에서 비슷한 최근 글을 먼저 확인한다. 새 글 파일명은 `YYMMDD.md`를 사용한다. 예를 들어 `content/papers/250516.md`는 `https://ulysses3217.github.io/papers/250516/`에 배포된다. 게시된 글의 파일명과 경로는 기존 링크를 유지할 수 있도록 보존한다.

| 디렉터리 | `categories` |
| --- | --- |
| `content/article/` | `아티클` |
| `content/papers/` | `논문` |
| `content/dev/` | `개발` |

- 제목에는 `[논문]`, `[아티클]`, `[생각]`, `[기술]`, `[개발]` 같은 대괄호 분류 접두사를 붙이지 않는다.

- 논문을 받아 블로그 리뷰를 작성할 때는 [publish-paper 스킬](.agents/skills/publish-paper/SKILL.md)을 사용한다. [Harnessing Agentic Evolution](content/papers/260517.md)이 리뷰 형식의 기준이다.
- 일기나 아티클 원문을 블로그에 등록할 때는 [publish-article 스킬](.agents/skills/publish-article/SKILL.md)을 사용한다. 원문의 소제목과 본문 구조를 유지한다.
- 새 글을 처음부터 쓰는 경우 아티클과 개발 글의 주요 섹션은 H2로 작성한다. 이미지 파일은 `static/YYYYMMDD/` 또는 `static/YYYY-MM-DD/`에 저장한다. 예를 들어 `static/20250813/1.jpg`는 글에서 `![이미지 설명](/20250813/1.jpg)`로 참조한다.
- 초안으로 요청된 글에는 `draft: true`를 사용한다. 현재 `buildFuture: true`이므로 날짜를 미래로 설정해도 초안처럼 숨겨지지 않는다.
- 새 글에는 기존 태그 어휘를 참고해 `tags: [...]`를 1~4개 포함한다. 댓글은 Giscus(`layouts/partials/comments.html`)가 준비되어 있으며, GitHub Discussions 활성화 및 `hugo.yaml`의 `params.giscus` 설정 후 `comments: true`로 켜면 동작한다.

## 빌드와 배포

- GitHub Actions는 Hugo Extended `0.152.2`를 사용한다. 처음 클론한 환경에서 테마가 비어 있으면 `git submodule update --init --recursive`로 초기화한다.
- 로컬 미리보기는 `hugo server -D`를 실행한 뒤 `http://localhost:1313/`에서 확인한다. 배포용 빌드 검증에는 `hugo --gc --minify`를 사용한다. 기존 `public/`을 보존하며 확인하려면 `--destination`에 임시 디렉터리를 지정한다.
- `main`에 푸시하면 `.github/workflows/deploy.yml`이 GitHub Pages를 배포한다. 배포를 요청받으면 Actions 실행 결과와 공개 사이트에서 영향받는 페이지를 확인한다.
- 자동 커밋·푸시 훅은 사용하지 않는다. 공개 게시나 푸시를 요청받았을 때만 관련 파일과 에셋을 선택해 커밋·푸시한다.
