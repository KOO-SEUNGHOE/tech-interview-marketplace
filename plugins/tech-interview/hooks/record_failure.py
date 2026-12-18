"""[PostToolUseFailure] 도구 실행이 실패한 직후 — 어떤 에러를 겪었는지 '조용히' 기록한다.

에러를 겪고 고친 경험은 면접 단골 질문("가장 어려웠던 문제와 해결 과정은?")의 재료가 된다.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import ERROR_TOPICS, add_topic, load_state, now, project_name, read_hook_input, save_state, short  # noqa: E402

MAX_ERRORS = 30  # 프로젝트별로 최근 에러 30개만 보관


def main():
    data = read_hook_input()
    if data.get("is_interrupt"):  # 사용자가 중단한 건 에러가 아님
        return
    error = data.get("error") or ""
    tin = data.get("tool_input") or {}
    what = tin.get("command") or tin.get("file_path") or data.get("tool_name", "")

    state = load_state()
    project = project_name(data)
    proj = state.setdefault(project, {"topics": {}, "errors": []})

    # 파이썬 에러는 마지막 줄에 진짜 원인이 있음 (예: ModuleNotFoundError: ...) → 'Error' 가 든 마지막 줄 우선
    lines = [ln.strip() for ln in error.splitlines() if ln.strip()]
    key_lines = [ln for ln in lines if re.search(r"error|exception|failed|not found|인식되지", ln, re.I)]
    first_line = (key_lines or lines or [error])[-1]
    proj["errors"] = (proj["errors"] + [{"time": now(), "tool": data.get("tool_name", ""),
                                         "what": short(what, 100), "error": short(first_line, 160)}])[-MAX_ERRORS:]
    for pattern, topic in ERROR_TOPICS:
        if re.search(pattern, error, re.I):
            add_topic(state, project, topic, f"에러: {first_line}")
            break
    save_state(state)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
