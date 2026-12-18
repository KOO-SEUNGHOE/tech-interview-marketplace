"""기술면접관 훅 공통 모듈 — 기록 위치, 비밀값 가리기, 사용 기술 찾기, 저장."""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

# 기록은 프로젝트 폴더가 아니라 내 홈 폴더에 둔다 → 과제 레포에 실수로 커밋될 일이 없음
DATA_DIR = Path.home() / ".claude" / "tech-interview"
STATE_FILE = DATA_DIR / "state.json"            # 프로젝트별 사용 기술 · 고친 에러 요약
LAST_PRACTICE_FILE = DATA_DIR / "last_practice.txt"  # /interview 로 마지막 연습한 시각

# 이름 → 면접에서 부를 기술 이름 (자주 쓰는 것만, 나머지는 패키지 이름 그대로)
TECH_NAMES = {
    "streamlit": "Streamlit", "cv2": "OpenCV", "ultralytics": "YOLO (Ultralytics)",
    "transformers": "Hugging Face Transformers", "huggingface_hub": "Hugging Face Hub",
    "torch": "PyTorch", "tensorflow": "TensorFlow", "sklearn": "scikit-learn",
    "pandas": "pandas", "numpy": "NumPy", "matplotlib": "Matplotlib", "seaborn": "seaborn",
    "plotly": "Plotly", "PIL": "Pillow", "flask": "Flask", "fastapi": "FastAPI",
    "django": "Django", "requests": "requests", "bs4": "BeautifulSoup", "selenium": "Selenium",
    "groq": "Groq API", "openai": "OpenAI API", "anthropic": "Anthropic API",
    "dotenv": "환경변수 관리 (.env)", "sqlalchemy": "SQLAlchemy", "sqlite3": "SQLite",
    "pymysql": "MySQL", "psycopg2": "PostgreSQL", "pytest": "pytest", "langchain": "LangChain",
    "deep_translator": "번역 API", "pytesseract": "Tesseract OCR", "easyocr": "EasyOCR",
    "react": "React", "next": "Next.js", "express": "Express", "axios": "axios", "vue": "Vue",
}

# 셸 명령 → 기술 (정규식, 이름)
COMMAND_PATTERNS = [
    (r"\bgit\s+(push|pull|merge|rebase|branch|checkout|switch)\b", "Git 협업 (브랜치 · push)"),
    (r"\bgit\s+(commit|add)\b", "Git 커밋 관리"),
    (r"\b(pip|uv)\s+install\b", "패키지 · 의존성 관리"),
    (r"\bconda\s+(activate|create|install)\b", "가상환경 (conda)"),
    (r"\b(python\s+-m\s+venv|virtualenv)\b", "가상환경 (venv)"),
    (r"\bstreamlit\s+run\b", "Streamlit"),
    (r"\bdocker(\s+compose)?\b", "Docker"),
    (r"\bpytest\b", "pytest"),
    (r"\b(npm|pnpm|yarn)\s+(install|run|add)\b", "Node.js 패키지 관리"),
    (r"\b(curl|Invoke-WebRequest)\b", "HTTP API 호출"),
    (r"\b(sqlite3|mysql|psql)\b", "데이터베이스 CLI"),
]

# 파일 종류 → 기술
FILE_TOPICS = {
    ".sql": "SQL", ".ipynb": "Jupyter Notebook", ".gitignore": "Git (.gitignore)",
    "dockerfile": "Docker", "requirements.txt": "패키지 · 의존성 관리", ".env.example": "환경변수 관리 (.env)",
    ".tsx": "React (TypeScript)", ".jsx": "React", ".html": "HTML · CSS", ".css": "HTML · CSS",
}

# 에러 종류 → 면접 주제
ERROR_TOPICS = [
    (r"ModuleNotFoundError|No module named|ImportError", "패키지 · 가상환경 문제 해결"),
    (r"UnicodeEncodeError|UnicodeDecodeError|codec can't", "문자 인코딩 (UTF-8 · cp949)"),
    (r"FileNotFoundError|No such file|cannot find the path", "파일 경로 문제"),
    (r"KeyError|IndexError|AttributeError|TypeError|ValueError", "파이썬 예외 처리 · 디버깅"),
    (r"\b40[13]\b|Unauthorized|Forbidden|invalid api key", "API 인증 · 키 관리"),
    (r"\b429\b|rate limit|Too Many Requests", "API 호출 한도 (429)"),
    (r"\b402\b|Payment Required|credit", "API 크레딧 · 비용 관리"),
    (r"CUDA|out of memory|OOM", "GPU 메모리 관리"),
    (r"SyntaxError|IndentationError", "문법 오류 디버깅"),
    (r"merge conflict|CONFLICT|rejected|non-fast-forward", "Git 충돌 해결"),
    (r"not found|not recognized|command not found|인식되지 않습니다", "개발 환경 · PATH 설정"),
]

# 기록에 남기면 안 되는 값 (API 키 · 토큰 · 비밀번호)
SECRET_PATTERNS = [
    r"hf_[A-Za-z0-9]{10,}", r"gsk_[A-Za-z0-9]{10,}", r"sk-[A-Za-z0-9_\-]{10,}",
    r"ghp_[A-Za-z0-9]{10,}", r"AKIA[0-9A-Z]{12,}", r"AIza[0-9A-Za-z_\-]{20,}",
    r"(?i)(api[_-]?key|token|secret|password|passwd)\s*[=:]\s*\S+",
]


def redact(text):
    """비밀값을 ***로 가린다."""
    for p in SECRET_PATTERNS:
        text = re.sub(p, "***", text)
    return text


def short(text, n=160):
    """한 줄로 줄이고 비밀값을 가린다."""
    text = redact(" ".join(str(text).split()))
    return text if len(text) <= n else text[: n - 1] + "…"


def read_hook_input():
    """Claude Code 가 stdin 으로 넘겨준 JSON 을 읽는다."""
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def imports_in(code, base_dir=None):
    """코드에서 import 한 최상위 패키지 이름을 찾는다 (파이썬 · JS). 내가 만든 파일(같은 폴더의 .py)은 제외."""
    names = set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w]*)", code, re.M))
    names |= set(re.findall(r"""(?:from\s+|require\()\s*['"](@?[\w\-]+)""", code))
    stdlib = getattr(sys, "stdlib_module_names", set())
    def is_local(n):
        return base_dir is not None and ((base_dir / f"{n}.py").exists() or (base_dir / n).is_dir())
    return {n for n in names if n in TECH_NAMES or (n not in stdlib and n.isidentifier() and len(n) > 2 and not is_local(n))}


def load_state():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_state(state):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE_FILE)


def now():
    return datetime.now().isoformat(timespec="seconds")


def add_topic(state, project, topic, evidence):
    """프로젝트별로 기술 · 주제를 기록한다. 같은 주제는 횟수만 늘리고 근거는 최근 3개만 남긴다."""
    proj = state.setdefault(project, {"topics": {}, "errors": []})
    t = proj["topics"].setdefault(topic, {"count": 0, "first": now(), "last": now(), "evidence": []})
    t["count"] += 1
    t["last"] = now()
    ev = short(evidence, 120)
    if ev and ev not in t["evidence"]:
        t["evidence"] = (t["evidence"] + [ev])[-3:]


def project_name(data):
    return Path(data.get("cwd") or ".").resolve().name or "unknown"
