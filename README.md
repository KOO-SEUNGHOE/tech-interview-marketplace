# tech-interview 🎤

**코딩 흐름은 끊지 않고**, Claude Code 로 작업하는 동안 내가 실제로 쓴 기술과 겪은 에러를 훅이 **조용히 기록**했다가,
내가 원할 때 **"내 작업 기반" 기술 면접 질문**으로 연습시켜 주는 플러그인입니다.

> "프로젝트에서 Streamlit 을 왜 썼나요?", "`ModuleNotFoundError` 는 어떻게 해결했나요?"
> — 면접에서 받는 질문은 결국 **내가 한 작업**에서 나옵니다. 그 재료를 코딩하는 동안 자동으로 모아 둡니다.

> **Windows · macOS · Linux** 에서 동작합니다. 훅이 `python` 으로 실행되므로 Python 3.8 이상이 PATH 에 있어야 합니다. (추가 패키지 설치 없음)

## 설치

### GitHub에서 설치
```
/plugin marketplace add KOO-SEUNGHOE/tech-interview-marketplace
/plugin install tech-interview@tech-interview-marketplace
```

### 로컬 폴더에서 설치 (개발·테스트용)
먼저 터미널에서 저장소를 clone합니다.
```
git clone https://github.com/KOO-SEUNGHOE/tech-interview-marketplace.git
```
그다음 Claude Code에서 clone한 폴더 경로로 설치합니다.
```
/plugin marketplace add <clone한 폴더의 전체 경로>
/plugin install tech-interview@tech-interview-marketplace
```

설치 후 Claude Code를 재시작하세요. `/hooks` 에서 `PostToolUse` · `PostToolUseFailure` · `SessionStart` 에 등록되었는지 확인할 수 있습니다.

## 동작 방식

```
[코딩 중]                          [다음에 켤 때]                          [내가 원할 때]
PostToolUse · PostToolUseFailure   SessionStart                            /tech-interview:interview
→ 조용히 기록 📝 (화면 출력 없음)   → 한 줄 알림 🔔                          → 면접 연습 🎤
                                    "면접 질문거리 7개가 쌓였어요"            질문 → 내 답변 → 채점 · 피드백
```

| 이벤트 | 언제 | 하는 일 | 화면 |
|---|---|---|---|
| `PostToolUse` (Write · Edit · MultiEdit · Bash · PowerShell) | Claude 가 파일을 쓰거나 명령을 실행한 직후 | 코드의 `import`(streamlit, cv2, ultralytics …), 파일 종류(requirements.txt, .sql …), 명령(git push, pip install, conda …)에서 **사용 기술**을 찾아 기록 | 없음 |
| `PostToolUseFailure` | 도구 실행이 실패한 직후 | 에러의 핵심 줄(예: `ModuleNotFoundError: …`)과 **면접 주제**(패키지 · 가상환경 문제 해결, 인코딩, API 한도 …)를 기록 | 없음 |
| `SessionStart` (새 세션만) | Claude Code 를 새로 켰을 때 | 마지막 연습 이후 새로 쌓인 질문거리 수를 **한 줄**로 알림. 없으면 아무것도 띄우지 않음 | `systemMessage` 한 줄 |

훅은 Claude 의 맥락에 아무것도 넣지 않아 **평소 코딩에 토큰을 쓰지 않습니다**. 토큰은 `/tech-interview:interview` 로 연습할 때만 씁니다.

### 면접 연습 — `/tech-interview:interview`

```
/tech-interview:interview                 ← 쌓인 질문거리 전체에서
/tech-interview:interview Streamlit       ← 특정 주제만
```

1. 기록을 읽고 **오늘의 면접 목록**(주제 + 내가 한 일 근거) 최대 5개를 보여 줍니다.
2. 실제 작업과 이어진 질문을 **하나씩** 냅니다. (개념 · 선택 이유 · 문제 해결 · 꼬리 질문)
3. 답하면 `정확성 · 구체성 · 전달력` (15점 만점)으로 채점하고, **내 작업을 넣은 모범 답변**을 보여 줍니다.
4. "끝"이라고 하면 `면접노트.md` 에 오늘 연습을 저장합니다.

## 기록 위치

기록은 프로젝트 폴더가 아니라 **내 홈 폴더**에 저장되므로, 과제 레포에 실수로 커밋될 일이 없습니다.

| 파일 | 내용 |
|---|---|
| `~/.claude/tech-interview/state.json` | 프로젝트별 사용 기술 · 횟수 · 근거(최근 3개), 최근 에러 30개 |
| `~/.claude/tech-interview/면접노트.md` | 연습한 질문 · 내 답변 요약 · 점수 · 모범 답변 |
| `~/.claude/tech-interview/last_practice.txt` | 마지막 연습 시각 (SessionStart 알림 기준) |

Windows 에서는 `C:\Users\<사용자이름>\.claude\tech-interview\` 입니다. 기록을 지우고 싶으면 이 폴더를 지우면 됩니다.

## 개인정보 · 안전

- 기록하기 전에 API 키 · 토큰 · 비밀번호 패턴(`hf_…`, `gsk_…`, `sk-…`, `ghp_…`, `api_key=…` 등)을 `***` 로 가립니다.
- 코드 전체가 아니라 **패키지 이름 · 파일 이름 · 명령 한 줄 · 에러 핵심 줄**만 짧게 남깁니다.
- 훅 스크립트에서 어떤 오류가 나도 항상 `exit 0` 으로 끝나 **Claude 작업을 절대 막지 않습니다** (fail-open).
- 면접 연습 스킬은 기록을 읽기만 하고, 기록에 남은 명령을 다시 실행하지 않습니다.

## 한계

- 사용 기술은 `import` · 파일 이름 · 명령어 패턴으로 찾는 **정규식 기반**이라, 동적으로 불러오는 패키지나 노트북 셀 안의 코드는 놓칠 수 있습니다.
- 처음 보는 외부 패키지는 패키지 이름 그대로 기록됩니다. (자주 쓰는 40여 개만 "OpenCV", "YOLO (Ultralytics)" 처럼 이름을 바꿔 줌)
- `python` 명령이 PATH 에 없으면 훅이 실행되지 않습니다. (이때도 Claude 작업은 정상 진행)

## 규칙 수정

`plugins/tech-interview/hooks/common.py` 상단에서 수정·추가할 수 있습니다.

| 변수 | 내용 |
|---|---|
| `TECH_NAMES` | 패키지 이름 → 면접에서 부를 기술 이름 |
| `COMMAND_PATTERNS` | 셸 명령 패턴 → 기술 |
| `FILE_TOPICS` | 파일 종류 → 기술 |
| `ERROR_TOPICS` | 에러 패턴 → 면접 주제 |
| `SECRET_PATTERNS` | 기록 전에 가릴 비밀값 패턴 |

## 구조

```
.claude-plugin/marketplace.json
plugins/tech-interview/
├─ .claude-plugin/plugin.json
├─ hooks/
│  ├─ hooks.json           # PostToolUse · PostToolUseFailure · SessionStart
│  ├─ common.py            # 기록 위치 · 비밀값 가리기 · 기술 찾기 규칙
│  ├─ record.py            # [PostToolUse] 사용 기술 기록
│  ├─ record_failure.py    # [PostToolUseFailure] 겪은 에러 기록
│  └─ session_start.py     # [SessionStart] 한 줄 알림
└─ skills/interview/
   └─ SKILL.md             # /tech-interview:interview 면접 연습
```

## 라이선스

[MIT](LICENSE)
