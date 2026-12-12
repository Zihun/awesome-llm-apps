# Day 073 · 📝 LLM App with Personalized Memory

> 볼륨 6 💾 LLM Apps with Memory · 난이도 ★★☆ · 예상 소요 75분(Day 072와의 버전 차이, 두 겹의 실제 크래시, 그리고 검증용 재현 명령이 많아 다른 날보다 읽고 손으로 돌려볼 것이 많습니다) · API 비용 대략 $0.1 이하(이 문서는 대부분 로컬로 재현해 실제 호출은 거의 없음) · 원본 앱: `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory`

## 오늘 만들 것

Day 071의 `llama3_stateful_chat`이 세션 하나짜리 파이썬 리스트로 "기억"을 흉내 냈다면, 바로 앞 Day 072는 같은 mem0+Qdrant 조합으로 세션을 넘는 기억을 만들려다 `Memory.from_config` 단계부터 막혔습니다(Day 072 "오늘 만들 것" 문단에서 직접 확인한 사실). 오늘 앱(`llm_app_memory.py`, 76줄)도 mem0+Qdrant를 쓰지만 `requirements.txt`가 `mem0ai==0.1.29`로 버전을 고정합니다 — 버전 고정이 없어 오늘 기준 2.2.1이 깔리는 Day 072의 mem0ai는 `memory.search(..., user_id=...)`를 `ValueError`로 거부하지만(Day 072가 직접 확인한 사실), 옛 버전인 0.1.29의 `search()`는 `user_id`를 최상위 인자로 그대로 받습니다(패키지 내부 `mem0/memory/main.py` 379행, 직접 확인) — 그래서 37행의 `memory.search(query=prompt, user_id=user_id)`는 Day 072가 겪은 거부 없이 그대로 통과합니다. 사용자가 화면에 자기 이름(`user_id`)과 질문을 입력하면, 앱은 그 사용자의 과거 메모리를 벡터 검색으로 찾아 GPT-4o의 프롬프트에 끼워 넣고, 답변을 다시 메모리에 저장합니다 — 같은 사람이 다음에 관련된 질문을 하면 이전 대화의 맥락이 자동으로 딸려 옵니다. 코드 자체는 짧지만(mem0 설정 14줄, 검색·응답·저장 20여 줄, 메모리 보기 10여 줄) `mem0ai`라는 프레임워크 하나가 임베딩·사실 추출·벡터 검색·컬렉션 관리를 전부 대신 해 주기 때문입니다.

이 문서를 쓰며 오늘(2026-09-28) `uv pip install -r requirements.txt`로 설치했을 때 **streamlit 1.64.0**, **openai 1.109.1**, **mem0ai 0.1.29**가 그대로 받아졌고 파일도 문제없이 컴파일됩니다(직접 확인, Step 1). 하지만 `requirements.txt`가 버전을 고정한 것은 `mem0ai`뿐이고, mem0ai가 느슨하게 허용하는 범위(`qdrant-client>=1.9.1,<2.0.0`) 안에서 오늘 설치되는 최신판(1.19.1)에는 mem0 0.1.29가 부르는 `QdrantClient.search()`가 없습니다 — `query_points()`로 이름이 바뀌었습니다(직접 확인, Step 5). 그 결과 Qdrant를 Docker로 제대로 띄우고 진짜 OpenAI 키를 넣어도, "Chat with LLM"을 누르는 순간 앱은 `AttributeError`로 죽습니다. 이 문서를 처음 쓸 때는 우회해서 검색까지 성공시켜도 코드가 읽는 키(`text`)가 mem0가 실제로 돌려주는 키(`memory`)와 달라 `KeyError`가 났고, 본문의 "View My Memory" 버튼은 mem0의 기본 반환 형식이 리스트라는 것과 앱의 dict 가정이 어긋나 메모리가 있어도 항상 "기록 없음"만 보여줬습니다(당시 직접 재현, Step 5·7). 원본이 PR #1483에서 이 두 가지를 고쳤습니다 — config에 `"version": "v1.1"`을 넣어 `search()`·`get_all()`이 `{"results": [...]}`를 돌려주게 하고, 검색 결과는 `relevant_memories["results"]`의 `mem['memory']`로 읽습니다. 그래서 지금 남은 막힘은 `qdrant-client` 버전 문제(`AttributeError`) 하나입니다. 여기에 더해 `import mem0` 한 줄만으로 홈 디렉터리에 `.mem0/` 폴더가 생기는 부작용도 있습니다(직접 확인, Step 1). 완성 화면은 제목·API 키 입력창·사용자명/질문 입력창·"Chat with LLM" 버튼, 그리고 본문의 "View My Memory" 버튼(결과 없음 안내만 사이드바에 뜹니다)으로 이루어진 단순한 페이지입니다. 아래는 완성된 아키텍처입니다.

![완성 아키텍처](diagrams/overview.svg)

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| OpenAI API 키 | 화면에서 입력한 키 하나를 앱의 `gpt-4o` 채팅과 mem0 내부의 `gpt-4o-mini`(사실 추출)·`text-embedding-3-small`(임베딩)이 함께 씀 | https://platform.openai.com/api-keys 에서 발급, 화면의 "Enter OpenAI API Key" 입력창에 붙여넣기 |
| Qdrant | mem0가 사용자별로 뽑아낸 "메모리"를 저장하는 벡터 저장소, `localhost:6333`에 떠 있어야 함(원본 앱 README) | Docker로 `docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant` — 이 문서는 Docker를 띄우지 않고 `qdrant-client`의 `:memory:` 모드로 벡터 저장소 계층만 재현 |
| MEM0_DIR·MEM0_TELEMETRY 환경변수 (선택) | `import mem0`가 홈 디렉터리에 `.mem0/`를 만들고 PostHog로 익명 통계를 보내는 것을 막고 싶을 때 | Step 1에서 함께 설명 |
| uv | 가상환경 생성과 패키지 설치 | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 참고 |

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 사용자 (브라우저) | API 키·사용자명·질문 입력, 답변·메모리 목록 확인 | 코드 없음 (외부 UI) |
| Streamlit UI | 제목·입력창·버튼(본문의 "View My Memory" 포함)·사이드바 안내 렌더링 | `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:6-10`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:31-35`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:66-68` |
| OpenAI 클라이언트 | `gpt-4o`로 채팅 완성 요청 | `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:14`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:48-54` |
| mem0 Memory 계층 | 대화에서 사실을 뽑아 임베딩하고 사용자별로 검색·저장하는 오케스트레이션(mem0ai 0.1.29, 패키지 소스로 확인) | `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:17-29`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:37`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:63`, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:69` |
| OpenAI API (외부) | `gpt-4o` 채팅 완성 + mem0 내부 `gpt-4o-mini` 사실 추출 + `text-embedding-3-small` 임베딩 | 코드 없음 (외부 서비스) |
| Qdrant 벡터 저장소 (외부, Docker) | 사용자별 메모리 벡터를 `llm_app_memory` 컬렉션에 저장 | 코드 없음 (외부 프로세스, `localhost:6333`) |

## 단계별 진행

### Step 1. 환경 만들기 — mem0ai가 끌고 오는 것 확인

**목적.** 격리된 가상환경에 `streamlit`·`openai`·`mem0ai`를 설치하고, 파일이 그대로 컴파일되는지, `mem0ai==0.1.29`가 오늘 기준으로 어떤 `qdrant-client`를 끌고 오는지 확인합니다.

**할 일.**

```bash
cd advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory
uv venv
uv pip install -r requirements.txt
```

(pip 대안: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`. Windows PowerShell은 활성화만 `.venv\Scripts\Activate.ps1`로 바꿉니다.) 이 저장소는 루트에 `pyproject.toml`이 있어 `uv run`이 방금 만든 환경 대신 루트 `.venv`를 쓰므로, 이후 `uv run` 명령에는 모두 `--no-project`를 붙입니다.

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/requirements.txt:1-3`

```text
streamlit 
openai
mem0ai==0.1.29
```

(3줄이지만 마지막 줄에 개행이 없어 `wc -l`은 2로 셉니다. 1행 끝에는 공백이 하나 더 있습니다.) 세 줄 중 버전이 고정된 것은 `mem0ai`뿐입니다.

**그림.**

![Step 1까지의 구성](diagrams/step1.svg)

**확인.**

```bash
uv run --no-project python -m py_compile llm_app_memory.py && echo compiled
uv run --no-project python -c "
import streamlit, openai, mem0
import importlib.metadata as m
print('streamlit', streamlit.__version__)
print('openai', openai.__version__)
print('mem0ai', m.version('mem0ai'))
print('qdrant-client', m.version('qdrant-client'))
"
```

직접 확인한 출력(2026-09-28 기준, 버전을 고정하지 않은 패키지들은 오늘 기준 최신):

```
compiled
streamlit 1.64.0
openai 1.109.1
mem0ai 0.1.29
qdrant-client 1.19.1
```

`mem0ai==0.1.29`는 `qdrant-client`를 `>=1.9.1,<2.0.0`로만 느슨하게 요구합니다(mem0ai 배포 메타데이터로 확인) — 그래서 오늘 설치하면 이 범위의 최신인 1.19.1이 들어옵니다. Step 5에서 이 버전 차이가 실제로 문제를 일으킵니다.

방금 실행한 `import mem0` 한 줄에는 그 자체로 부작용이 있습니다 — mem0가 모듈을 불러오는 시점에 홈 디렉터리 아래 `.mem0/`를 무조건 만듭니다.

```bash
uv run --no-project python -c "import mem0"
ls ~/.mem0
```

직접 확인한 출력(처음 그대로 실행한 결과 — 확인 뒤 바로 지웠습니다):

```
config.json
```

`mem0/memory/setup.py`(패키지 소스로 확인, mem0ai 0.1.29)가 모듈을 불러오는 시점에 `os.path.expanduser("~")` 아래 `os.makedirs(..., exist_ok=True)`를 조건 없이 실행하고, 비어 있으면 익명 UUID가 담긴 `config.json`을 만듭니다. 이어서 `Memory` 객체를 실제로 쓰면 같은 폴더에 대화 이력(`history.db`)도 쌓입니다. mem0는 모듈을 불러오는 순간 PostHog(`https://us.i.posthog.com`)로 보내는 익명 사용 통계 클라이언트도 만들고, `search`·`add`·`get_all`을 부를 때마다 OS·Python 버전과 컬렉션 이름 같은 메타데이터(대화 내용은 아님)를 전송합니다(`mem0/memory/telemetry.py` 소스로 확인). 이 둘을 끄려면 `import mem0`보다 먼저 `MEM0_DIR`(저장 위치)과 `MEM0_TELEMETRY=False`(통계 끄기) 환경변수를 지정합니다 — 이 문서의 나머지 확인 명령은 모두 이렇게, 그리고 저장소 밖을 가리키도록 실행했습니다. bash 계열은 `$TEMP`가 없는 macOS·Linux에서도 되도록 `${TMPDIR:-/tmp}`를 씁니다.

```bash
MEM0_DIR="${TMPDIR:-/tmp}/day073-mem0" MEM0_TELEMETRY=False uv run --no-project python -c "..."
```

```powershell
$env:MEM0_DIR="$env:TEMP\day073-mem0"; $env:MEM0_TELEMETRY="False"
uv run --no-project python -c "..."
```

### Step 2. Streamlit 뼈대와 OpenAI 키 입력

**목적.** 제목·캡션이 무엇을 보여주는지, 그리고 화면에서 입력받은 키 하나가 어떻게 환경변수와 `OpenAI` 클라이언트 양쪽에 흘러 들어가는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:1-14`

```python
import os
import streamlit as st
from mem0 import Memory
from openai import OpenAI

st.title("LLM App with Memory 🧠")
st.caption("LLM App with personalized memory layer that remembers ever user's choice and interests")

openai_api_key = st.text_input("Enter OpenAI API Key", type="password")
os.environ["OPENAI_API_KEY"] = openai_api_key

if openai_api_key:
    # Initialize OpenAI client
    client = OpenAI(api_key=openai_api_key)
```

10행의 `os.environ["OPENAI_API_KEY"] = openai_api_key`는 `if` 문 밖에 있어 키를 입력하지 않은 첫 실행에도 조건 없이 실행됩니다(빈 문자열이 들어갈 뿐입니다). 키를 입력해 12행의 게이트를 통과하면, 이 환경변수는 14행의 `OpenAI` 클라이언트뿐 아니라 — Step 3에서 보듯 — mem0가 내부적으로 만드는 별도의 OpenAI 클라이언트에도 그대로 읽힙니다. 화면 캡션(7행)의 "remembers ever user's choice"는 "every"의 오타로 보입니다(소스로 확인, 리포 코드는 고치지 않습니다).

**그림.**

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 클라이언트 생성 자체는 네트워크 요청이 아니므로 아무 문자열이나 키로 넣어도 예외 없이 성공합니다.

```bash
uv run --no-project python -c "
from openai import OpenAI
client = OpenAI(api_key='sk-test')
print('client OK, base_url:', client.base_url)
"
```

직접 확인한 출력:

```
client OK, base_url: https://api.openai.com/v1/
```

### Step 3. mem0 설정 — Qdrant를 벡터 저장소로 연결

**목적.** `Memory.from_config(...)`에 넘기는 config가 정확히 무엇을 정하는지, 그리고 키나 Qdrant가 없을 때 어디서 어떻게 실패하는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:16-29`

```python
    # Initialize Mem0 with Qdrant
    config = {
        "version": "v1.1",
        "vector_store": {
            "provider": "qdrant",
            "config": {
                "collection_name": "llm_app_memory",
                "host": "localhost",
                "port": 6333,
            }
        },
    }

    memory = Memory.from_config(config)
```

이 config는 벡터 저장소만 지정합니다 — `llm`이나 `embedder` 키가 없으므로 mem0는 둘 다 기본값인 OpenAI(`gpt-4o-mini`, `text-embedding-3-small`)를 쓰고, 그 클라이언트들은 Step 2에서 본 같은 `OPENAI_API_KEY` 환경변수를 읽습니다(패키지 소스 `mem0/llms/openai.py`·`mem0/embeddings/openai.py`로 확인). `"version": "v1.1"`은 원본이 PR #1483에서 더한 줄입니다 — 이 문서를 쓸 당시 config에는 `version` 키가 없어 기본값 `"v1.0"`으로 동작했고, 그것이 Step 5·7의 실제 문제로 이어졌습니다. 지금은 `search()`·`get_all()`이 `{"results": [...]}` 형태를 돌려줍니다(앱 자체 테스트 `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/test_memory_recall.py:25-30`의 주석: "v1.1 uses the results envelope").

**그림.**

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 두 가지를 직접 재현했습니다 — 아무도 듣지 않는 로컬 프록시(`127.0.0.1:9`)로 외부 네트워크를 막았습니다.

먼저, OpenAI 키를 아예 지정하지 않으면 벡터 저장소를 Qdrant로 골라도 mem0 자신이 즉시 실패합니다. 스크래치 경로는 저장소 밖에 둡니다(`$TEMP`는 macOS·Linux에 없으므로 `${TMPDIR:-/tmp}`를 씁니다).

```bash
MEM0_DIR="${TMPDIR:-/tmp}/day073-mem0-a" MEM0_TELEMETRY=False HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 \
  uv run --no-project python -c "
from mem0 import Memory
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'host': 'localhost', 'port': 6333}}}
memory = Memory.from_config(config)
"
```

```powershell
$env:MEM0_DIR="$env:TEMP\day073-mem0-a"; $env:MEM0_TELEMETRY="False"; $env:HTTP_PROXY="http://127.0.0.1:9"; $env:HTTPS_PROXY="http://127.0.0.1:9"
uv run --no-project python -c "
from mem0 import Memory
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'host': 'localhost', 'port': 6333}}}
memory = Memory.from_config(config)
"
```

직접 확인한 출력(발췌):

```
openai.OpenAIError: The api_key client option must be set either by passing api_key to the client or by setting the OPENAI_API_KEY environment variable
```

키를 (형식만 맞으면 아무 값이나) 지정하면 이 에러는 사라지고, 대신 Qdrant 연결 시도로 넘어갑니다. Qdrant를 띄우지 않은 채로는:

```bash
MEM0_DIR="${TMPDIR:-/tmp}/day073-mem0-b" MEM0_TELEMETRY=False OPENAI_API_KEY=sk-anything HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 \
  uv run --no-project python -c "
from mem0 import Memory
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'host': 'localhost', 'port': 6333}}}
memory = Memory.from_config(config)
"
```

```powershell
$env:MEM0_DIR="$env:TEMP\day073-mem0-b"; $env:MEM0_TELEMETRY="False"; $env:OPENAI_API_KEY="sk-anything"; $env:HTTP_PROXY="http://127.0.0.1:9"; $env:HTTPS_PROXY="http://127.0.0.1:9"
uv run --no-project python -c "
from mem0 import Memory
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'host': 'localhost', 'port': 6333}}}
memory = Memory.from_config(config)
"
```

직접 확인한 출력:

```
qdrant_client.http.exceptions.ResponseHandlingException: [WinError 10061] 대상 컴퓨터에서 연결을 거부했으므로 연결하지 못했습니다
```

`Memory.from_config`는 생성 시점에 `get_collections()`로 컬렉션 목록부터 확인하므로(패키지 소스 `mem0/vector_stores/qdrant.py`), Qdrant가 `localhost:6333`에 떠 있지 않으면 임베딩이나 채팅 요청 전에 이 단계에서 멈춥니다.

### Step 4. 사용자명과 질문 입력창

**목적.** 사용자를 구분하는 `user_id`와 실제 질문(`prompt`)이 어디서 들어오는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:31-33`

```python
    user_id = st.text_input("Enter your Username")

    prompt = st.text_input("Ask ChatGPT")
```

`user_id`는 로그인이나 세션 식별이 아니라 이 텍스트 입력창에 사용자가 직접 타이핑하는 문자열입니다 — 같은 이름을 입력하면 다른 브라우저·다른 사람도 같은 메모리에 접근합니다(소스로 확인, 별도의 인증은 없습니다).

**그림.**

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 두 위젯이 파일에 정확히 이 줄에 있는지 확인합니다.

```bash
grep -n "st.text_input" llm_app_memory.py
```

직접 확인한 출력:

```
9:openai_api_key = st.text_input("Enter OpenAI API Key", type="password")
30:    user_id = st.text_input("Enter your Username")
32:    prompt = st.text_input("Ask ChatGPT")
```

### Step 5. 검색 → 컨텍스트 구성 → GPT-4o 호출

**목적.** "Chat with LLM"을 누르면 정확히 무슨 일이 일어나는지, 그리고 오늘 기준 설치에서 이 흐름이 어디서 멈추는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:35-60`

```python
    if st.button('Chat with LLM'):
        with st.spinner('Searching...'):
            relevant_memories = memory.search(query=prompt, user_id=user_id)
            # Prepare context with relevant memories
            context = "Relevant past information:\n"

            for mem in relevant_memories["results"]:
                context += f"- {mem['memory']}\n"
                
            # Prepare the full prompt
            full_prompt = f"{context}\nHuman: {prompt}\nAI:"

            # Get response from GPT-4
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant with access to past conversations."},
                    {"role": "user", "content": full_prompt}
                ]
            )

            if not response.choices or response.choices[0].message.content is None:
                raise ValueError("Received empty or null response from OpenAI API")
            answer = response.choices[0].message.content

            st.write("Answer: ", answer)
```

버튼을 누르면 GPT를 부르기도 전에 37행에서 `memory.search(...)`부터 호출합니다. 이 한 줄이 오늘 설치 기준으로 무조건 실패합니다. mem0 0.1.29의 벡터 저장소 래퍼는 `self.client.search(...)`를 부르는데(패키지 소스 `mem0/vector_stores/qdrant.py`), Step 1에서 확인한 `qdrant-client 1.19.1`에는 이 메서드가 없습니다 — `query_points`로 이름이 바뀌었습니다.

**그림.**

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** Qdrant를 직접 띄우지 않고도 이 문제는 `qdrant-client` 하나만으로 재현됩니다 — Qdrant 서버가 있고 없고와 무관한, 순수한 버전 문제이기 때문입니다.

```bash
uv run --no-project python -c "
import qdrant_client
c = qdrant_client.QdrantClient(location=':memory:')
print('has search:', hasattr(c, 'search'))
print('has query_points:', hasattr(c, 'query_points'))
"
```

직접 확인한 출력:

```
has search: False
has query_points: True
```

즉 Qdrant를 정상적으로 Docker로 띄우고 진짜 OpenAI 키를 넣어도, 이 코드는 "Chat with LLM"을 누르는 순간 `AttributeError: 'QdrantClient' object has no attribute 'search'`로 죽습니다 — 메모리가 하나도 없는 첫 대화여도 마찬가지입니다(`_search_vector_store`가 컬렉션이 비어 있어도 무조건 `.search()`를 부르기 때문에, 패키지 소스로 확인). 이 문서를 쓸 당시에는 41행의 `mem['text']`도 별도 문제였습니다 — mem0 0.1.29가 반환하는 항목의 키는 `text`가 아니라 `memory`입니다. 이 문제는 `.search()`가 살아있던 시절의 `qdrant-client`(mem0ai가 선언한 하한인 1.9.1 등)로 내려야 눈에 보였는데, 원본이 PR #1483에서 이를 `relevant_memories["results"]`를 도는 `mem['memory']`(42행)로 고쳤습니다. 그래서 위 `AttributeError`만 피하면 이 줄은 이제 정상으로 통과해야 합니다(앱 자체 테스트가 mem0를 가짜로 바꿔 확인하며, 진짜 mem0로 실행해 본 것은 아닙니다).

### Step 6. 응답을 다시 메모리에 저장

**목적.** `memory.add(...)`가 무엇을 하도록 설계됐는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:62-63`

```python
            # Add AI response to memory
            memory.add(answer, user_id=user_id)
```

실행 중에는 Step 5의 크래시 때문에 이 줄에 도달하지 못합니다. 소스로 보면(패키지 내부 `mem0/memory/main.py` 146~229행), `add()`는 먼저 `gpt-4o-mini`에게 방금 텍스트에서 "사실"을 JSON으로 뽑아내라고 시킨 뒤, 새로 뽑은 사실마다 기존에 비슷한 메모리가 있는지 `vector_store.search(...)`로 다시 확인합니다 — 즉 `add()`도 사실은 Step 5와 같은 깨진 `.search()` 호출을 내부에서 한 번 더 거칩니다. 그 결과(기존 메모리 후보)와 새 사실들을 다시 `gpt-4o-mini`에게 보내 항목마다 ADD/UPDATE/DELETE/NONE 중 무엇으로 처리할지 판단하게 하고, 이 두 번째 LLM 응답에 따라서만 코드가 새 포인트를 만들거나 기존 포인트를 갱신합니다 — "비슷한 메모리가 없으면 저장"을 코드가 직접 정하는 것이 아니라 LLM의 판단입니다.

**그림.**

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** 파일에 이 줄이 그대로 있는지 확인합니다.

```bash
sed -n '62,63p' llm_app_memory.py
```

직접 확인한 출력:

```
            # Add AI response to memory
            memory.add(answer, user_id=user_id)
```

### Step 7. 본문의 "View My Memory" 버튼 — 전체 메모리 보기

**목적.** `get_all()`의 반환 형태가 앱이 기대하는 것과 맞는지, 그리고 버튼이 실제로 어디에 나타나는지 확인합니다.

**할 일.**

`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:66-76`

```python
    # Sidebar option to show memory
    st.sidebar.title("Memory Info")
    if st.button("View My Memory"):
            memories = memory.get_all(user_id=user_id)
            if memories and "results" in memories:
                st.write(f"Memory history for **{user_id}**:")
                for mem in memories["results"]:
                    if "memory" in mem:
                        st.write(f"- {mem['memory']}")
            else:
                st.sidebar.info("No learning history found for this user ID.")
```

67행의 `st.sidebar.title("Memory Info")`는 사이드바에 남지만, 68행은 `st.sidebar.button`이 아니라 `st.button`입니다 — 버튼 자체는 화면 본문에 렌더링됩니다(소스로 확인). 70행은 `get_all()`이 `{"results": [...]}` 형태의 dict를 돌려준다고 가정합니다. 이는 mem0의 `api_version="v1.1"`일 때만 맞는데, 이 문서를 쓸 당시 이 앱의 config는 `version`을 지정하지 않아 기본값 `"v1.0"`으로 동작했고 이 모드의 `get_all()`은 리스트를 그대로 돌려주면서 `DeprecationWarning`을 띄웠습니다(패키지 소스 `mem0/memory/main.py`로 확인). 파이썬에서 `"results" in [...]`는 리스트의 **원소** 중에 문자열 `"results"`가 있는지를 묻는 것이라 항상 거짓이 되고, 그러면 71~74행은 절대 실행되지 않았습니다 — 메모리가 실제로 쌓여 있어도 이 버튼은 항상 "No learning history found"만 보여줬습니다(76행 `st.sidebar.info`이므로 이 안내 문구만 사이드바에 뜨고, 본문에는 아무것도 나타나지 않습니다). 원본이 PR #1483에서 Step 3의 config에 `"version": "v1.1"`을 더해, 이 버튼의 코드는 손대지 않고도 dict 가정이 맞아떨어지게 됐습니다. 아래 "확인"의 명령은 `version`이 **없는** config로 `get_all()`을 불러 당시의 v1.0 동작을 재현한 것입니다. `get_all()`은 내부에서 `vector_store.list()`(`.scroll()`을 씀)를 부르므로 Step 5의 `AttributeError`는 겪지 않습니다 — 이 버튼만 따로 눌러 보면 당시에는 죽지 않고 조용히 틀린 답을 보여줬다는 뜻입니다.

**그림.**

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** Qdrant Docker나 OpenAI 키 없이, 실제 `Memory.get_all()`을 그대로 불러 반환 형태를 확인합니다 — `vector_store.config.client`에 `:memory:` 모드의 `QdrantClient`를 직접 주입해 네트워크 연결 없이 진짜 `Memory` 객체를 만들고(임베더 생성에만 쓰이는 `OPENAI_API_KEY`는 형식만 맞으면 되므로 `sk-test`), mem0가 실제로 저장하는 페이로드 키(`data`, `get_all`이 이를 `memory`로 옮겨 돌려줍니다)로 메모리 1건을 직접 넣었습니다.

```bash
MEM0_DIR="${TMPDIR:-/tmp}/day073-mem0-step7" MEM0_TELEMETRY=False uv run --no-project python -c "
import os
os.environ['OPENAI_API_KEY'] = 'sk-test'
from qdrant_client import QdrantClient
from mem0 import Memory

client = QdrantClient(location=':memory:')
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'client': client}}}
memory = Memory.from_config(config)
memory.vector_store.insert(
    vectors=[[0.0] * 1536],
    payloads=[{'data': 'Alice enjoys hiking', 'user_id': 'alice', 'hash': 'x', 'created_at': 'now'}],
    ids=['11111111-1111-1111-1111-111111111111'],
)
result = memory.get_all(user_id='alice')
print('type(result):', type(result))
print('result:', result)
print('\"results\" in result:', 'results' in result)
"
```

```powershell
$env:MEM0_DIR="$env:TEMP\day073-mem0-step7"; $env:MEM0_TELEMETRY="False"
uv run --no-project python -c "
import os
os.environ['OPENAI_API_KEY'] = 'sk-test'
from qdrant_client import QdrantClient
from mem0 import Memory

client = QdrantClient(location=':memory:')
config = {'vector_store': {'provider': 'qdrant', 'config': {'collection_name': 'llm_app_memory', 'client': client}}}
memory = Memory.from_config(config)
memory.vector_store.insert(
    vectors=[[0.0] * 1536],
    payloads=[{'data': 'Alice enjoys hiking', 'user_id': 'alice', 'hash': 'x', 'created_at': 'now'}],
    ids=['11111111-1111-1111-1111-111111111111'],
)
result = memory.get_all(user_id='alice')
print('type(result):', type(result))
print('result:', result)
print('\"results\" in result:', 'results' in result)
"
```

직접 확인한 출력(경고는 예상대로 `DeprecationWarning`, `api_version`을 지정하지 않았다는 뜻입니다):

```
type(result): <class 'list'>
result: [{'id': '11111111-1111-1111-1111-111111111111', 'memory': 'Alice enjoys hiking', 'hash': 'x', 'metadata': None, 'created_at': 'now', 'updated_at': None, 'user_id': 'alice'}]
"results" in result: False
```

메모리가 실제로 1건 있는데도 `"results" in result`는 거짓입니다 — `version`이 없는 config에서는 이 버튼이 항상 "No learning history found"만 보여줬습니다(지금 앱은 `"version": "v1.1"`을 넣으므로 이 출력과 같지 않습니다).

**실제로 앱을 띄워보면.** 12행의 `if openai_api_key:` 게이트가 이후 코드를 전부 감싸므로, 키를 입력하기 전까지는 Qdrant도 OpenAI 키도 필요 없이 제목과 API 키 입력창까지는 그대로 뜹니다.

```bash
uv run --no-project streamlit run llm_app_memory.py --server.address localhost
```

headless로 직접 확인할 때는 다른 에이전트와 겹치지 않는 임의의 높은 포트를 씁니다.

```bash
uv run --no-project streamlit run llm_app_memory.py --server.headless true --server.address localhost --server.port 58732 --browser.gatherUsageStats false
```

직접 확인한 콘솔 출력(포트 58732, 키 없이 실행):

```
Uvicorn server started on localhost:58732

  You can now view your Streamlit app in your browser.

  URL: http://localhost:58732
```

여기서 API 키를 입력해야 12행의 게이트를 넘어 사용자명·질문 입력창과 두 버튼(Step 4·5·7)이 나타납니다 — 그 뒤부터는 이 문서가 확인한 대로 Qdrant와 `qdrant-client` 버전이 실제 동작을 가릅니다.

## 요청 한 건이 흐르는 과정

"Chat with LLM" 한 번은 실제로 검색·답변 생성·저장 세 단계를 거칩니다. mem0가 내부적으로 Qdrant뿐 아니라 OpenAI에도 직접 요청을 보내는 지점(질문 임베딩, 사실 추출, 저장용 임베딩)까지 포함하면 배우가 6명(사용자·Streamlit UI·OpenAI 클라이언트·OpenAI API·mem0 Memory·Qdrant)까지 늘어나는데, 이 여섯을 한 그림에 담으면 mem0가 UI·OpenAI·Qdrant 세 상대와 동시에 이어져 배우를 어떤 순서로 세워도 다른 화살표의 라벨을 지나는 선이 하나 남는다는 것을 전수 탐색으로 확인했습니다. 아래 세 그림은 실제 시간 경계(검색 → 답변 생성 → 저장)로 나눠 이 문제를 없앤 것입니다 — 메시지는 모두 원래 순서 그대로 정확히 한 그림에만 있습니다.

![1단계: 검색](diagrams/sequence.svg)

1단계는 사용자가 "Chat with LLM"을 누른 뒤 mem0가 질문을 OpenAI로 임베딩하고 Qdrant에서 유사도 검색을 해 `relevant_memories`를 돌려받기까지입니다. 오늘 설치 기준으로는 이 단계의 두 번째 메시지(`search(...)`)에서 이미 `AttributeError`로 멈춥니다(Step 5) — 이 그림은 Qdrant와 `OPENAI_API_KEY`가 준비돼 있고 `qdrant-client`도 `.search()`가 남아 있는 버전이라고 가정했을 때 코드가 실행하려는 순서입니다.

![2단계: 답변 생성](diagrams/extra-answer.svg)

2단계는 1단계가 돌려준 메모리 목록으로 만든 프롬프트를 `gpt-4o`에 보내 답변을 받고 화면에 렌더링하는 부분입니다.

![3단계: 저장](diagrams/extra-add.svg)

3단계는 `memory.add(answer, user_id=user_id)` 호출 하나가 내부적으로 여는 사실 추출·임베딩 요청, 기존 메모리와의 유사도 검색, 그리고 Qdrant 저장입니다(Step 6). 이 단계도 `add()`가 내부에서 다시 부르는 `.search()`가 Step 5와 같은 이유로 먼저 멈추므로, 오늘 설치 기준으로는 저장까지 가지 못합니다.

## 실행 체크리스트

- [ ] `uv venv && uv pip install -r requirements.txt`만으로 `streamlit`·`openai`·`mem0ai` 임포트가 성공하고, 파일이 그대로 컴파일된다는 것을 확인했다
- [ ] `import mem0`만 해도 홈 디렉터리에 `.mem0/`가 생긴다는 것과, `MEM0_DIR`로 이를 돌릴 수 있다는 것을 직접 확인했다
- [ ] `Memory.from_config`가 벡터 저장소를 Qdrant로 골라도 OpenAI 키가 없으면 즉시 실패하고, 키가 있어도 Qdrant가 없으면 연결 단계에서 실패한다는 것을 직접 확인했다
- [ ] 오늘 설치되는 `qdrant-client`(mem0ai가 느슨하게 허용하는 범위의 최신판)에 `.search()`가 없어서, `memory.search(...)`가 Qdrant를 제대로 띄워도 `AttributeError`로 죽는다는 것을 직접 확인했다
- [ ] `get_all()`이 `version`을 지정하지 않은 기본 `api_version`("v1.0")에서는 dict가 아니라 리스트를 돌려줘서 본문 버튼의 `"results" in memories` 검사가 항상 거짓이 된다는 것(소스와 직접 재현)과, 원본이 config에 `"version": "v1.1"`을 더해 이를 고쳤다는 것을 확인했다
- [ ] "View My Memory" 버튼(68행)이 `st.sidebar.button`이 아니라 `st.button`이라 화면 본문에 나타난다는 것을 소스로 확인했다
- [ ] 한 사용자의 메모리가 다른 브라우저에서도 같은 `user_id` 문자열만 입력하면 그대로 보인다는 것을 이해했다

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| "Chat with LLM" 클릭 시 `AttributeError: 'QdrantClient' object has no attribute 'search'`로 앱이 죽음 | `requirements.txt`가 `mem0ai==0.1.29`만 버전을 고정하고 `qdrant-client`는 지정하지 않아, mem0ai가 선언한 범위(`>=1.9.1,<2.0.0`) 안에서 오늘 기준 최신인 1.19.1이 설치됨 — 이 버전은 `.search()`를 제거하고 `.query_points()`로 옮겼는데 mem0ai 0.1.29의 벡터 저장소 코드는 여전히 옛 이름을 부름(직접 확인) | 리포 코드는 고치지 않음 — 우회하려면 `uv pip install "qdrant-client==1.9.1"`(mem0ai가 선언한 하한, `.search()`가 남아 있음)로 내려 설치 |
| (이 문서를 쓸 당시) "View My Memory"를 눌러도 메모리가 있는데 항상 "No learning history found" | 당시 `Memory.from_config`에 `version`을 지정하지 않아 기본값 `"v1.0"`으로 동작 — 이 모드의 `get_all()`은 `{"results": [...]}`가 아니라 리스트를 그대로 반환(+ `DeprecationWarning`)하는데, 앱은 `"results" in memories`로 dict를 기대함(직접 확인). 원본이 PR #1483에서 config에 `"version": "v1.1"`을 더해 고침 | 최신 코드를 쓴다. 옛 코드라면 config에 `"version": "v1.1"`을 직접 넣는다 |
| (이 문서를 쓸 당시, 위 문제를 우회해 검색이 성공해도) `mem['text']`에서 `KeyError: 'text'` | mem0 0.1.29가 반환하는 각 메모리 항목의 키는 `memory`이지 `text`가 아님(직접 확인). 원본이 PR #1483에서 `relevant_memories["results"]`의 `mem['memory']`로 읽도록 고침 | 최신 코드를 쓴다 |
| 기본 `~/.mem0`를 그대로 쓰면 `Memory.from_config`가 `sqlite3.OperationalError: no such column: prev_value`로 한 번 실패(두 번째 실행부터는 성공) | Day 072(mem0ai 2.2.1, 버전 고정 없음)를 먼저 실행해 같은 `~/.mem0/history.db`에 이력 테이블을 만들어 두면, 0.1.29의 `_migrate_history_table`(패키지 내부 `mem0/memory/storage.py` 58행)이 그 위에서 한 번 어긋남(Day 072가 직접 재현, Day 072 Step 1) | 리포 코드는 고치지 않음 — 이 문서의 모든 명령처럼 날마다(또는 볼륨 전체에) 다른 `MEM0_DIR`을 지정 |
| 원본 앱 README의 clone 안내를 그대로 따라가면 `cd`가 실패 | README가 `cd awesome-llm-apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory`라고 안내하지만, 실제 폴더는 한 단계 위에 `advanced_llm_apps/`가 더 있음(소스로 확인) | `cd advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory`로 이동 |

## 더 해보기

- `uv pip install "qdrant-client==1.9.1"`로 내려서 실제 Qdrant를 Docker로 띄우고, `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:42`의 `mem['memory']`(검색)와 `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:68-76`의 "View My Memory"가 진짜 mem0에서도 실제 대화를 보여주는지 확인해보기(원본이 고친 뒤로 앱 자체 테스트는 mem0를 가짜로 바꿔 돌립니다)
- `Memory.from_config`의 config dict에서 `"version": "v1.1"`(`advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:18`)을 지우고 `get_all()`/`search()`의 반환 형태가 어떻게 달라지는지, 그때 앱의 어느 줄이 깨지는지 확인해보기
- `MEM0_TELEMETRY=False`와 `MEM0_DIR=${TMPDIR:-/tmp}/day073-mem0`(저장소 밖, PowerShell은 `$env:TEMP\day073-mem0`) 환경변수를 설정해, 홈 디렉터리를 건드리지 않고 PostHog 전송도 끈 채로 앱을 띄워보기

## 다음 날 예고

[Day 074 · 🧠 Multi-LLM Application with Shared Memory](../day074-multi-llm-memory/README.md) — 오늘의 mem0·Qdrant 메모리 계층은 그대로 두고, 그 위에 GPT-4o와 Claude 3.5 Sonnet 두 LLM이 같은 메모리를 공유하며 답하는 앱을 다룹니다.
