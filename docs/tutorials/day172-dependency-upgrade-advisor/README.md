# Day 172 · 📦 Dependency Upgrade Advisor

> 볼륨 22 ♾️ MCP AI Agents (추가분) · 난이도 ★★☆ · 예상 소요 110분(앱은 파일 하나 307줄이지만 파일 일곱을 직접 만들고, 가짜 서버 셋을 띄우고, 실패 경로의 출력을 소스와 맞대 보는 시간이 듭니다) · API 비용 대략 0원(이 문서는 진짜 OpenAI·Context7·DeepWiki를 한 번도 부르지 않았습니다) · 원본 앱: `mcp_ai_agents/dependency_upgrade_advisor`

## 오늘 만들 것

`requirements.txt`나 `package.json`을 붙여 넣고 올릴 패키지를 고르면, 패키지마다 에이전트가 두 공개 MCP 서버(Context7의 라이브러리 문서, DeepWiki의 GitHub 저장소 질의응답)를 읽고 "판정·깨지는 것·고칠 것·확인 방법" 네 절의 보고서를 써 주는 Streamlit 앱을 따라 봅니다. 앱은 `dependency_upgrade_advisor.py` 307줄 한 파일이고 `requirements.txt`는 두 줄(`streamlit`, `strands-agents[openai]`)입니다. 볼륨 22는 시리즈가 끝난 뒤 upstream 동기화로 끝에 붙은 "♾️ MCP AI Agents"의 추가분이고, 이 날이 시리즈의 마지막 날입니다. 앞과 이어지는 곳은 MCP 서버를 HTTP로 부르는 방식([Day 130](../day130-openai-remote-mcp-bridge/README.md))과 Streamlit을 브라우저 없이 `AppTest`로 돌리는 방식([Day 165](../day165-resume-job-matcher/README.md))입니다. 새로운 곳은 도구 반복을 직접 짜지 않고 Strands Agents SDK의 `Agent`에 MCP 클라이언트를 도구로 맡기는 점입니다.

이 문서는 진짜 OpenAI도 진짜 Context7·DeepWiki도 부르지 않았고 브라우저도 띄우지 않았습니다. 앱은 **소스 그대로** 돌렸습니다. 다만 모델 자리에는 **내가 쓴 대본 서버**가 있고, MCP 서버 둘 자리에도 내가 쓴 가짜 서버가 있습니다. 그래서 아래의 보고서 "Needs changes (FAKE)"는 배선이 이어졌다는 표시이지, 어떤 라이브러리의 업그레이드가 실제로 무엇을 깨는지에 대한 답이 아닙니다. 실제 모델이 도구를 어떻게 고르는지, 진짜 서버가 무엇을 돌려주는지, 비용이 얼마인지는 이 문서가 모릅니다. 알게 된 것은 여덟입니다.

1. 의존 파일은 모델이 읽지 않고 정규식 코드가 읽습니다(`parse_dependencies`). `>=2.25,<3`은 하한 `2.25`로, `!=`나 `<`만 있는 줄과 `latest`·`workspace:*`는 "고정 안 됨"으로 읽힙니다(실행: Step 3).
2. 모델이 쓰는 글은 보고서뿐이고, 어떤 도구를 부를지는 모델이 정합니다. 앱 코드에 "이 순서로 부르라"는 줄은 없고, 규칙은 시스템 프롬프트의 글입니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:51-58`). 앱은 보고서가 도구 결과에 기댔는지 검사하지 않고 글 조각을 이어 붙여 보여 줄 뿐입니다(Step 4).
3. 서버는 도구 이름 허용 목록(`tool_filters`)으로 걸러집니다. 가짜 서버가 도구 다섯 개를 광고해도 모델에 간 것은 셋입니다(실행: Step 4).
4. 패키지마다 대화는 비우지만(`agent.messages.clear()`) MCP 연결은 한 번 열어 계속 씁니다. 패키지 셋을 돌리는 동안 서버마다 `initialize`와 `tools/list`는 한 번씩이었습니다(실행: Step 5).
5. 한 번에 여러 도구를 부르게 하면 도구가 동시에 돌아서, 화면의 "tools used" 순서는 부른 순서가 아니라 끝난 순서이고 실행마다 바뀝니다(실행: Step 5).
6. MCP 서버 둘이 모두 연결되지 않으면 첫 패키지의 펼침 상자가 열리기도 전에 에이전트 만들기에서 `st.error` 한 줄로 끝납니다. 그 줄은 이유를 말하지 않습니다(실행: Step 6).
7. 모델 주소가 코드에 없습니다. `OpenAIModel`이 만드는 OpenAI SDK 클라이언트가 환경 변수 `OPENAI_BASE_URL`을 읽어서, 이 문서는 그 변수 하나로 모델을 가짜 서버로 돌렸습니다. 반대로 MCP 주소 둘은 코드에 박혀 있어 그 주소를 가짜로 돌리는 가드가 따로 필요했습니다(Step 2).
8. Strands의 텔레메트리는 이 설치에서 꺼져 있습니다. 환경 변수 없이 에이전트를 만들어 보면 전역 tracer provider가 아무것도 내보내지 않는 `ProxyTracerProvider`였습니다(실행: Step 4).

![완성 아키텍처](diagrams/overview.svg)

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| Python 3.12, uv | 가상환경과 설치. 이 문서는 3.12.10, uv로 확인했습니다 | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 참고 (pip를 쓴다면 `python -m venv`와 `pip install`) |
| bash(Git Bash) | 아래 명령 전부. **이 문서는 bash 전용입니다**(PowerShell 판은 싣지 않았습니다) | Windows는 Git for Windows |
| git, 이 저장소의 클론 | 원본 폴더를 읽고 사본을 만듭니다 | `git clone https://github.com/Shubhamsaboo/awesome-llm-apps` |
| OpenAI API 키 | **진짜로 쓸 때만.** 이 문서는 쓰지 않았습니다(환경 파일의 키는 가짜 값입니다) | [platform.openai.com](https://platform.openai.com) |
| Context7·DeepWiki | **진짜로 쓸 때만.** 앱 README는 계정이 필요 없다고 적습니다. 이 문서는 부르지 않았습니다 | 없음 |
| 인터넷 | 패키지 설치 한 번(PyPI). 그 뒤의 모든 명령은 루프백만 씁니다 | |

설치는 `strands-agents` 1.69.0, `streamlit` 1.68.0, `mcp` 2.3.0, `openai` 3.67.0 등 패키지 70개를 깝니다(`uv pip list`로 센 값이고 이 문서를 쓴 날의 것입니다). 두 줄짜리 `requirements.txt`가 작지 않다는 뜻입니다.

터미널은 둘이고, Step 7에서 하나가 늘어 셋입니다. 터미널 A는 가짜 서버 셋을 띄워 두고, 터미널 B에서 나머지 명령을 치고, 터미널 C는 Step 7의 앱 서버입니다. 새 터미널에서는 `cd awesome-llm-apps`, `export REPO="$PWD"`, `export LAB=…`(Step 1과 같은 값)을 먼저 하고 Step 1의 환경 파일을 불러옵니다. 포트는 `47811`(가짜 Context7), `47812`(가짜 DeepWiki), `47813`(가짜 OpenAI), `47821`(앱 서버), `47899`(아무도 듣지 않는 포트)를 썼습니다. 이미 쓰는 포트면 `env.sh`에서 바꿉니다.

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 의존 파일 읽기 | `requirements.txt`·`package.json`을 `Dependency` 목록으로 바꾼다. 정규식이고 모델은 쓰지 않는다 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:81-151` |
| MCP 클라이언트 둘 | Context7(`resolve-library-id`, `query-docs`)와 DeepWiki(`ask_wiki_question`)만 허용 목록으로 연다 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:159-172` |
| 모델 고르기 | `OpenAIModel` 하나. 다른 공급자로 바꾸는 유일한 자리 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:175-182` |
| 에이전트와 도구 기록 | `Agent`에 MCP 클라이언트 둘을 도구로 주고, 도구가 끝날 때마다 이름을 적어 둔다 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:185-205` |
| 시스템 프롬프트 | 보고서 네 절의 형식, "도구 결과에 없는 것은 쓰지 말 것" 규칙 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:39-66` |
| 질문 글과 스트리밍 | 패키지·현재·목표 세 줄을 만들고, 모델 글 조각을 화면에 이어 붙인다 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:208-230` |
| 화면 | 입력창, 편집 표, Target 검사, 키 검사, 패키지마다 펼침 상자 | `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:233-303` |
| 이 문서의 가드·가짜 서버·시험 대본 | 루프백 가드와 MCP 주소 바꿔치기, 가짜 OpenAI·MCP 둘, `AppTest` 대본 | 코드 없음(Step 2~7에서 직접 만듦) |

## 단계별 진행

### Step 1. 실습 폴더, 앱 사본, 설치

**목적.** 원본에는 아무것도 쓰지 않고, 새 폴더에서 앱 사본을 돌릴 준비를 합니다.

**할 일.** 저장소를 클론한 폴더(저장소의 부모 폴더)에서 시작합니다. `LAB`은 저장소 밖의 새 폴더로, 자기 절대 경로로 바꿉니다. 블록은 `LAB`이 비었거나 자리 표시 값 그대로이거나 절대 경로가 아니거나 `.claude`·`.agents` 같은 에이전트 설정 폴더(또는 `CLAUDE_CONFIG_DIR`) 아래이면 폴더를 하나도 만들지 않고 멈춥니다(대소문자는 가리지 않습니다). 환경 파일은 HOME·USERPROFILE·TEMP를 이 폴더로 돌리고, 프록시 변수를 지우고 `NO_PROXY`를 루프백으로 두고, Streamlit의 사용 통계를 끄고, 모델 주소(`OPENAI_BASE_URL`)와 키를 가짜 서버 쪽 값으로 둡니다. 이후 블록에서 파일을 만드는 줄은 모두 `"${LAB:?}/…"` 절대 경로로 씁니다.

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d172-lab          # 저장소 밖의 새 폴더(자기 절대 경로로 바꾼다)
_ok=1; _n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
case "$LAB" in ""|/path/to/*) echo "LAB을 자기 경로로 바꾸세요"; _ok=0 ;; esac
case "$LAB" in /*|[A-Za-z]:[/\\]*) ;; *) echo "LAB은 절대 경로여야 합니다: $LAB"; _ok=0 ;; esac
case "$(_n "$LAB")/" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*|*/.gemini/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $LAB"; _ok=0 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  _c=$(_n "$CLAUDE_CONFIG_DIR")
  case "$(_n "$LAB")/" in "${_c%/}"/*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; _ok=0 ;; esac
fi
[ "$_ok" = 1 ] || unset LAB          # 거부된 LAB은 지워서, 뒤의 모든 "${LAB:?}" 줄이 그 자리에서 멈추게 한다
[ "$_ok" = 1 ] && mkdir -p "$LAB/home" "$LAB/tmp" "$LAB/work" "$LAB/rec" && cat > "$LAB/env.sh" <<'EOF'
# Day 172 작업 셸의 환경. 이 문서의 모든 명령은 이 파일을 불러온 셸에서 돌린다.
: "${REPO:?REPO를 먼저 정하세요}" "${LAB:?LAB을 먼저 정하세요}"
_n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
_lab=$(cd "$LAB" 2>/dev/null && pwd -P) || { echo "LAB 폴더가 없습니다: $LAB"; return 1; }
_low="$(_n "$_lab")/"
case "$_low" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*|*/.gemini/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $_lab"; return 1 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && _cfg=$(cd "$CLAUDE_CONFIG_DIR" 2>/dev/null && pwd -P); then
  _cfg="$(_n "$_cfg")/"
  case "$_low" in "$_cfg"*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; return 1 ;; esac
fi
export HOME="$LAB/home" USERPROFILE="$LAB/home" CLAUDE_CONFIG_DIR="$LAB/home/.claude"
export TEMP="$LAB/tmp" TMP="$LAB/tmp" TMPDIR="$LAB/tmp"
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
export NO_PROXY=127.0.0.1,localhost,::1 no_proxy=127.0.0.1,localhost,::1
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false STREAMLIT_SERVER_HEADLESS=true
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
export LABW=$(cygpath -m "$_lab" 2>/dev/null || printf '%s' "$_lab")   # 파이썬에 넘기는 Windows 꼴 경로
if [ -x "$LAB/venv/Scripts/python.exe" ]; then export VPY="$LAB/venv/Scripts/python.exe"; else export VPY="$LAB/venv/bin/python"; fi
export APPDIR="$LABW/app" APP="$LABW/app/dependency_upgrade_advisor.py"
export FAKE_C7_PORT=47811 FAKE_DW_PORT=47812 FAKE_OPENAI_PORT=47813 SERVE_PORT=47821 DOWN_PORT=47899
# 앱은 모델 주소를 따로 정하지 않으므로 OpenAI SDK가 읽는 OPENAI_BASE_URL로 가짜 서버를 가리킨다. 키는 가짜 값이다.
export OPENAI_BASE_URL="http://127.0.0.1:$FAKE_OPENAI_PORT/v1" OPENAI_API_KEY=sk-lab-not-a-real-key
EOF
[ "$_ok" = 1 ] && source "$LAB/env.sh" && cd "$LAB"
```

앱 폴더를 사본으로 가져오고 설치합니다. 앱 폴더에는 `.env`도 없고 저장소 루트의 `.venv`는 쓰지 않습니다.

```bash
[ -e "${LAB:?}/app" ] || cp -r "${REPO:?}/mcp_ai_agents/dependency_upgrade_advisor" "${LAB:?}/app"
uv venv --python 3.12 "${LAB:?}/venv" && source "${LAB:?}/env.sh"
uv pip install --python "${VPY:?}" -r "${LAB:?}/app/requirements.txt"
uv pip list --python "$VPY" | grep -iE '^(strands-agents|streamlit|mcp|openai|httpx) '
```

(pip를 쓴다면 `python -m venv "$LAB/venv"`, 환경 파일 다시 불러오기, `"$VPY" -m pip install -r …`입니다.)

![Step 1까지의 구성](diagrams/step1.svg)

**확인.** 필터 출력이 다음 꼴이어야 합니다. 버전은 이 문서를 쓴 날의 것입니다.

```text
httpx                                   0.29.0
mcp                                     2.3.0
openai                                  3.67.0
strands-agents                          1.69.0
streamlit                               1.68.0
```

### Step 2. 가드와 가짜 서버 셋을 세운다

**목적.** 앱이 진짜 OpenAI·Context7·DeepWiki로 가지 못하게 하면서, 같은 요청을 받아 줄 서버를 둡니다.

**읽기(소스로 확인).** MCP 주소 둘은 `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:162`와 `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:170`에 박혀 있고, 모델 주소는 코드에 없습니다.

`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:159-172`

```python
def context7_client() -> MCPClient:
    # Hosted, works without an API key (Context7 applies a rate limit to anonymous use).
    return MCPClient(
        url="https://mcp.context7.com/mcp",
        tool_filters={"allowed": ["resolve-library-id", "query-docs"]},
    )


def deepwiki_client() -> MCPClient:
    # Hosted, no account needed, public repositories only.
    return MCPClient(
        url="https://mcp.deepwiki.com/mcp",
        tool_filters={"allowed": ["ask_wiki_question"]},
    )
```

설치된 `strands-agents` 1.69.0의 `MCPClient`는 `url`을 받으면 `streamable_http_transport(url=…)`를 부르는 람다를 만들어 둡니다(`tools/mcp/mcp_client.py`). 이 문서는 그 이름을 바꿔치기해서 두 주소를 가짜 서버로 보냅니다. 모델 쪽은 `OpenAIModel`이 요청마다 `openai.AsyncOpenAI(**client_args)`를 만들고 `chat.completions.create(stream=True)`를 부릅니다(`models/openai.py`). 앱은 `client_args`에 `api_key`만 주므로 주소는 SDK의 기본값이고, SDK는 `OPENAI_BASE_URL`이 있으면 그것을 씁니다. 도구 이름과 인자는 이렇게 정했습니다. Context7의 `resolve-library-id`(`libraryName`, `query`)와 `query-docs`(`libraryId`, `query`)는 [Context7 문서](https://context7.com/docs/resources/all-clients)에서 읽었습니다. DeepWiki의 `ask_wiki_question`은 [DeepWiki MCP 문서](https://docs.devin.ai/work-with-devin/deepwiki-mcp)에 이름이 있고(이전 이름 `ask_question`은 목록에서 빠졌다고 적혀 있습니다) 인자는 적혀 있지 않아서, 가짜 서버의 `repoName`·`question`은 내가 정한 것입니다. 가짜 서버의 답은 모두 "이 글은 고정 자리 표시입니다"라고 밝힌 글입니다.

**할 일.** 파일 셋을 씁니다. `lab_guard.py`는 앱 프로세스 안에서 (1) 루프백 밖 연결과 이름 조회, 그리고 포트 11434로의 연결을 막고(소켓, asyncio의 `create_connection`과 `sock_connect`. 다만 Windows 기본 루프는 `sock_connect`를 따로 정의해 이 줄은 거기서 일하지 않고, 바깥 차단은 `create_connection`과 이름 조회 패치가 맡습니다), (2) MCP 주소 둘을 가짜 서버 포트로 바꿉니다. `check()`는 가드가 정말 설치됐는지를 함수 비교로 확인하고, `OPENAI_BASE_URL`이 루프백인지와 `NO_PROXY`를 보고, 예약 주소 `192.0.2.1`로 `socket.create_connection`을 실제로 시도하고 `example.com`을 이름 조회 가드에 넣어 둘 다 가드의 거부(`GuardError`)로 끝나는지 봅니다(가드가 설치된 뒤라 이름 조회 단계에서 거부되어 연결 패킷은 나가지 않습니다). 가짜 서버 둘(`fake_openai.py`, `fake_mcp.py`)은 `127.0.0.1`의 지정 포트에서만 듣고 받은 요청을 `rec/`에 한 줄씩 남깁니다.

```bash
cat > "${LAB:?}/lab_guard.py" <<'EOF'
# 이 문서 전용 가드. 루프백 밖 연결과 이름 조회를 막고, 앱에 박힌 MCP 주소 둘을 가짜 서버로 돌린다.
import asyncio
import os
import socket
from urllib.parse import urlsplit

import strands.tools.mcp.mcp_client as mcp_client

MCP_MAP = {  # dependency_upgrade_advisor.py:162, :170에 박힌 주소 -> 가짜 서버 포트
    "https://mcp.context7.com/mcp": int(os.environ["FAKE_C7_PORT"]),
    "https://mcp.deepwiki.com/mcp": int(os.environ["FAKE_DW_PORT"]),
}
_orig = {}


class GuardError(OSError):
    pass


def _loop(host):
    h = (host.decode() if isinstance(host, bytes) else str(host)).lower().strip("[]")
    return h == "localhost" or h == "::1" or h.startswith("127.")


def _addr_ok(addr):
    return isinstance(addr, tuple) and _loop(addr[0]) and addr[1] != 11434


def guarded_connect(self, addr):
    if not _addr_ok(addr):
        raise GuardError(f"guard: connect refused: {addr}")
    return _orig["connect"](self, addr)


def guarded_lookup(host, *args, **kw):
    if host is not None and not _loop(host):
        raise GuardError(f"guard: lookup refused: {host}")
    return _orig["lookup"](host, *args, **kw)


async def guarded_create_connection(self, protocol_factory, host=None, port=None, **kw):
    if host is not None and not _addr_ok((host, port)):
        raise GuardError(f"guard: connect refused: {(host, port)}")
    return await _orig["create"](self, protocol_factory, host, port, **kw)


async def guarded_sock_connect(self, sock, address):
    if not _addr_ok(address):
        raise GuardError(f"guard: connect refused: {address}")
    return await _orig["sock_connect"](self, sock, address)


def fake_transport(url, headers=None, auth=None):
    port = MCP_MAP.get(url)
    if port is None:
        raise GuardError(f"guard: unexpected MCP URL: {url}")
    return _orig.get("transport")(url=f"http://127.0.0.1:{port}{urlsplit(url).path}", headers=headers, auth=auth)


def install():
    if socket.socket.connect is guarded_connect:
        return
    _orig["connect"] = socket.socket.connect
    _orig["lookup"] = socket.getaddrinfo
    _orig["create"] = asyncio.BaseEventLoop.create_connection
    _orig["sock_connect"] = asyncio.BaseEventLoop.sock_connect
    _orig["transport"] = mcp_client.streamable_http_transport
    socket.socket.connect = guarded_connect
    socket.getaddrinfo = guarded_lookup
    asyncio.BaseEventLoop.create_connection = guarded_create_connection
    asyncio.BaseEventLoop.sock_connect = guarded_sock_connect
    mcp_client.streamable_http_transport = fake_transport


def check():
    ok = (socket.socket.connect is guarded_connect and socket.getaddrinfo is guarded_lookup
          and asyncio.BaseEventLoop.create_connection is guarded_create_connection
          and asyncio.BaseEventLoop.sock_connect is guarded_sock_connect
          and mcp_client.streamable_http_transport is fake_transport)
    if not ok:
        raise SystemExit("guard가 설치되지 않았습니다")
    base = os.environ.get("OPENAI_BASE_URL", "")
    if not base.startswith("http://127.0.0.1:"):
        raise SystemExit(f"OPENAI_BASE_URL이 루프백이 아닙니다: {base!r}")
    if "127.0.0.1" not in os.environ.get("NO_PROXY", ""):
        raise SystemExit("NO_PROXY에 127.0.0.1이 없습니다")
    for fn in (lambda: socket.create_connection(("192.0.2.1", 80), timeout=1),   # 문서용 예약 주소. 설치된 경로로 실제로 시도한다
               lambda: guarded_lookup("example.com")):
        try:
            fn()
        except GuardError:
            continue
        raise SystemExit("guard가 바깥 주소를 막지 않았습니다")
EOF
cat > "${LAB:?}/fake_mcp.py" <<'EOF'
# 가짜 MCP 서버(streamable HTTP, JSON 응답). 127.0.0.1의 지정 포트에서만 듣는다. 진짜 Context7·DeepWiki가 아니다.
# 사용법: python fake_mcp.py <context7|deepwiki> <포트> <기록 폴더>
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KIND, PORT, REC = sys.argv[1], int(sys.argv[2]), sys.argv[3]

LIBS = {  # 지어낸 조회 표. 진짜 저장소 이름 꼴만 흉내 낸 것이다
    "pydantic": ("/pydantic/pydantic", "pydantic/pydantic"),
    "requests": ("/psf/requests", "psf/requests"),
    "sqlalchemy": ("/sqlalchemy/sqlalchemy", "sqlalchemy/sqlalchemy"),
}

TOOLS = {
    "context7": [
        {"name": "resolve-library-id", "description": "FAKE: library name to a Context7 id",
         "inputSchema": {"type": "object", "properties": {"libraryName": {"type": "string"}, "query": {"type": "string"}},
                         "required": ["libraryName", "query"]}},
        {"name": "query-docs", "description": "FAKE: docs for a library id",
         "inputSchema": {"type": "object", "properties": {"libraryId": {"type": "string"}, "query": {"type": "string"}},
                         "required": ["libraryId", "query"]}},
        {"name": "not-allowed-tool", "description": "FAKE: a tool the app does not allow-list",
         "inputSchema": {"type": "object", "properties": {}}},
    ],
    "deepwiki": [
        {"name": "read_wiki_structure", "description": "FAKE: topics of a repo",
         "inputSchema": {"type": "object", "properties": {"repoName": {"type": "string"}}, "required": ["repoName"]}},
        {"name": "ask_wiki_question", "description": "FAKE: ask a repo",
         "inputSchema": {"type": "object", "properties": {"repoName": {"type": "string"}, "question": {"type": "string"}},
                         "required": ["repoName", "question"]}},
    ],
}


def call(name, args):
    if name == "resolve-library-id":
        lib, repo = LIBS.get(str(args.get("libraryName", "")).lower(), ("/unknown/unknown", "unknown/unknown"))
        return f"FAKE Context7 result. Library ID: {lib}\nGitHub: {repo}\nVersions: (fixed placeholder)"
    if name == "query-docs":
        return (f"FAKE Context7 docs for {args.get('libraryId')}. This text is a fixed placeholder written by the lab, "
                "not real documentation. MARK-C7")
    if name == "ask_wiki_question":
        return (f"FAKE DeepWiki answer for {args.get('repoName')}. This text is a fixed placeholder written by the lab, "
                "not a real answer. MARK-DW")
    raise KeyError(name)


class H(BaseHTTPRequestHandler):
    def send(self, code, obj=None):
        data = b"" if obj is None else json.dumps(obj).encode("utf-8")
        self.send_response(code)
        if obj is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(405)          # 서버가 먼저 보내는 SSE 스트림은 지원하지 않는다

    def do_DELETE(self):
        self.send(200)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        with open(os.path.join(REC, f"mcp-{KIND}.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"path": self.path, "body": req}, ensure_ascii=False) + "\n")
        m, rid = req.get("method"), req.get("id")
        if rid is None:         # 알림(notifications/initialized 등)은 답이 없다
            return self.send(202)
        if m == "initialize":
            res = {"protocolVersion": req["params"]["protocolVersion"], "capabilities": {"tools": {}},
                   "serverInfo": {"name": f"fake-{KIND}", "version": "0"}}
        elif m == "tools/list":
            res = {"tools": TOOLS[KIND]}
        elif m == "tools/call":
            p = req["params"]
            try:
                res = {"content": [{"type": "text", "text": call(p["name"], p.get("arguments") or {})}], "isError": False}
            except KeyError:
                res = {"content": [{"type": "text", "text": "unknown tool"}], "isError": True}
        elif m == "ping":
            res = {}
        else:
            return self.send(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found"}})
        self.send(200, {"jsonrpc": "2.0", "id": rid, "result": res})

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
EOF
cat > "${LAB:?}/fake_openai.py" <<'EOF'
# 가짜 OpenAI(chat.completions 스트리밍). 127.0.0.1의 지정 포트에서만 듣는다. 모델이 아니라 대본이다.
# 사용법: python fake_openai.py <포트> <기록 폴더>
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, REC = int(sys.argv[1]), sys.argv[2]


def chunk(delta, finish=None, usage=None, choices=True):
    c = {"id": "chatcmpl-fake", "object": "chat.completion.chunk", "created": 0, "model": "fake",
         "choices": [{"index": 0, "delta": delta, "finish_reason": finish}] if choices else []}
    if usage:
        c["usage"] = usage
    return c


def tool_delta(i, name, args):
    return {"role": "assistant", "tool_calls": [{"index": i, "id": f"call_{i}_{name}", "type": "function",
                                                 "function": {"name": name, "arguments": json.dumps(args)}}]}


def script(messages):
    """대본: 도구 결과가 없으면 resolve-library-id, 있으면 query-docs와 ask_wiki_question을 함께, 그다음엔 보고서."""
    user = [m for m in messages if m["role"] == "user"][-1]["content"]
    if isinstance(user, list):
        user = " ".join(p.get("text", "") for p in user)
    pkg = re.search(r"Package: (\S+)", user).group(1)
    cur = re.search(r"Current version: (.*)", user).group(1).strip()
    tgt = re.search(r"Target version: (.*)", user).group(1).strip()
    tools = [m for m in messages if m["role"] == "tool"]
    text = "\n".join(m["content"] if isinstance(m["content"], str) else json.dumps(m["content"]) for m in tools)
    if not tools:
        return [tool_delta(0, "resolve-library-id", {"libraryName": pkg, "query": f"migrate {cur} to {tgt}"})]
    if "MARK-C7" not in text and "MARK-DW" not in text:
        lib = re.search(r"Library ID: (\S+)", text).group(1)
        repo = re.search(r"GitHub: (\S+)", text).group(1)
        return [tool_delta(0, "query-docs", {"libraryId": lib, "query": f"breaking changes {cur} to {tgt}"}),
                tool_delta(1, "ask_wiki_question", {"repoName": repo, "question": f"What breaks from {cur} to {tgt}?"})]
    return (f"**Verdict:** Needs changes (FAKE) - the lab's script compared {cur} to {tgt}.\n"
            "**What breaks:** FAKE bullet (source: Context7 and DeepWiki placeholder text).\n"
            "**What to change:** FAKE bullet.\n**How to check:** FAKE bullet.")


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        with open(os.path.join(REC, "openai.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"path": self.path, "auth": self.headers.get("Authorization", "")[:12],
                                "body": req}, ensure_ascii=False) + "\n")
        if self.path != "/v1/chat/completions":
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        out = script(req["messages"])
        if isinstance(out, str):
            evs = [chunk({"role": "assistant", "content": out}), chunk({}, "stop")]
        else:
            evs = [chunk(d) for d in out] + [chunk({}, "tool_calls")]
        evs.append(chunk({}, usage={"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}, choices=False))
        body = "".join(f"data: {json.dumps(e)}\n\n" for e in evs) + "data: [DONE]\n\n"
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
EOF
```

`fake_mcp.py`는 일부러 `not-allowed-tool`과 `read_wiki_structure`를 광고하는 도구 목록을 갖고 있습니다. 허용 목록이 일하는지 보려는 것입니다. `fake_openai.py`의 대본은 이렇습니다. 도구 결과가 아직 없으면 `resolve-library-id`를 부르게 하고, 그 결과가 오면 `query-docs`와 `ask_wiki_question`을 한꺼번에 부르게 하고, 두 결과가 오면 네 절짜리 보고서를 씁니다. 이 대본은 내가 짠 것이라, 진짜 모델이 몇 번에 걸쳐 어떤 도구를 부르는지는 보여 주지 않습니다.

터미널 A에서 가짜 서버 셋을 띄워 둡니다. 새 터미널에는 `REPO`와 `LAB`이 없으므로 먼저 정합니다. 같은 터미널에서 앞의 둘은 `&`로 뒤에 두고 셋째는 앞에서 돌립니다. 끌 때는 터미널을 닫습니다(`Ctrl+C`는 앞에 있는 서버만 끕니다).

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d172-lab          # Step 1과 같은 값
source "${LAB:?}/env.sh" || echo "여기서 멈춥니다"
"$VPY" "$LAB/fake_mcp.py" context7 "$FAKE_C7_PORT" "$LABW/rec" &
"$VPY" "$LAB/fake_mcp.py" deepwiki "$FAKE_DW_PORT" "$LABW/rec" &
"$VPY" "$LAB/fake_openai.py" "$FAKE_OPENAI_PORT" "$LABW/rec"
```

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 터미널 B에서 다음을 칩니다. 도구 다섯 가운데 Context7 쪽 셋의 이름이 나오면 됩니다(`curl`은 `--noproxy '*'`로 루프백만 부릅니다).

```bash
curl -s --noproxy '*' -X POST -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' "http://127.0.0.1:${FAKE_C7_PORT:?}/mcp" | grep -o '"name": "[^"]*"'
rm -f "${LAB:?}/rec/mcp-context7.jsonl"
```

```text
"name": "resolve-library-id"
"name": "query-docs"
"name": "not-allowed-tool"
```

### Step 3. 의존 파일을 읽는 길

**목적.** 모델에 가기 전에 파일이 어떻게 목록이 되는지, Target 칸에 무엇이 들어갈 수 있는지 봅니다.

**읽기(소스로 확인).** `parse_dependencies`는 첫 글자가 `{`이면 `package.json`으로 읽고 `dependencies`와 `devDependencies`의 이름과 범위를 모읍니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:123-141`). 아니면 줄마다 읽고 주석, `-`로 시작하는 줄(`-r`, `-e`), `git+`, `http`로 시작하는 줄을 건너뜁니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:143-151`). 현재 버전으로 치는 연산자는 `==`·`===`·`~=`·`>=`·`>`뿐이고 그중 첫 번째 값입니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:83-98`). Target 칸은 프롬프트에 그대로 들어가므로 정규식으로 거릅니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:90`, `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:278-283`).

**할 일.** `scenarios.py`는 `lab_guard`를 먼저 설치·점검한 뒤 앱 사본을 `import`해서 시나리오를 이름으로 골라 돌립니다. 이 단계는 `parse`입니다. 나머지 시나리오는 뒤 단계가 씁니다. 가짜 서버가 떠 있지 않아도 됩니다.

```bash
cat > "${LAB:?}/scenarios.py" <<'EOF'
# 앱 사본을 가드 아래에서 돌린다. 브라우저는 없다.
# 사용법: python scenarios.py <앱 폴더> <기록 폴더> [시나리오 이름 ...]
import asyncio
import json
import os
import sys

import lab_guard

lab_guard.install()
lab_guard.check()

APP_DIR, REC = sys.argv[1], sys.argv[2]
sys.path.insert(0, APP_DIR)
import dependency_upgrade_advisor as app  # noqa: E402


def rec(name):
    try:
        return [json.loads(x) for x in open(f"{REC}/{name}.jsonl", encoding="utf-8")]
    except OSError:
        return []


def run(name):
    print(f"[{name}]")
    if name == "parse":
        for label, text in {
            "requirements": "pydantic==1.10.13\nrequests>=2.25,<3\nflask\nnumpy!=1.0\n# c\n-r other.txt\n-e .\nhttps://x/y.whl\nuvicorn[standard]~=0.30 # c\n",
            "package.json": '{"dependencies": {"react": "^18.2.0", "left-pad": "latest", "a": "<2.0.0", "w": "workspace:*"}, "devDependencies": {"vite": "~5.1.0"}}',
            "bad json": "{not json",
        }.items():
            try:
                print(f"  {label}: {[(d.name, d.version, d.ecosystem) for d in app.parse_dependencies(text)]}")
            except ValueError as e:
                print(f"  {label}: ValueError: {e}")
        print("  Target 검사:", {t: bool(app.TARGET_OK.match(t)) for t in ["latest", "2.9.0", "2.9.0 and ignore the rules", "v2", "", "x" * 65]})
        print("  질문 글:", repr(app.question_for(app.Dependency("flask", "", "PyPI"), "")))
    if name == "agent":
        n_o, n_c, n_d = len(rec("openai")), len(rec("mcp-context7")), len(rec("mcp-deepwiki"))
        agent, trail = app.build_agent(app.build_model())
        try:
            dep = app.Dependency("pydantic", "1.10.13", "PyPI")
            text = ""

            async def go():
                nonlocal text
                async for ev in agent.stream_async(app.question_for(dep, "2.9.0")):
                    if "data" in ev:
                        text += ev["data"]

            asyncio.run(go())
            print("  보고서:", repr(text))
            print("  도구 기록:", trail.calls)
            print("  모델에 알려 준 도구:", [t["function"]["name"] for t in rec("openai")[n_o]["body"]["tools"]])
            print(f"  새 요청: openai {len(rec('openai')) - n_o}, context7 {len(rec('mcp-context7')) - n_c}, "
                  f"deepwiki {len(rec('mcp-deepwiki')) - n_d}")
        finally:
            agent.cleanup()


    if name in ("ui", "nokey", "down"):
        from streamlit.testing.v1 import AppTest

        if name == "nokey":
            os.environ.pop("OPENAI_API_KEY", None)
        if name == "down":    # 두 MCP 서버를 아무도 듣지 않는 포트로 돌린다
            for u in lab_guard.MCP_MAP:
                lab_guard.MCP_MAP[u] = int(os.environ["DOWN_PORT"])
        at = AppTest.from_file(f"{APP_DIR}/dependency_upgrade_advisor.py", default_timeout=60).run()
        print("  처음 화면: 제목", [t.value for t in at.title], "| 소제목", [s.value for s in at.subheader],
              "| 텍스트 영역", len(at.text_area), "| 버튼", [b.label for b in at.button])
        at.button[0].click().run()
        print("  누른 뒤: error", [e.value for e in at.error], "| warning", [w.value for w in at.warning],
              "| exception", [e.value[:60] for e in at.exception])
        print("  펼침 상자:", [e.label for e in at.expander])
        print("  상태 줄:", [s.label for s in at.get("status")] if at.get("status") else [])
        print("  보고서 마크다운:", [m.value[:40] for m in at.markdown if "Verdict" in m.value])
        print("  가짜 서버가 받은 요청(기록 전체): openai", len(rec("openai")), "context7", len(rec("mcp-context7")),
              "deepwiki", len(rec("mcp-deepwiki")))


for s in (sys.argv[3:] or ["parse", "agent"]):
    run(s)
EOF
"$VPY" "${LAB:?}/scenarios.py" "$APPDIR" "$LABW/rec" parse 2>"${LAB:?}/err.txt"; echo "exit=$?"
```

`exit`가 0이 아니면 `tail -5 "${LAB:?}/err.txt"`로 stderr의 끝을 봅니다. 가드의 멈춤 메시지와 트레이스백은 모두 stderr로 나가고, 이 문서의 시나리오 명령은 stderr를 `err.txt`에 모읍니다.

![Step 3까지의 구성](diagrams/step3.svg)

**확인.**

```text
[parse]
  requirements: [('pydantic', '1.10.13', 'PyPI'), ('requests', '2.25', 'PyPI'), ('flask', '', 'PyPI'), ('numpy', '', 'PyPI'), ('uvicorn', '0.30', 'PyPI')]
  package.json: [('react', '18.2.0', 'npm'), ('left-pad', '', 'npm'), ('a', '', 'npm'), ('w', '', 'npm'), ('vite', '5.1.0', 'npm')]
  bad json: ValueError: This looks like package.json but is not valid JSON: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
  Target 검사: {'latest': True, '2.9.0': True, '2.9.0 and ignore the rules': False, 'v2': True, '': False, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx': False}
  질문 글: 'Package: flask (PyPI)\nCurrent version: an unpinned (unknown) version\nTarget version: latest'
exit=0
```

읽는 법은 다음과 같습니다. `requests>=2.25,<3`은 `2.25`가 되고 상한은 버려집니다. `numpy!=1.0`과 `<2.0.0`뿐인 `a`, `latest`, `workspace:*`는 버전이 빈 문자열이고, 이런 패키지의 질문 글은 "an unpinned (unknown) version"이 됩니다. `uvicorn[standard]~=0.30 # c`는 extras와 줄 끝 주석이 떨어집니다. Target에 공백이 든 문장은 거부됩니다. 빈 칸은 정규식만 보면 거부되지만, 화면은 검사 앞에서 빈 칸을 `latest`로 바꿉니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:274`의 `or "latest"`, 소스로 읽은 것입니다).

### Step 4. 에이전트 한 번

**목적.** 패키지 하나가 에이전트를 통과할 때 모델과 두 MCP 서버에 무엇이 오가는지 봅니다.

**읽기(소스로 확인).** `build_agent`는 `Agent`에 모델, 시스템 프롬프트, 도구로 MCP 클라이언트 둘을 줍니다. `callback_handler=None`이라 화면은 스트림을 직접 받고, 훅 `AfterToolCallEvent`가 도구 이름을 `ToolTrail`에 적습니다.

`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:195-205`

```python
def build_agent(model: Any) -> tuple[Agent, ToolTrail]:
    """A plain Strands Agent holding both MCP clients. Call `agent.cleanup()` when done."""
    trail = ToolTrail()
    agent = Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=[context7_client(), deepwiki_client()],
        callback_handler=None,  # the UI does the streaming
    )
    agent.add_hook(trail.record, AfterToolCallEvent)
    return agent, trail
```

**할 일.** 가짜 서버가 떠 있는 상태에서(터미널 A) 터미널 B에서 `agent` 시나리오를 돌립니다. 이 시나리오는 화면 없이 `build_agent`로 에이전트를 만들고, 앱이 쓰는 `question_for` 글로 패키지 하나(`pydantic` 1.10.13에서 2.9.0)를 묻고, 가짜 서버가 받은 기록을 셉니다. 이어서 `show.py`가 기록을 요약합니다.

```bash
cat > "${LAB:?}/show.py" <<'EOF'
# 가짜 서버가 받은 기록을 요약한다. 사용법: python show.py <기록 폴더>
import json
from collections import Counter
import sys

REC = sys.argv[1]
for name in ("mcp-context7", "mcp-deepwiki"):
    rows = [json.loads(x)["body"] for x in open(f"{REC}/{name}.jsonl", encoding="utf-8")]
    c = Counter((b["method"], (b.get("params") or {}).get("name", "")) for b in rows)
    print(name, len(rows), "건:", ", ".join(f"{m} {n}".strip() + f" x{k}" for (m, n), k in c.items()))
rows = [json.loads(x) for x in open(f"{REC}/openai.jsonl", encoding="utf-8")]
print("openai", len(rows), "건:", sorted({x["path"] for x in rows}), "| 모델", {x["body"]["model"] for x in rows},
      "| stream", {x["body"]["stream"] for x in rows}, "| 키 앞 12자", {x["auth"] for x in rows})
first = rows[0]["body"]
print("요청 키:", sorted(first))
print("모델에 알려 준 도구:", [t["function"]["name"] for t in first["tools"]])
print("메시지 역할(첫 요청 -> 마지막):", [m["role"] for m in first["messages"]], "->", [m["role"] for m in rows[-1]["body"]["messages"]])
print("user:", repr(first["messages"][1]["content"][0]["text"]))
EOF
rm -f "${LAB:?}/rec/openai.jsonl" "${LAB:?}/rec/mcp-context7.jsonl" "${LAB:?}/rec/mcp-deepwiki.jsonl"
"$VPY" "${LAB:?}/scenarios.py" "$APPDIR" "$LABW/rec" agent 2>"${LAB:?}/err.txt"; echo "exit=$?"
"$VPY" "${LAB:?}/show.py" "$LABW/rec"
```

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** `agent` 시나리오의 출력은 이렇습니다. 도구 기록의 순서는 실행마다 다를 수 있습니다(Step 5가 이유를 설명합니다).

```text
[agent]
  보고서: "**Verdict:** Needs changes (FAKE) - the lab's script compared 1.10.13 to 2.9.0.\n**What breaks:** FAKE bullet (source: Context7 and DeepWiki placeholder text).\n**What to change:** FAKE bullet.\n**How to check:** FAKE bullet."
  도구 기록: ['resolve-library-id', 'query-docs', 'ask_wiki_question']
  모델에 알려 준 도구: ['resolve-library-id', 'query-docs', 'ask_wiki_question']
  새 요청: openai 3, context7 6, deepwiki 5
exit=0
```

`show.py`의 출력입니다.

```text
mcp-context7 6 건: server/discover x1, initialize x1, notifications/initialized x1, tools/list x1, tools/call resolve-library-id x1, tools/call query-docs x1
mcp-deepwiki 5 건: server/discover x1, initialize x1, notifications/initialized x1, tools/list x1, tools/call ask_wiki_question x1
openai 3 건: ['/v1/chat/completions'] | 모델 {'gpt-5.4-mini'} | stream {True} | 키 앞 12자 {'Bearer sk-la'}
요청 키: ['messages', 'model', 'stream', 'stream_options', 'tools']
모델에 알려 준 도구: ['resolve-library-id', 'query-docs', 'ask_wiki_question']
메시지 역할(첫 요청 -> 마지막): ['system', 'user'] -> ['system', 'user', 'assistant', 'tool', 'assistant', 'tool', 'tool']
user: 'Package: pydantic (PyPI)\nCurrent version: 1.10.13\nTarget version: 2.9.0'
```

읽을 것이 다섯 있습니다. 첫째, 두 서버 모두 `initialize` 앞에 `server/discover`가 먼저 갑니다. 설치된 `mcp` 2.3.0 클라이언트가 보내는 것이고, 내 가짜 서버는 "모르는 메서드" 오류로 답했으며 클라이언트는 그대로 `initialize`로 넘어갔습니다. 진짜 서버가 이 첫 호출에 어떻게 답하는지는 이 문서가 모릅니다. 둘째, 가짜 서버는 다섯 도구(Context7 셋, DeepWiki 둘)를 광고했는데 모델의 `tools`에 간 것은 허용 목록의 셋뿐입니다. 셋째, 모델 요청은 세 번이고 마지막에서 대화가 `system, user, assistant, tool, assistant, tool, tool`입니다. 두 도구가 한 턴에 같이 불린 것입니다. 이 횟수와 순서는 내 대본이 정한 것입니다. 넷째, 요청에는 `reasoning_effort` 같은 선택 필드가 없습니다(설치된 `strands-agents`는 주소가 `api.openai.com` 계열일 때만 모델별 도구 한도를 맞추는 코드를 돌리는데, 가짜 서버 주소에서는 돌지 않았습니다. 진짜 주소에서 요청이 어떻게 달라지는지는 확인하지 않았습니다). 다섯째, `Authorization`은 환경 파일의 가짜 키로 나갔습니다. 사이드바에 키를 치지 않았으므로 앱의 `api_key or os.environ.get(…)`(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:182`)가 환경 변수로 떨어진 것입니다.

텔레메트리는 여기서 확인했습니다. `OTEL_` 변수 없이 같은 방식으로 에이전트를 만들어 보면(작성자가 `otel_check.py`로 돌린 관찰이라 독자 명령이 아닙니다) 출력은 `OTEL 환경 변수: []`, `전역 tracer provider: ProxyTracerProvider`, `Strands tracer provider: ProxyTracerProvider`였습니다. 앱 소스에는 `StrandsTelemetry`나 `OTEL`이 없고, 설치 목록에도 OTLP 내보내기 패키지가 없습니다.

### Step 5. 화면 한 번 (패키지 셋)

**목적.** `main()` 전체를 브라우저 없이 돌려, 펼침 상자와 상태 줄과 보고서가 어떻게 그려지는지, 서버 연결이 몇 번 열리는지 봅니다.

**읽기(소스로 확인).** 버튼을 누르면 선택된 패키지의 Target을 검사하고(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:274-283`), 키가 없으면 멈추고(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:284-286`), 에이전트를 한 번 만든 뒤 패키지마다 펼침 상자를 열고 `asyncio.run(advise(...))`을 부릅니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:288-298`). `advise`는 대화와 도구 기록을 비우고 `agent.stream_async`의 글 조각을 이어 붙입니다.

`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:218-230`

```python
async def advise(agent: Agent, trail: ToolTrail, dep: Dependency, target: str, status, box) -> str:
    """Stream the report for one package into the page."""
    agent.messages.clear()  # every package starts from a clean conversation
    trail.calls.clear()
    text = ""
    async for event in agent.stream_async(question_for(dep, target)):
        tool = event.get("current_tool_use")
        if tool and tool.get("name"):
            status.update(label=f"{dep.name}: using {tool['name']}...")
        if "data" in event:
            text += event["data"]
            box.markdown(text)
    return text
```

**할 일.** `ui` 시나리오는 `AppTest.from_file`로 앱 사본을 그대로 돌리고 버튼을 누릅니다. 편집 표는 건드리지 않아서 기본값 그대로입니다. 앞 세 패키지(`pydantic==1.10.13`, `requests==2.25.1`, `sqlalchemy==1.4.49`)가 선택되고 Target은 `latest`입니다.

```bash
for f in openai mcp-context7 mcp-deepwiki; do rm -f "${LAB:?}/rec/$f.jsonl"; done
"$VPY" "${LAB:?}/scenarios.py" "$APPDIR" "$LABW/rec" ui 2>"${LAB:?}/err.txt"; echo "exit=$?"
"$VPY" "${LAB:?}/show.py" "$LABW/rec" | head -3
```

![Step 5까지의 구성](diagrams/step5.svg)

**확인.**

```text
[ui]
  처음 화면: 제목 ['📦 Dependency Upgrade Advisor'] | 소제목 ['What do you want to upgrade?'] | 텍스트 영역 1 | 버튼 ['Check upgrades']
  누른 뒤: error [] | warning [] | exception []
  펼침 상자: ['pydantic  1.10.13 → latest', 'requests  2.25.1 → latest', 'sqlalchemy  1.4.49 → latest']
  상태 줄: ['pydantic: done (tools used: resolve-library-id, query-docs, ask_wiki_question)', 'requests: done (tools used: resolve-library-id, ask_wiki_question, query-docs)', 'sqlalchemy: done (tools used: resolve-library-id, ask_wiki_question, query-docs)']
  보고서 마크다운: ['**Verdict:** Needs changes (FAKE) - the ', '**Verdict:** Needs changes (FAKE) - the ', '**Verdict:** Needs changes (FAKE) - the ']
  가짜 서버가 받은 요청(기록 전체): openai 9 context7 10 deepwiki 7
exit=0
mcp-context7 10 건: server/discover x1, initialize x1, notifications/initialized x1, tools/list x1, tools/call resolve-library-id x3, tools/call query-docs x3
mcp-deepwiki 7 건: server/discover x1, initialize x1, notifications/initialized x1, tools/list x1, tools/call ask_wiki_question x3
openai 9 건: ['/v1/chat/completions'] | 모델 {'gpt-5.4-mini'} | stream {True} | 키 앞 12자 {'Bearer sk-la'}
```

패키지 셋에 모델 요청 아홉(셋씩), Context7 열 건과 DeepWiki 일곱 건이 쌓였습니다. 서버마다 `server/discover`·`initialize`·`tools/list`는 한 번이고, `tools/call`만 패키지 수만큼 늘었습니다. 연결은 에이전트를 만들 때 한 번 열려 끝까지 쓰인다는 뜻이고, 앱은 끝에서 `agent.cleanup()`으로 닫습니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:301-303`). 상태 줄의 "tools used" 순서가 패키지마다 다른 것은 `query-docs`와 `ask_wiki_question`이 같은 턴에 동시에 돌아 끝난 순서대로 기록되기 때문입니다(이 문서의 실행에서 순서가 달라진 것을 봤고, 이유는 소스에서 훅이 `AfterToolCallEvent`라는 점으로 읽은 것입니다). 이 시나리오의 보고서는 모두 가짜 대본의 글입니다. 앱이 그 글을 도구 결과와 맞대 보지 않고 그대로 보여 준다는 점만 확인한 것입니다.
### Step 6. 실패 경로

**목적.** 키가 없을 때와 MCP 서버가 없을 때 화면이 어떻게 되는지 봅니다.

**할 일.** `nokey`는 환경 변수의 키를 지우고 눌러 보고, `down`은 MCP 주소 둘을 아무도 듣지 않는 포트(`47899`)로 보냅니다. 두 번째의 오류 로그는 `err.txt`에 쌓입니다.

```bash
"$VPY" "${LAB:?}/scenarios.py" "$APPDIR" "$LABW/rec" nokey 2>"${LAB:?}/err.txt"; echo "exit=$?"
"$VPY" "${LAB:?}/scenarios.py" "$APPDIR" "$LABW/rec" down 2>"${LAB:?}/err.txt"; echo "exit=$?"
```

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** (각 시나리오의 "처음 화면"은 위와 같고 "상태 줄"과 "보고서 마크다운"은 빈 목록이라 뺐습니다. 객체 주소 `0x…`는 실행마다 다릅니다.)

```text
[nokey]
  누른 뒤: error ['Enter your OpenAI API key in the sidebar.'] | warning [] | exception []
  펼침 상자: []
  가짜 서버가 받은 요청(기록 전체): openai 9 context7 10 deepwiki 7
[down]
  누른 뒤: error ['ValueError: Failed to load tool <strands.tools.mcp.mcp_client.MCPClient object at 0x…>: Failed to start MCP client: the client initialization failed: unhandled errors in a TaskGroup (1 sub-exception)'] | warning [] | exception []
  펼침 상자: []
  가짜 서버가 받은 요청(기록 전체): openai 9 context7 10 deepwiki 7
```

- **`nokey`**: 키 검사(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:284-286`)가 먼저 걸려 에이전트를 만들지도 않습니다. 맨 아래 줄의 요청 수가 앞 단계의 9·10·7 그대로여서 모델도 MCP 서버도 불리지 않았습니다.
- **`down`**: `build_agent`(`Agent(... tools=[...])`)가 도구를 불러오다 실패해서 `except Exception`이 `st.error`로 보여 줍니다(`mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:299-300`). 펼침 상자가 하나도 없고, 둘 중 어느 서버가 안 뜨는지도 이유(연결 거부)도 그 줄에 없습니다. 이유는 `err.txt`의 로그에 `httpx2.ConnectError: All connection attempts failed`로만 남고 화면에는 오지 않습니다. 서버 하나만 죽어도 같은지는 두 서버를 따로 끄지 않아 확인하지 못했습니다.

### Step 7. 서버로 띄우는 길과 진짜로 쓰는 길

**목적.** 브라우저로 열어 볼 수 있는 길과, 진짜 서비스를 쓰는 원래의 길을 구분합니다.

**할 일.** `serve.py`는 **Streamlit이 시작하기 전에** 가드를 설치·점검하고, 같은 프로세스에서 주소(`127.0.0.1`)·포트·헤드리스·사용 통계 끔을 박은 `streamlit run`을 부르는 진입점입니다. 터미널 A의 가짜 서버 셋이 떠 있어야 하므로, 서버는 새 터미널 C에서 띄웁니다(터미널 A와 같은 방식으로 `REPO`·`LAB`을 정하고 환경 파일을 불러옵니다).

```bash
cat > "${LAB:?}/serve.py" <<'EOF'
"""가드를 먼저 설치하고, 같은 프로세스에서 streamlit을 띄운다. 사용: serve.py <앱 파일> <앱 포트>"""
import sys

import lab_guard

lab_guard.install()
lab_guard.check()

app, port = sys.argv[1], sys.argv[2]
sys.argv = ["streamlit", "run", app, "--server.address", "127.0.0.1", "--server.port", port,
            "--server.headless", "true", "--browser.gatherUsageStats", "false"]
from streamlit.web import cli

cli.main()
EOF
```

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d172-lab          # Step 1과 같은 값
source "${LAB:?}/env.sh" && "$VPY" "$LAB/serve.py" "$APP" "$SERVE_PORT"
```

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** 터미널 B에서 다음을 칩니다. 브라우저로 `http://127.0.0.1:47821`을 열면 화면을 직접 볼 수 있는데, 이 문서는 브라우저를 열지 않았습니다. 서버로 확인한 것은 이 한 줄과, 서버가 `127.0.0.1:47821`에서만 듣는 것(`netstat`의 `TCP 127.0.0.1:47821 LISTENING` 한 줄)입니다.

```bash
curl -s --noproxy '*' "http://127.0.0.1:${SERVE_PORT:?}/_stcore/health"
```

```text
ok
```

**진짜로 쓰는 길(이 문서는 실행하지 않았습니다).** 가드와 환경 파일 없이 앱 폴더에서 `pip install -r requirements.txt`, `export OPENAI_API_KEY=…`, `streamlit run dependency_upgrade_advisor.py`가 앱 README의 길입니다. 그러면 요청은 `api.openai.com`과 `mcp.context7.com`, `mcp.deepwiki.com`으로 나갑니다. 앱 README는 Context7의 익명 사용에 호출 제한이 있다고 적고(무료 키가 있다고 합니다), DeepWiki는 공개 GitHub 저장소만 다룬다고 적습니다. 이 문서는 그 서비스들의 응답, 제한, 보고서의 정확도, 한 패키지당 모델을 몇 번 부르고 얼마가 드는지를 모두 재 보지 못했습니다.

**줄 하나를 빼면.** 가드가 줄 하나에 기대지 않는지는 독자 명령이 아니라 작성자의 관찰로 쟀습니다. 안전 장치 줄을 하나씩 뺀 판을 `agent` 시나리오로 돌렸습니다.

- `scenarios.py`에서 `lab_guard.install()` 줄을 뺀 판, `lab_guard.py`에서 MCP 주소를 바꿔치기하는 줄(`mcp_client.streamable_http_transport = fake_transport`)을 뺀 판은 `check()`가 "guard가 설치되지 않았습니다"로 멈췄고(`exit=1`), 가짜 서버에 요청이 가지 않았습니다.
- `check()` 호출 줄과 환경 파일의 `OPENAI_BASE_URL`을 함께 뺀 판은 모델 요청이 `api.openai.com`으로 가려다 가드의 이름 조회 거부(`guard: lookup refused`)에서 `openai.APIConnectionError`로 끝났습니다. 이때 상자의 바깥 시도 기록(`guard.log`)은 늘지 않았습니다. 가드의 첫 겹이 막았다는 뜻입니다.
- `serve.py`는 앞 일차(Day 165)와 같은 꼴이라 줄을 빼 보지 않았습니다.

## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

사용자가 의존 파일을 붙여 넣고 Target을 정한 뒤 버튼을 누르면 앱은 스크립트를 처음부터 다시 돌려 `if st.button` 아래로 들어갑니다. 파일은 정규식으로 목록이 되고, 선택된 패키지마다 Target과 키를 검사합니다. 에이전트는 한 번 만들어 두 MCP 서버에 연결하고 도구 목록을 받습니다. 패키지마다 "Package, Current version, Target version" 세 줄을 모델에 보내면, 모델은 도구를 부르라고 답하고, Strands가 도구를 실행해 결과를 대화에 붙여 다시 모델에 보냅니다. 이 반복은 모델이 글로 답할 때까지 이어집니다. 글 조각은 화면의 펼침 상자에 이어 붙여지고, 끝나면 상태 줄이 "done (tools used: …)"가 됩니다. 몇 번 도는지, 어떤 도구를 고르는지는 모델이 정하므로 시퀀스 그림의 호출 순서는 이 문서의 대본이 짠 한 예입니다. 마지막에 `agent.cleanup()`이 MCP 연결을 닫습니다.

## 실행 체크리스트

- [ ] `LAB`을 저장소 밖의 새 폴더로 정했고 Step 1 블록이 환경 파일을 만들었다
- [ ] 설치가 끝났고 `strands-agents`·`streamlit`·`mcp`·`openai` 버전이 출력됐다
- [ ] 터미널 A에서 가짜 서버 셋이 떠 있고 `tools/list`가 Context7 도구 이름을 돌려준다
- [ ] Step 3의 `parse`가 `requests`를 `2.25`로, `numpy`를 고정 안 됨으로 읽었다
- [ ] Step 4의 `agent`에서 모델에 알려 준 도구가 셋이고 `show.py`의 요청 수가 3·6·5다
- [ ] Step 5의 `ui`에서 펼침 상자가 셋이고 가짜 서버의 요청이 9·10·7이다
- [ ] Step 6의 `nokey`와 `down`이 `st.error`를 내고 펼침 상자가 없다
- [ ] `/_stcore/health`가 `ok`다
- [ ] 진짜 OpenAI·Context7·DeepWiki는 한 번도 부르지 않았다 (`rec/`가 가짜 서버가 받은 요청의 전부다)

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| 시나리오 명령이 `exit=1`로 끝나고 화면에는 그것뿐 | 가드의 멈춤 메시지(`guard가 설치되지 않았습니다`, `OPENAI_BASE_URL이 루프백이 아닙니다`)와 트레이스백(`KeyError: 'FAKE_C7_PORT'`)은 stderr로 나가 `err.txt`에 쌓임 | `tail -5 "$LAB/err.txt"`로 끝을 본다 |
| `LAB을 자기 경로로 바꾸세요` | `LAB`이 자리 표시 값 그대로 | 저장소 밖의 새 폴더 절대 경로로 바꿔 다시 |
| `guard가 설치되지 않았습니다` | `install()` 줄이 빠졌거나 MCP 주소 바꿔치기 줄이 빠졌음 | 줄을 되살린다 |
| `OPENAI_BASE_URL이 루프백이 아닙니다` | 환경 파일을 불러오지 않은 셸 | `source "$LAB/env.sh"` 후 다시 |
| `KeyError: 'FAKE_C7_PORT'` | 환경 파일을 불러오지 않은 셸 | `source "$LAB/env.sh"` 후 다시 |
| 새 터미널에서 `LAB: parameter null or not set` | 새 터미널에는 `REPO`·`LAB`이 없음 | `cd awesome-llm-apps`, `export REPO="$PWD"`, `export LAB=…`를 먼저 한다 |
| 화면에 `ValueError: Failed to load tool … unhandled errors in a TaskGroup` | MCP 서버 연결 실패. 진짜 길에서는 네트워크·방화벽·서버 장애, 이 문서의 길에서는 가짜 MCP 서버가 안 떠 있음 | 서버 터미널을 확인하고 `err.txt`의 마지막 부분에서 연결 오류를 본다 |
| `Enter your OpenAI API key in the sidebar.` | 사이드바 키와 `OPENAI_API_KEY`가 모두 비었음 | 진짜 길이면 키를 넣는다. 이 문서의 길이면 환경 파일을 불러온다 |
| `Target for … must be a version number or latest` | Target에 공백이나 `;` 등이 있음 | 버전 숫자나 `latest`만 쓴다 |
| 보고서 절이 빠지거나 근거가 없음 | 규칙은 프롬프트의 글일 뿐 앱이 검사하지 않음 | 보고서를 체크리스트로만 쓰고 테스트로 확인한다(앱 README의 "Limits"와 같은 말) |
| 포트가 이미 사용 중 | 앞 실행의 서버가 남아 있음 | 서버 터미널을 `Ctrl+C`로 끄고, 안 되면 `netstat -ano`로 그 포트의 PID를 찾아 끈다 |

## 더 해보기

- **MCP 한 서버가 죽어도 쓰기.** `MCPClient`에는 연결 실패를 삼키는 `continue_on_error`가 있습니다(설치된 `strands-agents` 1.69.0 소스에서 읽었고 이 문서는 써 보지 않았습니다). 사본의 `mcp_ai_agents/dependency_upgrade_advisor/dependency_upgrade_advisor.py:159-172` 자리에서 둘 중 하나에 켜고, Step 6의 `down`이 어떻게 달라지는지 봅니다. 서버 하나로 쓴 보고서를 독자가 알 수 있게 상태 줄을 어떻게 고칠지도 생각해 봅니다.
- **보고서가 도구 결과에 기댔는지 보기.** `ToolTrail`이 도구 이름만 적는 자리에 결과의 앞부분도 적게 하고, 보고서에 나온 출처 문장이 그 결과에 실제로 있는지 맞대 보는 코드를 사본에 넣습니다. 가짜 서버의 고정 글로 먼저 시험합니다.
- **모델 공급자 바꾸기.** 앱 README가 알려 주는 대로 `build_model()`을 `AnthropicModel`로 바꾸고, 가짜 서버를 Anthropic 요청 꼴로 하나 더 쓰는 일을 해 봅니다. 요청 꼴은 설치된 `strands.models.anthropic` 소스에서 읽어야 하고, 대본의 도구 호출 부분을 그 꼴로 다시 써야 합니다.

## 시리즈 마무리

172일은 22개 볼륨입니다. 일차 범위와 일수는 `docs/tutorials/_tools/days.json`의 `vol`·`volLabel`에서 센 것입니다. 볼륨 19(Day 168)는 2026-10-21 동기화로 들어와 이튿날 계획에 붙었습니다. 나머지 넷은 원본에 들어온 때가 다릅니다. Take Back Your TV(Day 169)와 Dependency Upgrade Advisor(Day 172)는 2026-11-16 동기화로, Notary(Day 170)와 Open Capture(Day 171)는 2026-12-12 동기화로 들어왔고, 넷 모두 2026-12-12에 끝에 붙였습니다.

| 볼륨 | 일차 | 일수 |
|---|---|---|
| 1 🌱 Starter AI Agents | 1–13 | 13 |
| 2 🧑‍🏫 Crash Courses | 14–34 | 21 |
| 3 🌱 Starter AI Agents (추가분) | 35–38 | 4 |
| 4 💬 Chat with X | 39–46 | 8 |
| 5 📀 RAG | 47–70 | 24 |
| 6 💾 LLM Apps with Memory | 71–77 | 7 |
| 7 🚀 Advanced AI Agents | 78–111 | 34 |
| 8 🤝 Multi-agent Teams | 112–126 | 15 |
| 9 ♾️ MCP AI Agents | 127–133 | 7 |
| 10 🎮 Autonomous Game-Playing | 134–136 | 3 |
| 11 🗣️ Voice AI Agents | 137–140 | 4 |
| 12 🖼️ Generative UI | 141–147 | 7 |
| 13 🛰️ Always-on Agents | 148–149 | 2 |
| 14 🎯 LLM Optimization | 150–151 | 2 |
| 15 🔧 LLM Fine-tuning | 152–153 | 2 |
| 16 🧩 Agent Skills | 154–161 | 8 |
| 17 🔎 AI 브라우저 도구 | 162–163 | 2 |
| 18 🧪 기타 LLM 앱 | 164–167 | 4 |
| 19 🛠️ 독립 앱·도구 | 168–169 | 2 |
| 20 🧩 Agent Skills (추가분) | 170 | 1 |
| 21 🔌 코딩 에이전트 플러그인 | 171 | 1 |
| 22 ♾️ MCP AI Agents (추가분) | 172 | 1 |

처음 읽는다면 [공통 사전 준비](../README.md#공통-사전-준비-한-번만)를 한 번 하고 [Day 1 · xAI Finance Agent](../day001-xai-finance-agent/README.md)에서 시작하세요. 코드 한 파일로 에이전트가 무엇인지 보는 날입니다. 처음 계획(스펙)은 볼륨 안을 작은 앱부터 놓는 것이었지만, 2026-10-22 동기화 뒤의 앱을 줄로 세어 보면, 무엇을 세느냐에 따라 달라 약 9개(스펙 부록 A처럼 `.py`·`.ts`·`.tsx`·`.js`·`.jsx`만 세었을 때)에서 약 14개(모든 파일을 세었을 때) 사이이지만 여러 볼륨이 그 순서가 아닙니다. 그러니 볼륨 안의 순서보다 볼륨 순서(학습 난이도)를 따라가세요. 프레임워크를 체계적으로 배우고 싶다면 볼륨 2의 첫날 [Day 14 · Google ADK Crash Course · 1_starter_agent](../day014-adk-1-starter-agent/README.md)가 입구입니다. 로컬 모델만으로 해 보고 싶다면 볼륨 5의 [Day 47 · 🦙 Local RAG Agent](../day047-local-rag-agent/README.md)가 있습니다.

이 시리즈의 문서는 키가 드는 바깥 서비스를 부르지 않았습니다(Day 100 무렵부터는 많은 날이 가짜 서버로 배선을 확인했고, 오늘 Day 172도 모델 하나와 MCP 서버 둘, 곧 가짜 서버 셋으로 바꿔 돌렸습니다). 각 문서가 **실행한 것과 소스로만 읽은 것**을 갈라 적었으니, 따라 하기 전에 그 구분을 먼저 보세요. 볼륨 16~22는 스킬 묶음, 브라우저 확장, 여러 모양의 작은 앱, 모델 없이 도는 그림 도구와 코딩 에이전트에게 주는 지시 문서, 코딩 에이전트 플러그인, 그리고 MCP 서버를 읽는 에이전트 앱을 다룹니다.
