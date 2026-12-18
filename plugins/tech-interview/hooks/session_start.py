"""[SessionStart] Claude Code 를 새로 켰을 때 — 쌓인 면접 질문거리를 '한 줄만' 알려 준다.

- 새 세션(startup)일 때만 알린다. /clear · 이어하기 · 압축 때는 조용히 넘어간다.
- 마지막 /interview 연습 이후 새로 쌓인 주제가 없으면 아무것도 띄우지 않는다.
- systemMessage 로 사용자에게만 보여 주고, Claude 의 맥락(토큰)에는 넣지 않는다.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import LAST_PRACTICE_FILE, load_state, read_hook_input  # noqa: E402


def main():
    data = read_hook_input()
    if data.get("source", "startup") != "startup":
        return

    try:
        last = LAST_PRACTICE_FILE.read_text(encoding="utf-8").strip()
    except Exception:
        last = ""

    new_topics, projects = [], set()
    for project, proj in load_state().items():
        for topic, info in proj.get("topics", {}).items():
            if info.get("last", "") > last:
                new_topics.append((info.get("count", 0), topic))
                projects.add(project)
    if not new_topics:
        return

    top = ", ".join(t for _, t in sorted(new_topics, reverse=True)[:3])
    msg = f"🎤 면접 질문거리 {len(new_topics)}개가 쌓였어요 ({top} 등) · /tech-interview:interview 로 연습해 보세요"
    print(json.dumps({"systemMessage": msg}, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔 한글 깨짐 방지
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
