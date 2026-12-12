# Day 068 · 🧠 Agentic RAG with GPT-5

> 볼륨 5 📀 RAG · 난이도 ★★☆ · 예상 소요 105분(65분에서 늘린 것은 Step 6에서 보호 장치와 가짜 서버를 저장해 두 번 돌려 보는 손 시간과 `bs4` 점검이 더해졌기 때문입니다) · API 비용 0원(`gpt-6.2-sol` 채팅과 `text-embedding-3-small` 임베딩은 토큰 단위 종량제이지만, 이 문서의 확인은 모두 이 PC의 가짜 서버로 돌아 진짜 호출을 하지 않습니다 — Step 6) · 원본 앱: `rag_tutorials/agentic_rag_gpt5`

## 오늘 만들 것

오늘 앱은 240줄짜리 Streamlit 하나로 끝나는 가장 짧은 축의 agentic RAG입니다. 골격은 이 볼륨이 되풀이해 온 것과 같습니다 — agno의 `Knowledge`가 `LanceDb`(벡터 저장소)와 `OpenAIEmbedder`(임베딩)를 묶고, `Agent`가 그 지식 베이스와 채팅 모델(`OpenAIResponses`, 기본 id `gpt-6.2-sol`)을 묶어 `search_knowledge_base`라는 도구로 검색 여부를 스스로 판단합니다 — 이 판단 메커니즘 자체는 Day 047이 이미 소스로 확인했으므로 여기서는 되풀이하지 않습니다. 오늘 새로 보는 것은 세 가지입니다. 첫째, 모델 자체 — 이 문서를 처음 쓸 때 앱은 `OpenAIChat(id="gpt-5")`였지만 gpt-5 계열이 2026년 12월 11일에 종료되어, 원본이 PR #1497에서 환경변수 `OPENAI_MODEL`(기본 `gpt-6.2-sol`)과 Responses API 클라이언트 `OpenAIResponses`로 옮겼습니다. 앱은 `id`와 `api_key` 외에는 아무것도 지정하지 않습니다(Step 4). 둘째, `requirements.txt` 5줄에 `openai`가 이미 들어 있어서 — Day 047·050이 매번 씨름했던 "agno가 요구하는데 선언에는 없는" 패턴이 오늘은 없습니다(Step 1). 셋째, 그리고 가장 중요한 것은, 이 문서가 처음 찾은 결함이 이제 고쳐졌다는 사실입니다 — 예전 코드는 사이드바에 API 키를 입력하는 순간 `knowledge.add_content(url=url)`에서 항상 `AttributeError`로 멈춰 질문 입력창에 단 한 번도 이르지 못했습니다. `add_content`가 `insert`로 이름이 바뀐 Day 047·050과 같은 agno 버전 드리프트였고, 당시에는 Streamlit의 공식 테스트 도구 `AppTest`로 실제 앱 파일을 그대로 실행해 정확히 그 줄에서 멈추는 것을 직접 확인했습니다(Step 5·6). 같은 PR #1497이 두 호출부를 `add_url_to_knowledge()` 하나로 묶고 `knowledge.insert(url=url)`로 고치면서 `agno>=3.1.2`를 요구하게 했습니다. 앱 자체 README도 코드와 어긋나는 곳이 아직 몇 군데 있습니다 — 실제로 없는 `UrlKnowledge` 클래스를 언급하고, 기본 지식 소스를 Agno 공식 문서라 하지만 실제 기본 URL은 MCP·A2A를 비교하는 블로그 글이며, 추천 질문 문구도 코드의 버튼 3개와 다릅니다(문제 해결 — 모델을 "GPT-5-nano"라 부르던 오류는 같은 PR에서 사라졌습니다). 이 문서는 진짜 키 없이도 질문 화면 이후까지 갑니다. `OPENAI_BASE_URL`로 모델·임베딩 주소를 이 PC의 가짜 서버로 돌리고, 지식 소스 URL도 그 서버의 고정 페이지로 바꿔(Step 6) 키를 넣는 순간부터 답이 나오는 데까지 직접 실행했습니다. 이 과정에서 새 결함도 하나 찾았습니다. `requirements.txt`에 `beautifulsoup4`가 없어서, 설치한 그대로는 `insert(url=...)`가 웹 페이지를 읽지 못하고 경고 한 줄만 남긴 채 "적재됨"으로 표시합니다. 지식 베이스가 빈 채로 앱이 오류 없이 돕니다(Step 6). 가짜 서버의 답은 모두 "이 글은 고정 자리 표시입니다"라고 밝힌 글이라, 진짜 `gpt-6.2-sol`이 무엇을 답하는지는 확인하지 못했습니다.

![완성 아키텍처](diagrams/overview.svg)

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| OpenAI API 키 | `gpt-6.2-sol` 채팅과 `text-embedding-3-small` 임베딩 호출 인증. 이 문서의 확인에는 필요 없습니다(Step 6은 가짜 키와 가짜 서버를 씁니다) | https://platform.openai.com/ 에서 발급 |
| uv | 가상환경 생성과 패키지 설치 | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 절 참고 |
| 인터넷 연결 | PyPI 설치에만 씁니다. 코드가 URL을 내려받거나 OpenAI에 접속하는 지점은 Step 6의 가드가 막고 가짜 서버가 대신합니다 | 별도 설치 없음 |
| 빈 포트 하나 | Step 6의 가짜 서버(47901). 이미 쓰는 포트면 `FAKE_PORT`만 바꿉니다 | 별도 설치 없음 |

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 사용자 | 사이드바에 API 키·URL 입력, 질문 입력 | 코드 없음 (브라우저) |
| Streamlit UI | API 키·URL 입력 사이드바, 질문 입력과 답변 표시 | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:72-97`, `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:172-205` |
| 지식 소스 URL (기본 1개) | `insert`가 적재하는 대상 — MCP·A2A 비교 블로그 글 | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:103` |
| 지식 베이스 (load_knowledge) | LanceDB·임베더를 묶어 검색 인터페이스 제공, 프로세스당 한 번만 생성 | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:107-121` |
| 임베딩 모델 (text-embedding-3-small, OpenAI) | 청크·질의 텍스트를 1536차원 벡터로 변환(기본값 — 코드에 모델 id·차원 명시 없음) | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:116-118` |
| LanceDB (agentic_rag_docs) | 벡터·원문을 저장하는 로컬 파일 기반 저장소(`uri="tmp/lancedb"`) | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:112-115` |
| GPT-6.2 Sol 에이전트 (load_agent → create_agent) | 검색 도구 등록, 최종 답변 생성 | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:26-42` |
| 채팅 모델 (gpt-6.2-sol, OpenAI) | 최종 답변 생성 | `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:29-32` |

## 단계별 진행

### Step 1. 환경 만들기 — 5줄로 6개 import가 곧장 성공한다

**목적.** 격리된 가상환경에 `requirements.txt` 5줄을 설치하고, 이 앱이 쓰는 6개 import가 추가 설치 없이 바로 성공하는지 확인합니다.

**할 일.**

```bash
cd rag_tutorials/agentic_rag_gpt5
uv venv
uv pip install -r requirements.txt
```

(pip 대안: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`. Windows PowerShell은 활성화만 `.venv\Scripts\Activate.ps1`로 바꿉니다.)

이 저장소는 루트에 `pyproject.toml`이 있어 `uv run`이 방금 만든 환경 대신 루트의 `.venv`를 쓰므로, 이후 `uv run` 명령에는 모두 `--no-project`를 붙입니다.

`rag_tutorials/agentic_rag_gpt5/requirements.txt:1-5`

```text
streamlit
agno>=3.1.2
openai
lancedb
python-dotenv
```

(5줄입니다.) 2026-12-12에 이 요구 파일로 설치하니 **streamlit 1.68.0**, **agno 3.3.3**, **openai 3.67.0**, **lancedb 0.42.1**, **python-dotenv 1.2.4**를 포함해 총 71개 패키지가 받아졌습니다(직접 확인 — `uv pip install` 출력은 `Resolved 71 packages`/`Installed 71 packages`. 버전 고정이 느슨해 날짜에 따라 달라질 수 있습니다). 이 문서를 처음 쓸 때(2026-09-26)의 하한은 `agno>=2.2.10`이었고 3.0.11로 풀리는 것은 Day 038·047·050이 같은 하한에서 이미 겪은 드리프트였는데(Day 037의 앱은 `agno`에 하한 자체가 없습니다), 원본이 PR #1497에서 하한을 `agno>=3.1.2`로 올렸습니다 — gpt-6 계열이 Responses API로만 도구를 호출해 `OpenAIResponses`가 필요하기 때문입니다(앱 코드의 주석). 그 날들과 달리 이 앱의 `requirements.txt`에는 `openai`가 이미 3번째 줄로 들어 있습니다 — agno의 `agno.models.openai` 경로가 요구하는 패키지를 앱이 스스로 선언해 둔 것이라, 별도 설치 없이 곧장 아래 확인이 통과합니다. 다만 앱이 쓰는 웹 페이지 읽기(Step 6)에 필요한 `beautifulsoup4`는 이 다섯 줄에도, 설치된 71개에도 들어 있지 않습니다. import는 통과하고 Step 6에서야 드러납니다.

**그림.**

![Step 1까지의 구성](diagrams/step1.svg)

**확인.**

```bash
uv run --no-project python -c "
import streamlit as st
import os
from agno.agent import Agent
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.models.openai import OpenAIResponses
from agno.vectordb.lancedb import LanceDb, SearchType
from dotenv import load_dotenv
print('ALL IMPORTS OK')
"
```

직접 확인한 출력입니다(`OpenAIResponses`를 가져오는 지금 코드, agno 3.3.3):

```
ALL IMPORTS OK
```

### Step 2. 사이드바 — API 키 게이트와 URL 추가 UI

**목적.** API 키 입력창과 URL 추가 UI가 키 없이도 렌더링된다는 것, 그리고 나머지 화면 전체가 `if openai_key:` 뒤에 숨어 있다는 것을 확인합니다.

**할 일.**

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:77-82`

```python
    openai_key = st.text_input(
        "OpenAI API Key",
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        help="Get your key from https://platform.openai.com/"
    )
```

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:85-97`

```python
    st.subheader("🌐 Add Knowledge Sources")
    new_url = st.text_input(
        "Add URL",
        placeholder="https://www.theunwindai.com/p/mcp-vs-a2a-complementing-or-supplementing",
        help="Enter a URL to add to the knowledge base"
    )
    
    if st.button("➕ Add URL", type="primary"):
        if new_url:
            st.session_state.urls_to_add = new_url
            st.success(f"URL added to queue: {new_url}")
        else:
            st.error("Please enter a URL")
```

"Add URL" 버튼은 URL을 곧바로 적재하지 않고 `st.session_state.urls_to_add`에 큐잉만 합니다 — 실제 적재는 100행 이후, 키가 있을 때만 도는 블록이 담당합니다(Step 5). 이 파일 전체에서 `if openai_key:`(100행) 안쪽이 본문의 대부분(100~205행)을 차지하지만, 그렇다고 키를 넣기 전 화면이 사이드바 두 위젯뿐인 것은 아닙니다 — 이 문서를 쓸 당시 `AppTest`로 직접 확인하면 제목·설명 마크다운(현재 63~70행)·사이드바(입력 2개·버튼 1개)·안내 문구(207~217행)에 더해, 맨 아래 "How This Works" 펼침(219~240행)까지 이 시점에도 이미 렌더링됐습니다. `if openai_key:` 뒤에 숨는 것은 사이드바의 적재된 URL 목록(138~142행)과 URL 추가 처리(144~153행), 그리고 질문 입력·답변 영역(155행 이후)입니다. (이 문단과 Step 5 이후의 행 번호는 모델 교체 PR #1497이 파일 위쪽에 함수 세 개를 넣어 줄 번호가 밀린 현재 기준입니다.)

**그림.**

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** Streamlit 공식 테스트 도구 `AppTest`로 이 파일을 그대로(수정 없이) 실행해, 키가 없을 때 정확히 위젯 몇 개가 뜨는지 셉니다 — 브라우저를 열지 않고 스크립트만 구동하므로 네트워크가 필요 없습니다. 버튼 라벨에 이모지(`➕`)가 있어서, 출력이 파이프로 나가는 Git Bash 같은 터미널(표준출력이 `cp949`로 잡히는 환경)에서는 `PYTHONIOENCODING=utf-8`을 반드시 앞에 붙여야 `UnicodeEncodeError` 없이 끝까지 출력됩니다 — 진짜 PowerShell 콘솔 창은 이 문제가 없지만 붙여도 무해합니다.

```bash
PYTHONIOENCODING=utf-8 uv run --no-project python -c "
from streamlit.testing.v1 import AppTest
at = AppTest.from_file('agentic_rag_gpt5.py')
at.run(timeout=30)
print('text_input count:', len(at.text_input))
print('button count:', len(at.button))
print('button label:', at.button[0].label)
print('exception count:', len(at.exception))
"
```

(PowerShell: `$env:PYTHONIOENCODING="utf-8"; uv run --no-project python -c "..."`)

직접 확인한 출력:

```
text_input count: 2
button count: 1
button label: ➕ Add URL
exception count: 0
```

(text_input 2개는 API 키·URL 입력창이고, 버튼 1개는 "Add URL"뿐입니다 — "Get Answer"와 추천 질문 3개 버튼은 `if openai_key:` 안쪽이라 이 시점엔 존재하지 않습니다.)

### Step 3. 지식 베이스 정의 — LanceDB는 로컬 파일, 임베더 차원은 기본값

**목적.** `load_knowledge()`가 만드는 `LanceDb`가 서버가 아니라 로컬 파일이라는 것, 그리고 `OpenAIEmbedder()`에 모델 id를 지정하지 않았을 때 실제 기본값이 무엇인지 확인합니다.

**할 일.**

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:107-121`

```python
    # Initialize knowledge base (cached to avoid reloading)
    @st.cache_resource(show_spinner="📚 Loading knowledge base...")
    def load_knowledge() -> Knowledge:
        """Load and initialize the knowledge base with LanceDB"""
        kb = Knowledge(
            vector_db=LanceDb(
                uri="tmp/lancedb",
                table_name="agentic_rag_docs",
                search_type=SearchType.vector,  # Use vector search
                embedder=OpenAIEmbedder(
                    api_key=openai_key
                ),
            ),
        )
        return kb
```

`OpenAIEmbedder(api_key=openai_key)`는 `id`를 넘기지 않는데, agno 3.3.3 소스(`agno/knowledge/embedder/openai.py`)를 보면 `id: str = "text-embedding-3-small"`이 기본값이고 `__post_init__`이 `dimensions`를 `id`에 따라 1536(또는 `text-embedding-3-large`면 3072)으로 채웁니다 — 이 앱은 어느 쪽도 코드에 적지 않았으므로 소스를 보지 않으면 차원을 알 수 없습니다. `LanceDb(uri="tmp/lancedb", ...)`는 Day 050이 이미 확인한 대로 별도 서버가 아니라 로컬 파일 기반 저장소입니다(같은 사실이므로 되풀이하지 않습니다) — 다만 그 클래스 생성자 자체가 `lancedb.connect(uri=...)`로 즉시 연결하고 테이블이 없으면 그 자리에서 만든다는 것(agno 3.3.3의 `agno/vectordb/lancedb/lance_db.py`, `_init_table`)은 이번에 소스로 새로 확인했습니다. `search_type=SearchType.vector`는 Day 050과 같은 순수 벡터 검색입니다.

**그림.**

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 앱 폴더 안에서(Step 1의 가상환경을 그대로 쓰도록) 더미 키로 실제 생성해 봅니다 — API 키 형식만 맞으면 되고 네트워크 호출은 없습니다. 이 명령은 `tmp/lancedb/`를 실제로 만들지만 `.gitignore:77`의 `lancedb/`에 이미 걸려 있어 커밋될 걱정은 없습니다.

```bash
uv run --no-project python -c "
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb, SearchType
emb = OpenAIEmbedder(api_key='sk-test-dummy')
print('embedder id:', emb.id, '/ dimensions:', emb.dimensions)
vector_db = LanceDb(uri='tmp/lancedb', table_name='agentic_rag_docs', search_type=SearchType.vector, embedder=emb)
print('vector_db.exists():', vector_db.exists())
kb = Knowledge(vector_db=vector_db)
print('Knowledge OK:', type(kb).__name__)
"
```

직접 확인한 출력(발췌 — 앞의 `INFO Creating table: ...` 로그는 생략):

```
embedder id: text-embedding-3-small / dimensions: 1536
vector_db.exists(): True
Knowledge OK: Knowledge
```

### Step 4. GPT-6.2 Sol 에이전트 정의 — 지정하지 않은 필드들

**목적.** `create_agent()`가 `OpenAIResponses`와 지식 베이스를 어떻게 묶는지, 모델 id가 어디서 정해지는지(`OPENAI_MODEL`), 그리고 이 앱이 `id`와 `api_key` 외에는 모델 설정을 건드리지 않는다는 것을 확인합니다.

**할 일.**

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:15-42`

```python
# gpt-5 shuts down on Dec 11, 2026. OpenAI's replacement, gpt-6.2-sol, only calls
# tools through the Responses API, and this agent calls a knowledge search tool,
# so it uses OpenAIResponses. Set OPENAI_MODEL to use another model.
DEFAULT_OPENAI_MODEL = "gpt-6.2-sol"


def get_openai_model_id() -> str:
    """Model id from OPENAI_MODEL, falling back to the default when unset or blank."""
    return os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_OPENAI_MODEL


def create_agent(knowledge: Knowledge, api_key: str, model_id: Optional[str] = None) -> Agent:
    """Create an agent that searches the knowledge base before answering."""
    return Agent(
        model=OpenAIResponses(
            id=model_id or get_openai_model_id(),
            api_key=api_key
        ),
        knowledge=knowledge,
        search_knowledge=True,  # Enable knowledge search
        instructions=[
            "Always search your knowledge before answering the question.",
            "Provide clear, well-structured answers in markdown format.",
            "Use proper markdown formatting with headers, lists, and emphasis where appropriate.",
            "Structure your response with clear sections and bullet points when helpful.",
        ],
        markdown=True,  # Enable markdown formatting
    )
```

이 문서를 처음 쓸 때 이 자리는 `load_agent()` 안의 `OpenAIChat(id="gpt-5", api_key=openai_key)`였고, `load_agent()`(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:123-127`)는 이제 `create_agent(_kb, openai_key)` 한 줄만 부릅니다. 모델 id는 환경변수 `OPENAI_MODEL`이 정하고, 없거나 공백뿐이면 `gpt-6.2-sol`로 돌아갑니다(`.strip() or DEFAULT_OPENAI_MODEL`). 주석대로 gpt-6 계열은 도구를 Responses API로만 부를 수 있어서 이 앱은 Chat Completions 클라이언트(`OpenAIChat`) 대신 `OpenAIResponses`를 씁니다 — 검색이 도구 호출이라 이 선택이 필수입니다. 에이전트 정의가 Streamlit 바깥의 함수로 빠진 덕에 앱 자체 테스트(`rag_tutorials/agentic_rag_gpt5/test_openai_model.py:133-140`)가 화면 없이 `create_agent`를 불러 `OpenAIResponses` 여부·키·`temperature`가 `None`인지를 확인하고, 가짜 `/v1/responses` 엔드포인트로 요청 본문의 `model`이 `gpt-6.2-sol`이고 `temperature`가 없으며 도구 목록에 `search_knowledge_base`가 있는지 검사합니다(`rag_tutorials/agentic_rag_gpt5/test_openai_model.py:186-196`). 앱은 `id`와 `api_key` 외에는 아무것도 넘기지 않으며 `instructions`·`search_knowledge=True`·`markdown=True`는 예전과 같습니다. 예전 `OpenAIChat`에서는 agno 3.0.11 소스(`agno/models/openai/chat.py`)로 `reasoning_effort`·`verbosity`·`max_completion_tokens`가 모두 기본값 `None`이고 클래스 기본 `id`가 이미 `"gpt-5.4-mini"`인 것을 확인했습니다. 지금 쓰는 `OpenAIResponses`(agno 3.3.3의 `agno/models/openai/responses.py`의 48~61행)도 클래스 기본 `id`가 `"gpt-5.4-mini"`이고 `verbosity`·`reasoning_effort`는 `None`이며, `temperature`도 지정하지 않아 `None`입니다(아래 확인). `search_knowledge=True`가 검색 결과를 프롬프트에 강제로 끼워넣는 것이 아니라 모델이 스스로 판단해 호출하는 도구를 등록할 뿐이라는 것은 Day 047이 이미 소스로 확인한 메커니즘이라 여기서는 되풀이하지 않습니다.

**그림.**

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 생성자 단계는 네트워크를 타지 않으므로 더미 키로 확인합니다.

```bash
uv run --no-project python -c "
from agno.models.openai import OpenAIResponses
model = OpenAIResponses(id='gpt-6.2-sol', api_key='sk-test-dummy')
print('id:', model.id)
print('reasoning_effort:', model.reasoning_effort)
print('verbosity:', model.verbosity)
print('temperature:', model.temperature)
print('store:', model.store)
"
```

직접 확인한 출력입니다(agno 3.3.3).

```
id: gpt-6.2-sol
reasoning_effort: None
verbosity: None
temperature: None
store: None
```

예전에는 같은 자리에서 `OpenAIChat(id='gpt-5', ...)`의 `id`·`reasoning_effort`·`verbosity`를 찍었고 `gpt-5`와 `None` 둘이 나왔습니다. 지금은 앱이 모델 설정을 `id`와 `api_key` 둘만 정한다는 것이 `temperature`·`store`까지 `None`인 것으로 한 번 더 드러납니다. 이 값이 실제 요청 본문에서 어떻게 보이는지는 Step 6의 가짜 서버가 받은 요청으로 봅니다.

### Step 5. 지식 소스 적재 — add_content가 또 사라졌고, insert로 고쳐졌다

**목적.** `knowledge.add_content(url=...)`가 agno 3.x에서 어떻게 실패했는지, 그리고 원본이 이를 어떻게 고쳤는지 — 호출부 두 곳(초기 로드 루프·사이드바 동적 추가)이 `add_url_to_knowledge()` 하나로 모였다는 것을 확인합니다.

**할 일.**

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:45-52`

```python
def add_url_to_knowledge(knowledge: Knowledge, url: str, loaded: set) -> bool:
    """Insert a URL into the knowledge base once. Returns True if it was inserted."""
    if url in loaded:
        return False
    # agno 3.x renamed Knowledge.add_content to Knowledge.insert.
    knowledge.insert(url=url)
    loaded.add(url)
    return True
```

`knowledge_urls`는 103행에서 기본값 1개(MCP·A2A 비교 블로그 글)로 초기화되고 `urls_loaded`는 빈 집합(105행)으로 시작하므로, 초기 로드 루프(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:132-134`)는 키가 있는 **모든** 재실행에서 이 함수를 불러 기본 URL의 적재를 시도하고, 이미 `loaded`에 든 URL은 `False`를 돌려주며 건너뜁니다. 이 문서를 쓸 당시의 코드는 같은 자리에서 `knowledge.add_content(url=url)`을 불렀는데, agno 3.0.11의 `Knowledge`에는 그 메서드가 없었습니다 — Day 047·050이 각각 다른 앱에서 이미 확인한 것과 같은 드리프트로, `insert(url=..., ...)`로 이름이 바뀌었습니다. 예외가 `add_content` 줄에서 나면 바로 아래 적재 완료 표시에 이르지 못해 `urls_loaded`가 영영 채워지지 않았고, 다음 재실행에서도 같은 예외가 반복됐습니다. 지금은 `knowledge.insert(url=url)`이 성공해야 `loaded.add(url)`이 실행되므로 적재에 실패한 URL은 "적재됨"으로 표시되지 않고 다음 재실행에서 다시 시도됩니다(앱 테스트 `rag_tutorials/agentic_rag_gpt5/test_openai_model.py:159-167`). 사이드바의 "Add URL" 처리(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:150`)도 같은 함수를 부르므로, 예전처럼 한쪽이 다른 쪽을 가리는 일은 없습니다.

**그림.**

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** 먼저 메서드가 정말 없는지, 실제 클래스로 직접 확인합니다.

```bash
uv run --no-project python -c "
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.lancedb import LanceDb, SearchType
kb = Knowledge(vector_db=LanceDb(uri='tmp/lancedb', table_name='agentic_rag_docs', search_type=SearchType.vector, embedder=OpenAIEmbedder(api_key='sk-test-dummy')))
print('has add_content:', hasattr(kb, 'add_content'))
print('has insert:', hasattr(kb, 'insert'))
"
```

agno 3.3.3에서 직접 확인한 출력입니다(앱 테스트도 `Knowledge`에 `insert`가 실제로 있는지 `monkeypatch.setattr`로 보장합니다):

```
has add_content: False
has insert: True
```

### Step 6. 실행 — 가짜 서버로 키를 넣고 질문까지 가 보니, 이번에는 `bs4`에서 샌다

**목적.** 키가 없을 때와 있을 때 이 앱이 실제로 어디까지 화면을 그리는지, `streamlit run`을 직접 띄우지 않고 Streamlit 공식 테스트 도구 `AppTest`로 파일 그대로 재현해 확인합니다.

**할 일.**

`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:180-205`

```python
    # Run button
    if st.button("🚀 Get Answer", type="primary"):
        if query:
            # Create container for answer
            st.markdown("### 💡 Answer")
            answer_container = st.container()
            answer_placeholder = answer_container.empty()
            
            # Variables to accumulate content
            answer_text = ""
            
            # Stream the agent's response
            with st.spinner("🔍 Searching and generating answer..."):
                for chunk in agent.run(
                    query,
                    stream=True,  # Enable streaming
                ):
                    # Update answer display - show content from streaming chunks
                    if hasattr(chunk, 'content') and chunk.content and isinstance(chunk.content, str):
                        answer_text += chunk.content
                        answer_placeholder.markdown(
                            answer_text, 
                            unsafe_allow_html=True
                        )
        else:
            st.error("Please enter a question")
```

이 블록은 180행부터 시작합니다. 원본이 Step 5의 `insert`로 고치기 전에는 그보다 앞선 `add_content` 줄이 키가 있는 모든 실행을 먼저 멈춰 세워 이 블록에 한 번도 이르지 못했습니다. 지금은 이 지점까지 갑니다. 아래 확인은 `agent.run(query, stream=True)`까지 가짜 서버로 실제로 돌립니다. 진짜 키로는 돌리지 않았으므로 진짜 `gpt-6.2-sol`이 무엇을 답하는지는 확인하지 못했습니다. 진짜 실행이라면 Day 047이 확인한 것과 같은 agno 익명 사용 통계 전송이 뒤따랐을 것이고(Day 047 Step 5), 아래 확인은 `AGNO_TELEMETRY=false`를 걸어 이 전송을 하지 않습니다.

**그림.**

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** 키를 넣은 뒤의 실행은 바깥으로 나갈 길이 둘입니다. 하나는 임베딩·채팅 호출이고, 다른 하나는 `knowledge.insert(url=...)`가 기본 지식 소스(진짜 블로그)를 내려받는 것입니다. 그래서 먼저 가드를 세우고, 모델 주소(`OPENAI_BASE_URL`)와 지식 소스 URL을 이 PC의 가짜 서버로 돌립니다. 이 단계의 명령은 bash 전용입니다(PowerShell 판은 싣지 않았습니다). 진짜 키는 쓰지 않고 `sk-lab-not-a-real-key`라는 가짜 값을 씁니다.

먼저 실습 폴더입니다. 저장소를 클론한 폴더에서 시작하고, `LAB`은 저장소 밖의 새 폴더로 자기 절대 경로로 바꿉니다. 블록은 `LAB`이 비었거나 자리 표시 값 그대로이거나 절대 경로가 아니거나 `.claude`·`.agents` 같은 에이전트 설정 폴더(또는 `CLAUDE_CONFIG_DIR`) 아래이면 폴더를 하나도 만들지 않고 멈추고, `LAB`을 지워 뒤의 `"${LAB:?}/…"` 줄이 모두 그 자리에서 멈추게 합니다(대소문자는 가리지 않습니다). 환경 파일은 HOME·USERPROFILE·TEMP를 이 폴더로 돌리고, 프록시 변수를 지우고 `NO_PROXY`를 루프백으로 두고, agno와 Streamlit의 사용 통계를 끕니다.

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d068-lab          # 저장소 밖의 새 폴더(자기 절대 경로로 바꾼다)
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
[ "$_ok" = 1 ] && mkdir -p "$LAB/home" "$LAB/tmp" "$LAB/rec" && cat > "$LAB/env.sh" <<'EOF'
# Day 068 작업 셸의 환경. 이 단계의 모든 명령은 이 파일을 불러온 셸에서 돌린다.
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
export AGNO_TELEMETRY=false STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 PYTHONIOENCODING=utf-8
export LABW=$(cygpath -m "$_lab" 2>/dev/null || printf '%s' "$_lab")   # 파이썬에 넘기는 Windows 꼴 경로
if [ -x "$LAB/venv/Scripts/python.exe" ]; then export VPY="$LAB/venv/Scripts/python.exe"; else export VPY="$LAB/venv/bin/python"; fi
export APPDIR="$LABW/app" FAKE_PORT=47901
# 앱은 모델·임베딩 주소를 따로 정하지 않으므로 OpenAI SDK가 읽는 OPENAI_BASE_URL로 가짜 서버를 가리킨다. 키는 가짜 값이다.
export OPENAI_BASE_URL="http://127.0.0.1:$FAKE_PORT/v1" OPENAI_API_KEY=sk-lab-not-a-real-key
EOF
[ "$_ok" = 1 ] && source "$LAB/env.sh" && cd "$LAB"
```

앱 폴더를 사본으로 가져오고 요구 파일 그대로 설치합니다. 원본 폴더에는 아무것도 쓰지 않고 저장소 루트의 `.venv`도 쓰지 않습니다.

```bash
[ -e "${LAB:?}/app" ] || cp -r "${REPO:?}/rag_tutorials/agentic_rag_gpt5" "${LAB:?}/app"
uv venv --python 3.12 "${LAB:?}/venv" && source "${LAB:?}/env.sh"
uv pip install --python "${VPY:?}" -r "${LAB:?}/app/requirements.txt"
```

파일 셋을 씁니다. `lab_guard.py`는 앱 프로세스 안에서 루프백 밖 연결과 이름 조회, 그리고 포트 11434(Ollama의 기본 포트)로의 연결을 막고, `check()`가 가드가 정말 설치됐는지, `OPENAI_BASE_URL`이 루프백인지, `NO_PROXY`가 루프백을 포함하는지를 확인한 뒤 예약 주소 `192.0.2.1`로 `socket.create_connection`을 실제로 시도하고 `example.com`을 이름 조회 가드에 넣어 둘 다 가드의 거부(`GuardError`)로 끝나는지 봅니다. `fake_openai.py`는 `127.0.0.1`의 `FAKE_PORT`에서만 듣고 세 가지를 합니다. `GET /page`는 "이 글은 고정 자리 표시"라고 밝힌 짧은 HTML을 주고(지식 소스 대역), `POST /v1/embeddings`는 낱말을 해시해 만든 1536차원 벡터를 돌려주고(뜻은 알지 못합니다), `POST /v1/responses`는 첫 요청에는 `search_knowledge_base` 호출을, 도구 결과가 실려 오면 그 결과의 앞머리를 인용한 한 줄을 SSE 스트림으로 돌려줍니다. 이벤트 꼴은 agno 3.3.3의 `OpenAIResponses._parse_provider_response_delta`가 읽는 것(`response.created`, `response.output_item.added`, `response.function_call_arguments.delta`, `response.output_item.done`, `response.output_text.delta`, `response.completed`)과 앱 자체 테스트(`rag_tutorials/agentic_rag_gpt5/test_openai_model.py:30-81`)가 쓰는 꼴에 맞췄습니다. 받은 요청의 요점은 `rec/requests.jsonl`에 한 줄씩 남깁니다. `step6.py`는 가드를 먼저 세운 뒤 `AppTest`로 앱 파일을 그대로 돌리되, 박힌 기본 URL 대신 가짜 페이지 주소를 `st.session_state.knowledge_urls`에 미리 넣습니다.

```bash
cat > "${LAB:?}/lab_guard.py" <<'EOF'
# 이 문서 전용 가드. 루프백 밖 연결과 이름 조회를 막는다. 파이썬 프로세스 안에서 가장 먼저 install()을 부른다.
import asyncio
import os
import socket


class GuardError(OSError):
    pass


_orig = {}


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


def install():
    if socket.socket.connect is guarded_connect:
        return
    _orig["connect"] = socket.socket.connect
    _orig["lookup"] = socket.getaddrinfo
    _orig["create"] = asyncio.BaseEventLoop.create_connection
    socket.socket.connect = guarded_connect
    socket.getaddrinfo = guarded_lookup
    asyncio.BaseEventLoop.create_connection = guarded_create_connection


def check():
    ok = (socket.socket.connect is guarded_connect and socket.getaddrinfo is guarded_lookup
          and asyncio.BaseEventLoop.create_connection is guarded_create_connection)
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
    print("guard ok: 192.0.2.1과 example.com이 막혔다")
EOF
cat > "${LAB:?}/fake_openai.py" <<'EOF'
# 가짜 OpenAI + 가짜 웹 페이지 서버. 127.0.0.1의 지정 포트에서만 듣는다. 진짜 OpenAI도, 진짜 블로그도 아니다.
#   GET  /page            -> 고정 자리 표시 글 (지식 소스 대역)
#   POST /v1/embeddings   -> 낱말을 해시해 만든 1536차원 벡터 (뜻을 알지 못한다)
#   POST /v1/responses    -> 첫 요청에는 search_knowledge_base 호출, 도구 결과가 오면 글 한 줄 (stream이면 SSE)
import base64
import hashlib
import json
import math
import os
import re
import struct
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ["FAKE_PORT"])
REC = os.path.join(os.environ["LABW"], "rec", "requests.jsonl")
PAGE = """<html><head><title>MCP vs A2A (fixed placeholder)</title></head><body>
<h1>MCP vs A2A</h1>
<p>This page is a fixed placeholder served by the lab's fake server, not the real blog post.</p>
<p>MCP connects an agent to tools and data. A2A lets agents talk to other agents.</p>
<p>The two protocols are complementary: an agent can use MCP for tools and A2A for teamwork.</p>
</body></html>"""


def vec(text, dim=1536):
    v = [0.0] * dim
    for w in re.findall(r"[a-z0-9]+", str(text).lower()):
        v[int(hashlib.md5(w.encode()).hexdigest(), 16) % dim] += 1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def sse(events):
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def resp_obj(n, model, status, output):
    return {"id": f"resp_{n}", "object": "response", "created_at": 0, "status": status, "model": model, "output": output,
            "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
            "usage": {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2,
                      "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}} if status == "completed" else None}


def call_item(args, done):
    item = {"type": "function_call", "id": "fc_1", "call_id": "call_1", "name": "search_knowledge_base", "arguments": "", "status": "in_progress"}
    return dict(item, arguments=json.dumps(args), status="completed") if done else item


def message_item(text):
    return {"type": "message", "id": "msg_1", "status": "completed", "role": "assistant",
            "content": [{"type": "output_text", "text": text, "annotations": []}]}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, ctype, data):
        self.send_response(code)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/page":
            return self.send(200, "text/html; charset=utf-8", PAGE.encode())
        self.send(404, "text/plain", b"not found")

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        rec = {"path": self.path, "model": body.get("model")}
        if self.path == "/v1/embeddings":
            inputs = body["input"] if isinstance(body["input"], list) else [body["input"]]
            dim = body.get("dimensions") or 1536
            data = []
            for i, t in enumerate(inputs):
                e = vec(t, dim)
                if body.get("encoding_format") == "base64":
                    e = base64.b64encode(struct.pack(f"<{len(e)}f", *e)).decode()
                data.append({"object": "embedding", "index": i, "embedding": e})
            rec.update(inputs=len(inputs), encoding_format=body.get("encoding_format"))
            out = {"object": "list", "data": data, "model": body.get("model"), "usage": {"prompt_tokens": 1, "total_tokens": 1}}
            self.send(200, "application/json", json.dumps(out).encode())
        elif self.path == "/v1/responses":
            items = body.get("input") or []
            items = [{"role": "user", "content": items}] if isinstance(items, str) else items
            outputs = [i for i in items if i.get("type") == "function_call_output"]
            tools = [t.get("name") for t in body.get("tools", [])]
            user = next((i["content"] for i in reversed(items) if i.get("role") == "user"), "")
            rec.update(stream=body.get("stream"), tools=tools, input_types=[i.get("type") or i.get("role") for i in items],
                       has_temperature="temperature" in body, reasoning=body.get("reasoning"))
            if outputs:
                found = " ".join(str(outputs[-1].get("output", "")).split())
                text = "[fake answer] search result began: " + found[:70]
                chunks = [text[:20], text[20:]]
                events = [{"type": "response.created", "sequence_number": 0, "response": resp_obj(1, body["model"], "in_progress", [])}]
                for k, c in enumerate(chunks, 1):
                    events.append({"type": "response.output_text.delta", "sequence_number": k, "item_id": "msg_1", "output_index": 0,
                                   "content_index": 0, "delta": c, "logprobs": []})
                events.append({"type": "response.completed", "sequence_number": 9, "response": resp_obj(1, body["model"], "completed", [message_item(text)])})
                final = resp_obj(1, body["model"], "completed", [message_item(text)])
            else:
                args = {"query": str(user)[:60]}
                events = [
                    {"type": "response.created", "sequence_number": 0, "response": resp_obj(1, body["model"], "in_progress", [])},
                    {"type": "response.output_item.added", "sequence_number": 1, "output_index": 0, "item": call_item(args, False)},
                    {"type": "response.function_call_arguments.delta", "sequence_number": 2, "output_index": 0, "item_id": "fc_1", "delta": json.dumps(args)},
                    {"type": "response.output_item.done", "sequence_number": 3, "output_index": 0, "item": call_item(args, True)},
                    {"type": "response.completed", "sequence_number": 4, "response": resp_obj(1, body["model"], "completed", [call_item(args, True)])},
                ]
                final = resp_obj(1, body["model"], "completed", [call_item(args, True)])
            if body.get("stream"):
                self.send(200, "text/event-stream", sse(events))
            else:
                self.send(200, "application/json", json.dumps(final).encode())
        else:
            rec["note"] = "unexpected path"
            self.send(404, "application/json", json.dumps({"error": {"message": "unexpected endpoint", "type": "invalid_request_error"}}).encode())
        with open(REC, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


print(f"가짜 서버: http://127.0.0.1:{PORT}", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
EOF
cat > "${LAB:?}/step6.py" <<'EOF'
# step6.py - 키 없이 한 번, 키를 넣고 한 번, 질문까지 한 번. 가드를 먼저 세우고 AppTest로 앱 파일을 그대로 돌린다.
import os
import sys

sys.path.insert(0, os.environ["LABW"])
import lab_guard

lab_guard.install()
lab_guard.check()

from streamlit.testing.v1 import AppTest

os.environ.pop("OPENAI_API_KEY", None)          # 사이드바 키 칸의 기본값이 비도록
page = f"http://127.0.0.1:{os.environ['FAKE_PORT']}/page"

appdir = os.environ["APPDIR"]
os.chdir(appdir)                                 # tmp/lancedb가 사본 폴더 안에 생기도록
at = AppTest.from_file(os.path.join(appdir, "agentic_rag_gpt5.py"), default_timeout=60)
at.session_state["knowledge_urls"] = [page]      # 박힌 기본 URL(진짜 블로그) 대신 가짜 페이지
at.run()
print("no key -> exceptions:", len(at.exception))
print("no key -> info shown:", at.info[0].value[:20])
at.text_input[0].set_value("sk-lab-not-a-real-key")
at.run()
print("with key -> exceptions:", len(at.exception), [e.value for e in at.exception])
print("with key -> urls_loaded:", sorted(at.session_state["urls_loaded"]))
print("with key -> sidebar:", [m.value for m in at.sidebar.markdown][-2:])
get = next(b for b in at.button if "Get Answer" in b.label)
get.click()
at.run()
print("answer -> exceptions:", len(at.exception))
print("answer ->", next((m.value for m in at.markdown if "fake answer" in m.value), None))
EOF
```

서버를 한 터미널에서 띄웁니다. 끝나면 Ctrl+C로 끕니다.

```bash
source "${LAB:?}/env.sh" && "$VPY" "$LABW/fake_openai.py"
```

원래 터미널에서 앱을 돌립니다. agno의 로그는 표준 출력으로 나와 `print` 줄 사이에 끼고, Streamlit의 경고와 LanceDB의 로그는 표준 오류라 `err.txt`로 모읍니다. 마지막 줄은 서버가 받은 요청의 요점입니다.

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}"
rm -rf "${LAB:?}/app/tmp" "${LAB:?}/rec/requests.jsonl"
"$VPY" "${LAB:?}/step6.py" 2>"${LAB:?}/err.txt"; echo "exit=$?"
cat "${LAB:?}/rec/requests.jsonl"
```

직접 확인한 출력입니다(agno 3.3.3, streamlit 1.68.0. 답 줄은 서버가 도구 결과의 앞 70자만 인용한 것입니다).

```
guard ok: 192.0.2.1과 example.com이 막혔다
no key -> exceptions: 0
no key -> info shown: **Welcome! To use th
INFO    Creating table: agentic_rag_docs
INFO    Adding content from URL http://127.0.0.1:47901/page
WARNING Cannot create website reader: The `bs4` package is not installed. Please install it via `pip install beautifulsoup4`.
with key -> exceptions: 0 []
with key -> urls_loaded: ['http://127.0.0.1:47901/page']
with key -> sidebar: ['1. http://127.0.0.1:47901/page']
INFO    Found 0 documents
answer -> exceptions: 0
answer -> [fake answer] search result began: No documents found
exit=0
{"path": "/v1/responses", "model": "gpt-6.2-sol", "stream": true, "tools": ["search_knowledge_base"], "input_types": ["developer", "user"], "has_temperature": false, "reasoning": {}}
{"path": "/v1/embeddings", "model": "text-embedding-3-small", "inputs": 1, "encoding_format": "float"}
{"path": "/v1/responses", "model": "gpt-6.2-sol", "stream": true, "tools": ["search_knowledge_base"], "input_types": ["function_call_output"], "has_temperature": false, "reasoning": {}}
```

예전과 달라진 점이 셋입니다. 첫째, 키를 넣어도 예외가 없습니다(`with key -> exceptions: 0`). `add_content`의 `AttributeError`는 사라졌고 URL은 `urls_loaded`에 들어갔으며 사이드바에 "Current Knowledge Sources"가 그려집니다. 둘째, 그런데 지식 베이스는 비었습니다. agno가 웹 페이지 읽기 객체를 만들다 `bs4` 패키지가 없다는 경고 한 줄을 남기고(`agno/knowledge/reader/website_reader.py`의 24~26행, 소스로 확인) `Found 0 documents`로 끝냅니다. 그래도 `insert`는 예외를 올리지 않으므로 앱의 `add_url_to_knowledge()`는 `loaded.add(url)`까지 가서 "적재됨"으로 표시합니다. 그 결과 검색 도구의 결과는 `No documents found`이고, 서버가 만든 답은 그 문구를 인용합니다. 임베딩 요청도 질문 하나뿐입니다. 적재할 청크가 없어서 페이지 쪽 임베딩이 없습니다. 셋째, 요청 꼴이 바뀌었습니다. 채팅은 `/v1/chat/completions`가 아니라 `/v1/responses`로 가고(`stream: true`), 도구 이름은 `search_knowledge_base`이며, 첫 요청의 입력은 `developer`·`user` 두 항목이고 둘째 요청은 도구 결과(`function_call_output`)를 싣습니다. `temperature`는 본문에 없습니다(`has_temperature: false`). 앱 자체 테스트가 가짜 전송으로 검사하는 것과 같은 꼴을 이 PC의 서버로도 확인한 것입니다.

원인을 고쳐 봅니다. `agno[website]` extra(agno 3.3.3의 메타데이터에서 `beautifulsoup4`를 요구하는 것을 확인)나 `beautifulsoup4`를 직접 설치하면 됩니다. 요구 파일을 고치지 않은 채 같은 환경에 한 줄만 더해 같은 실행을 다시 합니다.

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}"
uv pip install --python "${VPY:?}" beautifulsoup4
rm -rf "${LAB:?}/app/tmp" "${LAB:?}/rec/requests.jsonl"
"$VPY" "${LAB:?}/step6.py" 2>"${LAB:?}/err.txt"; echo "exit=$?"
cat "${LAB:?}/rec/requests.jsonl"
```

직접 확인한 출력입니다(설치 출력은 줄였습니다. 답 줄이 도구 결과의 앞머리를 인용하는 것은 같고, 인용 내용이 `No documents found`에서 페이지 청크로 바뀝니다).

```
 + beautifulsoup4==4.15.0
 + soupsieve==4.1.4
guard ok: 192.0.2.1과 example.com이 막혔다
no key -> exceptions: 0
no key -> info shown: **Welcome! To use th
INFO    Creating table: agentic_rag_docs
INFO    Adding content from URL http://127.0.0.1:47901/page
with key -> exceptions: 0 []
with key -> urls_loaded: ['http://127.0.0.1:47901/page']
with key -> sidebar: ['1. http://127.0.0.1:47901/page']
INFO    Found 1 documents
answer -> exceptions: 0
answer -> [fake answer] search result began: [ { "meta_data": { "url": "http://127.0.0.1:47901/page", "chunk": 1, "
exit=0
{"path": "/v1/embeddings", "model": "text-embedding-3-small", "inputs": 1, "encoding_format": "float"}
{"path": "/v1/responses", "model": "gpt-6.2-sol", "stream": true, "tools": ["search_knowledge_base"], "input_types": ["developer", "user"], "has_temperature": false, "reasoning": {}}
{"path": "/v1/embeddings", "model": "text-embedding-3-small", "inputs": 1, "encoding_format": "float"}
{"path": "/v1/responses", "model": "gpt-6.2-sol", "stream": true, "tools": ["search_knowledge_base"], "input_types": ["function_call_output"], "has_temperature": false, "reasoning": {}}
```

이번에는 `Found 1 documents`이고 임베딩 요청이 둘입니다(적재한 청크 하나, 질문 하나). 검색 도구의 결과가 페이지 청크의 메타데이터(`meta_data`, `url`, `chunk`)로 시작해서 서버가 그것을 인용합니다. 이것이 이 앱이 의도한 흐름의 앞뒤 끝입니다. 키 입력, URL 적재(임베딩), 질문, 모델의 도구 호출, 벡터 검색, 도구 결과를 실은 둘째 요청, 스트리밍 답입니다. 바깥에 닿은 것은 없습니다. 가드가 있었고 서버가 받은 요청이 위 넷뿐입니다.

확인이 끝나면 서버 터미널에서 Ctrl+C로 끕니다. 실습 폴더는 지워도 되고 두어도 됩니다.

(브라우저로 띄우는 `streamlit run` 확인은 싣지 않았습니다. 가드는 `step6.py`가 파이썬 프로세스 안에서만 세우므로 `streamlit run`에는 걸리지 않고, 키를 넣는 순간 박힌 기본 URL(진짜 블로그)을 내려받는 요청이 그대로 나가기 때문입니다. `--server.headless true`를 쓰면서 `--server.address`를 생략하면 Streamlit이 외부 IP를 알아내려고 `checkip.amazonaws.com`에 요청을 보낸다는 것도 이전에 소스로 확인했습니다(Streamlit 1.64.0). 이 문서는 브라우저로는 확인하지 않았습니다.)


## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

이 시퀀스는 코드가 의도한 전체 흐름입니다. 사용자가 질문을 입력하고 "Get Answer"를 누르면 `agent.run(query, stream=True)`가 호출됩니다. Agent는 먼저 도구 스키마를 포함해 `gpt-6.2-sol`에 Responses API로 1차 요청을 보내고, 모델이 검색이 필요하다고 판단하면 도구 호출로 응답합니다. 이 지점에서 Agent는 질문 텍스트를 임베딩 모델에 보내 1536차원 벡터를 받고, 그 벡터로 LanceDB의 `agentic_rag_docs` 테이블을 검색해 관련 청크 텍스트를 돌려받습니다. 이 텍스트가 2차 요청에 담겨 `gpt-6.2-sol`로 다시 전달되면 모델이 답변을 스트리밍으로 생성하고, Streamlit은 도착하는 `chunk.content` 조각마다 같은 자리에 이어붙여 표시합니다. 이 전체 흐름은 진짜 키로는 실행하지 못했지만, 같은 흐름을 Step 6에서 이 PC의 가짜 서버로 끝까지 돌렸습니다. 서버가 받은 요청은 (적재 시 임베딩 한 번), 질문 임베딩 한 번, `/v1/responses` 두 번(첫 요청은 `developer`·`user` 입력, 둘째는 도구 결과 `function_call_output`)이었습니다. 도구 호출 두 번의 왕복은 앱 자체 테스트(`rag_tutorials/agentic_rag_gpt5/test_openai_model.py:170-200`)도 가짜 `/v1/responses` 전송으로 재현합니다. 가짜 서버의 임베딩은 낱말을 해시한 값이라 "관련 청크를 찾는다"는 의미 검색 품질은 이 확인이 보증하지 않습니다.

## 실행 체크리스트

- [ ] `uv venv && uv pip install -r requirements.txt`만으로(추가 설치 없이) 6개 import가 모두 성공한다는 것을 확인했다
- [ ] `AppTest`로 키 없이 실행하면 위젯은 text_input 2개·button 1개뿐이고, 사이드바의 적재 URL 목록과 질문 입력·답변 영역은 `if openai_key:` 뒤에 있다는 것을 확인했다
- [ ] `OpenAIEmbedder()`의 기본 모델이 `text-embedding-3-small`(1536차원)이며 코드에는 이 값이 적혀 있지 않다는 것을 소스와 직접 실행으로 확인했다
- [ ] `LanceDb(uri="tmp/lancedb")`가 별도 서버가 아니라 로컬 파일 기반 저장소라는 것을 Day 050에 이어 확인했다
- [ ] 모델 id가 `OPENAI_MODEL`(없거나 공백이면 `gpt-6.2-sol`)에서 오고 `OpenAIResponses`로 만들어지며, 앱은 `id`와 `api_key` 외에는 지정하지 않는다는 것을 소스로 확인했다
- [ ] `knowledge.add_content(url=...)`가 agno 3.x에서 `AttributeError`로 실패하고 `insert`로 이름이 바뀌었으며, 원본이 `add_url_to_knowledge()`로 고쳤다는 것을 확인했다
- [ ] 실습 폴더 점검이 자리 표시 값을 거부하고 가드가 `192.0.2.1`·`example.com`을 막는 것을 확인한 뒤, 가짜 서버로 키 입력부터 질문 답까지 갔고 서버가 받은 요청이 `/v1/embeddings`와 `/v1/responses`뿐이라는 것을 확인했다
- [ ] `beautifulsoup4`가 없으면 `insert(url=...)`가 `Found 0 documents`로 끝나고 앱은 URL을 "적재됨"으로 표시하며 검색 결과가 `No documents found`라는 것, 설치하면 `Found 1 documents`가 된다는 것을 확인했다
- [ ] (고치기 전 코드에서) `AppTest`로 실제 앱 파일을 실행해, 키를 넣는 순간 항상 `add_content` 줄에서 멈춰 질문 UI에 이르지 못한다는 것을 직접 확인했다
- [ ] 앱 자체 README의 남은 오류 3가지(`UrlKnowledge`, 기본 지식 URL, 추천 질문 문구)를 실제 코드와 대조해 확인했다("GPT-5-nano" 오류는 원본이 고쳤다)

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| API 키를 넣는 순간 `AttributeError: 'Knowledge' object has no attribute 'add_content'`로 화면이 멈춤(질문 입력창이 보이지 않음) | agno 3.x에서 `Knowledge.add_content`가 `insert`로 이름이 바뀜(Day 047·050과 같은 원인, `url=` 인자는 그대로). 원본이 PR #1497에서 `add_url_to_knowledge()`가 `knowledge.insert(url=url)`을 부르도록 고쳤으므로 최신 코드에서는 나지 않음 | 최신 코드와 `agno>=3.1.2`를 쓰는지 확인한다. 이 문서를 쓸 당시의 코드를 쓰고 있다면 `add_content(...)` 두 곳을 `insert(...)`로 바꿔 호출 |
| 사이드바에서 새 URL을 추가해도 반영되지 않음 | 추가 처리(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:144-153`)도 같은 `add_url_to_knowledge()`를 부름. 예전에는 `add_content` 호출이라 같은 이유로 실패했고, 초기 로드 루프가 먼저 막아 그 줄에 도달조차 하지 않았음 | 최신 코드로 올린다. URL 적재가 실패하면 그 URL은 `urls_loaded`에 들어가지 않아 다음 재실행에서 다시 시도된다 |
| 키를 넣어도 답이 지식 없이 나오고(검색 도구 결과가 `No documents found`) 로그에 `Cannot create website reader: The bs4 package is not installed`가 한 줄 | 웹 페이지를 읽는 agno의 `WebsiteReader`가 `beautifulsoup4`를 요구하는데 `requirements.txt`에 없음. `insert`는 예외를 올리지 않아 앱은 URL을 적재된 것으로 표시함(Step 6, 직접 확인) | `uv pip install beautifulsoup4`(또는 `agno[website]`). 이미 적재됨으로 표시된 URL은 같은 세션에서는 다시 시도되지 않으므로 앱을 다시 띄운다. 이 문서는 `tmp`를 지우고 다시 돌렸고, 지우지 않았을 때의 동작은 확인하지 못했다 |
| 앱 자체 README(`rag_tutorials/agentic_rag_gpt5/README.md:73`)가 `UrlKnowledge`라는 클래스를 언급 | 실제 코드(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:6`)는 `Knowledge`를 쓰고, `UrlKnowledge`는 이 파일 어디에도 없음(앱 자체 README 오류) | 코드 기준으로 `Knowledge`가 맞다 |
| (이 문서를 쓸 당시) 앱 자체 README가 모델을 "GPT-5-nano"라 불렀음 | 당시 코드는 `id="gpt-5"`였음. 원본이 PR #1497에서 README를 `OpenAIResponses`·`gpt-6.2-sol`로 고쳐(`rag_tutorials/agentic_rag_gpt5/README.md:76`) 지금은 코드(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:29-32`)와 맞음 | 코드 기준으로 `OPENAI_MODEL`, 없으면 `gpt-6.2-sol`이 맞다 |
| 앱 자체 README(`rag_tutorials/agentic_rag_gpt5/README.md:103`)가 기본 지식을 "Agno documentation"이라 함 | 실제 기본 URL(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:103`)은 MCP·A2A를 비교하는 theunwindai 블로그 글이지 Agno 문서가 아님(앱 자체 README 오류) | 코드(103행)가 맞다 |
| 앱 자체 README(`rag_tutorials/agentic_rag_gpt5/README.md:64-66`)의 추천 질문이 코드 버튼과 다름("What is Agno?" 등) | 실제 버튼(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:163-170`)은 "What is MCP?"·"MCP vs A2A"·"Agent Communication"(앱 자체 README 오류) | 코드(163~170행)가 맞다 |

## 더 해보기

- 실제 OpenAI 키로 `add_url_to_knowledge`(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:45-52`)가 기본 URL 하나를 정말 적재하는지, 이후 질문에 검색 도구가 호출되는지 실험해보기(과금 발생 유의)
- `OpenAIResponses(id=..., ...)`(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:29-32`)에 `reasoning_effort`나 `verbosity` 같은 필드를 추가해보고(agno 소스로 필드 이름과 값 범위 확인 필요), 응답 속도·길이가 어떻게 달라지는지 비교해보기
- `OPENAI_MODEL`에 다른 모델 id(예: 앱 테스트가 쓰는 `gpt-6.1-terra`)를 넣어 기본값 `gpt-6.2-sol`과 답변을 비교해보기(`rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:21-23`)
- `rag_tutorials/agentic_rag_gpt5/agentic_rag_gpt5.py:103`의 기본 URL을 다른 페이지로 바꾸고, 실제로 몇 개의 청크로 쪼개지는지 확인해보기

## 다음 날 예고

[Day 069 · 🧠 Math Tutor Agent – Agentic RAG with Feedback Loop](../day069-agentic-rag-math-agent/README.md) — JEE 수준 수학 문제를 벡터 검색과 웹 검색(Tavily) 중 하나로 라우팅하고, 입출력 가드레일과 사람 피드백 기록까지 갖춘 agentic RAG를 다룹니다.
