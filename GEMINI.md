# chris-skills 작업 규칙

이 저장소(`/home/cpuz/code/chris-skills`)에서 새 스킬을 추가하거나 기존 스킬을 수정할 때는 아래 절차를 따릅니다.

## 1. 스킬 폴더 구성

모든 스킬은 `.agents/skills/<스킬명>/` 아래에 둡니다.

- `SKILL.md`: 에이전트가 읽는 스킬 실행 지침 (필수)
- `README.md`: 사람용 한글 소개 문서 (필수)
- `examples/`: 실제 입력(`input.*`)과 실제 실행 결과(`output.*`) 최소 1쌍 (필수)
  - 시각·다이어그램 스킬은 실제 생성 이미지를 `.jpg` 또는 `.webp`로 저장합니다.
  - 스크립트·문서 스킬은 실제 실행 결과 파일이나 터미널 출력을 저장합니다.
- `assets/overview.jpg`: 개념 흐름 요약 이미지 (선택)

## 2. 프리뷰 카탈로그 자동 갱신

스킬 추가나 수정이 끝나면 반드시 아래 명령을 실행해 `docs/catalog.md`와 `docs/index.html`을 최신 상태로 맞춥니다.

```bash
python3 scripts/generate_catalog.py --skills-dir .agents/skills --out-dir docs
```

## 3. 루트 문서 정리

새 스킬을 추가했다면 루트 `README.md`의 스킬 목록 표와 저장소 구조에 새 스킬을 반영합니다.

## 4. 완료 전 검증

커밋 전에 아래 세 가지를 확인합니다.

1. `.agents/skills/<스킬명>/`에 `SKILL.md`, `README.md`, `examples/`(최소 1개 파일)가 모두 있는지 확인합니다.
2. `generate_catalog.py` 실행 후 `docs/`가 최신 상태인지 확인합니다.
3. `.github/workflows/verify-skills.yml`의 검증 조건을 통과하는지 확인합니다.
