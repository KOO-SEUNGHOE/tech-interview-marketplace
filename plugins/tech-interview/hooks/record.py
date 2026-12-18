"""[PostToolUse] Claude 가 파일을 쓰거나 명령을 실행한 직후 — 사용한 기술을 '조용히' 기록한다.

화면에는 아무것도 출력하지 않는다 (코딩 흐름을 끊지 않음).
어떤 오류가 나도 exit 0 으로 끝내서 Claude 작업을 절대 방해하지 않는다.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (COMMAND_PATTERNS, FILE_TOPICS, TECH_NAMES, add_topic, imports_in,  # noqa: E402
                    load_state, project_name, read_hook_input, save_state)


def main():
    data = read_hook_input()
    tool = data.get("tool_name", "")
    tin = data.get("tool_input") or {}
    state = load_state()
    project = project_name(data)
    found = False

    # 1) 파일을 쓰거나 고친 경우 → import 한 기술, 파일 종류
    if tool in ("Write", "Edit", "MultiEdit"):
        path = tin.get("file_path", "")
        name = Path(path).name
        code = tin.get("content") or tin.get("new_string") or ""
        for e in tin.get("edits") or []:  # MultiEdit
            code += "\n" + (e.get("new_string") or "")
        for pkg in imports_in(code, Path(path).parent if path else None):
            add_topic(state, project, TECH_NAMES.get(pkg, pkg), f"{name} 에서 {pkg} 사용")
            found = True
        key = name.lower() if name.lower() in FILE_TOPICS else Path(name).suffix.lower()
        if key in FILE_TOPICS:
            add_topic(state, project, FILE_TOPICS[key], f"{name} 작성")
            found = True

    # 2) 명령을 실행한 경우 → git, pip, conda, docker ...
    elif tool in ("Bash", "PowerShell"):
        cmd = tin.get("command", "")
        for pattern, topic in COMMAND_PATTERNS:
            if re.search(pattern, cmd, re.I):
                add_topic(state, project, topic, f"$ {cmd}")
                found = True

    if found:
        save_state(state)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # 기록 실패는 조용히 넘어감
    sys.exit(0)
