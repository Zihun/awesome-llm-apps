# awesome-llm-apps 172일 튜토리얼 시리즈 설계

작성일: 2026-09-11 · 상태: 검토 대기 · 대상 리포: Zihun/awesome-llm-apps (upstream Shubhamsaboo/awesome-llm-apps 2026-09-10 동기화 기준, 병합 커밋 `edcdc65`. 최근 동기화: 2026-12-12, 병합 커밋 `67e01054`. 절차는 루트 `UPSTREAM_SYNC.md`)

## 1. 목적과 범위

**목적.** 이 리포에 있는 모든 앱을 하루에 하나씩, 처음부터 끝까지 따라 만들 수 있는 상세 튜토리얼 문서 시리즈를 만든다. 매 일차는 앱의 완성 아키텍처와 각 진행 단계의 시스템 구성을 D2 다이어그램으로 도식화해서, 독자가 "지금 무엇을 어디에 붙이고 있는지"를 그림으로 확인하며 따라오게 한다.

**범위.**

- README 목록 116개 항목 중 외부 리포 링크 2개(Openwork, OpenSource Voice Dictation Agent)는 코드가 이 리포에 없으므로 제외한다. 로드맵에 링크만 남긴다.
- AI Agent Framework Crash Course 2개는 레슨 단위로 풀어 21일(Google ADK 10, OpenAI Agents SDK 11)로 다룬다.
- 합계 **172일**. 전체 일정은 부록 A에 있다. (2026-09-21에 133일에서 164일로 확장: 업스트림이 더한 앱 2개와, 상위 README에 실리지 않아 최초 계획에서 빠졌던 앱 29개. Day 1–21은 이미 작성되어 번호를 고정했으므로 추가분은 22일차 이후에만 들어간다. 2026-10-05에 167일로 확장: 업스트림 동기화로 상위 README에 새로 실린 Thinking Out Loud·Ripple과, README에는 있었으나 계획에서 빠져 있던 First Reader. 폴더가 아직 없는 Day 154 이후에만 끼웠으므로 Day 1–153의 번호와 폴더명은 그대로다. 2026-10-22에 168일로 확장: 상위 README의 새 절 "🛠️ Standalone Apps & Tools"에 실린 Excaliflow를 새 볼륨 19로. 2026-12-12에 172일로 확장: 그 사이 동기화로 상위 README에 새로 실린 앱 4개. 모든 일차의 폴더가 이미 있어 번호를 끼울 자리가 없으므로, 같은 절인 Take Back Your TV는 마지막 볼륨 19 끝에 붙이고, 나머지 셋은 원본 절마다 새 볼륨 20–22로 만들었다.)

**대상 독자.** Python 기초와 터미널 사용이 가능하고, LLM 앱 개발은 처음인 개발자. Node.js가 필요한 볼륨(Generative UI)은 해당 일차에서 설치부터 안내한다.

**언어.** 본문은 한국어. 코드, 명령, 파일명, 식별자, 에러 메시지는 원문 그대로 둔다.

**비범위.**

- 앱 코드를 수정하거나 새로 쓰지 않는다. 리포의 실제 코드를 발췌해 설명한다. 알려진 결함(폐기된 API 등)은 고치지 않고 "문제 해결" 절에 적는다.
- 실행 결과 스크린샷은 넣지 않는다. 기대 출력은 텍스트로 적는다.
- 영어판은 만들지 않는다.

## 2. 확정된 결정

| 항목 | 결정 | 이유 |
|---|---|---|
| 문서 형식 | 리포 안 Markdown, `docs/tutorials/` | GitHub에서 바로 읽히고 fork에 영구 보관됨 |
| 다이어그램 | D2 (`@terrastruct/d2` npm 패키지로 로컬 렌더), `.d2` 소스와 렌더된 `.svg`를 함께 커밋 | Mermaid 대체. 텍스트 기반이라 수백 장을 일관되게 만들고 고칠 수 있음. SVG를 커밋해 두면 뷰어 쪽에 도구가 필요 없음 |
| 구조 | 하루 = 폴더 하나 (`dayNNN-slug/README.md` + `diagrams/`) | 파일이 작아 리뷰와 수정이 쉽고 하루 단위 진도가 명확함 |
| 순서 | 난이도 순 15볼륨. 볼륨 안에서는 코드 규모(줄 수) 오름차순. 예외: Chat with Gmail은 Google OAuth 설정 부담 때문에 볼륨 끝 | 작은 앱에서 패턴을 익히고 큰 앱으로 감 |
| 커밋 | 볼륨 단위로 `main`에 커밋. 푸시는 사용자가 요청할 때만 | 사용자 결정 |
| 첫 산출물 | 스캐폴딩 + Day 1 완성본을 먼저 만들어 검토받은 뒤 확장 | 톤, 깊이, 그림 스타일을 133일에 복제하기 전에 맞춤 |

## 3. 폴더 구조

```
docs/tutorials/
├── README.md                     # 전체 일정 로드맵: 볼륨별 표(일차·앱·난이도·링크), 진도 체크박스, 공통 사전 준비
├── _tools/
│   ├── package.json              # @terrastruct/d2 devDependency, scripts: render / check / test / scaffold / roadmap
│   ├── render.mjs                # **/diagrams/*.d2 → 같은 이름 .svg
│   ├── check.mjs                 # 문서·다이어그램 정합성 검사
│   ├── theme.d2                  # 공통 색·도형 클래스
│   ├── days.json                 # 전체 일정 데이터(부록 A의 원천). 로드맵·스캐폴딩이 여기서 읽는다
│   ├── scaffold.mjs              # dayNNN-slug/ 폴더와 README 골격, diagrams/ 생성
│   ├── roadmap.mjs               # roadmap.template.md + days.json + 진도 → README.md 생성
│   ├── roadmap.template.md       # 로드맵의 고정 본문(소개, 공통 사전 준비). <!-- DAYS --> 자리에 표가 들어감
│   ├── sync-audit.mjs            # upstream 동기화 뒤 점검: README 링크 대 days.json, 작성된 일차의 원본 앱·인용 경로 변경
│   ├── lib/                      # 스크립트가 공유하는 모듈 (d2.mjs, days.mjs, check.mjs)
│   └── test/                     # node --test 로 도는 도구 테스트
├── day001-xai-finance-agent/
│   ├── README.md
│   └── diagrams/
│       ├── overview.d2  overview.svg
│       ├── step1.d2     step1.svg
│       ├── …
│       └── sequence.d2  sequence.svg
└── day002-… (일차마다 폴더 하나, `days.json` 항목 수만큼)
```

- 폴더 이름은 `day` + 3자리 일차 + `-` + 슬러그. 슬러그는 원본 앱 폴더명을 소문자·하이픈으로 바꾼 것이며, Generative UI 볼륨은 `genui-` 접두사를 붙여 같은 이름의 Python 앱과 구분한다. 크래시 코스는 `adk-N-…`, `openai-sdk-N-…` 형식이다. 전체 목록은 부록 A에 고정되어 있고(원천은 `days.json`), 한 번 커밋된 일차 번호와 폴더명은 바꾸지 않는다(링크 안정성).
- `node_modules/`는 이미 `.gitignore`에 있다. `_tools/package-lock.json`은 커밋한다.

## 4. 하루 문서 템플릿

모든 일차의 `README.md`는 아래 골격을 그대로 따른다. H2 제목 문자열은 `check.mjs`가 검사하므로 바꾸지 않는다.

```markdown
# Day NNN · {앱 이름}

> 볼륨 {n} {볼륨명} · 난이도 ★★☆ · 예상 소요 {60~90}분 · API 비용 대략 {$0.1 이하 / 무료(로컬)} · 원본 앱: `{원본 경로}`

## 오늘 만들 것
한 문단으로 완성물과 배우는 개념. 이어서 완성 아키텍처 그림.
![완성 아키텍처](diagrams/overview.svg)

## 사전 준비
| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
공통 준비(uv, Python 버전)는 로드맵 README 링크로 대신하고, 이 앱에만 필요한 것만 적는다.

## 아키텍처 한눈에 보기
| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
코드 위치는 `path/file.py:시작-끝` 형식.

## 단계별 진행
### Step 1. {제목}
**목적.** 한두 문장.
**할 일.** 명령 또는 코드 발췌(파일 경로와 줄 범위 명시).
![Step 1까지의 구성](diagrams/step1.svg)
**확인.** 실행할 명령과 기대 출력.
### Step 2. … (5~8개)

## 요청 한 건이 흐르는 과정
![요청 시퀀스](diagrams/sequence.svg)
시퀀스 해설.

## 실행 체크리스트
- [ ] 항목

## 문제 해결
| 증상 | 원인 | 해결 |
|---|---|---|
리포 코드의 알려진 문제(폐기된 API, 모델명 변경 등) 포함.

## 더 해보기
심화 과제 2~3개.

## 다음 날 예고
다음 일차 링크와 한 줄 소개. (마지막 일차는 시리즈 마무리로 대체)
```

**스텝 설계 규칙.**

- 스텝은 앱의 실제 구조를 따른다. 보통 환경 구성 → 모델·에이전트 정의 → 도구 연결 → 프롬프트/지시문 → UI → 실행 순이며, 앱마다 5~8개.
- 모든 스텝은 목적, 할 일, 이 단계까지의 다이어그램, 확인의 4요소로 끝난다. 확인은 독자가 실제로 실행할 수 있는 것이어야 한다(파일 존재 확인, `uv run python -c "import …"`, 앱 기동 후 화면 요소 확인 등).
- 코드 발췌는 리포의 실제 파일에서 가져오고 경로와 줄 범위를 적는다. 발췌를 고쳐 쓰지 않는다.
- 명령은 uv 기준으로 쓰고 pip 대안을 한 줄 덧붙인다. 앱 폴더의 `requirements.txt`가 있으면 `uv pip install -r requirements.txt`, 없으면 로드맵 README의 공통 설치 안내로 보낸다.
- 난이도 기준: ★ 키 1개 이하·단일 파일·외부 서비스 없음, ★★ 도구나 외부 API 1~2개·다중 파일, ★★★ 멀티 에이전트·프론트엔드·인프라(DB, 큐, 배포) 포함.
- 예상 소요 시간과 비용은 대략치임을 문구로 밝힌다.
- 분량 기준: 본문 1,000~1,500단어(한국어) + 코드 발췌. 60~90분 안에 끝나도록 한다. 새로 가르치는 내용이 많은 날은 이 범위를 넘어도 되지만, 되풀이 때문에 넘는 것은 안 된다. 자주 나오는 되풀이 두 가지는 (1) 앞선 일차가 이미 가르친 사실을 다시 확인 블록으로 증명하는 것, (2) 앞 스텝에서 밝힌 사실을 뒤 스텝에서 길게 다시 설명하는 것이다. 둘 다 한 문장으로 줄이고 앞을 가리킨다. 이 단어 수는 그 자체가 목표가 아니라 60~90분 예산의 대리 지표이며, 실제로 시간이 맞아떨어지는 날들은 분당 본문 17~22단어 선을 따른다. 정당하게 분량이 많은 날은 이 대역을 넘기는 데서 그치지 않고 머리말의 예상 소요 시간을 그 분량에 맞는 현실적인 값으로 바꾸고 Day 17처럼 짧은 이유절을 덧붙인다.
- **단어 수는 `npm run words`로 센다.** 세는 방법을 정하지 않았더니 일차마다 제각기 세어, 같은 문서를 두고 1,997과 3,057이 함께 보고된 적이 있다. 기준이 되려면 방법이 하나여야 한다 — 코드 펜스와 인라인 코드, 제목·표·인용·이미지·체크리스트를 빼고 남는 산문만 센다. `npm run words -- dayNNN`으로 자기 날을 확인하고, 그 수치로 예상 소요 시간을 정한다.
- 이 대역은 통과·불통과를 가르는 문턱이 아니라 **들여다볼 곳을 알려 주는 표시**다(2026-09-22 기준 27일차 중앙값 17.9, 범위 12.0~24.2). 벗어났다면 분량이 부풀었거나 시간이 부풀었거나 둘 중 하나이니 어느 쪽인지 보고 고친다. 손으로 돌려 보는 시간이 읽는 시간보다 큰 날은 대역 아래로 내려가는 것이 정상일 수 있고, 그때는 왜 그런지 이유절에 적는다.
- **대역에 맞추려고 내용을 깎지 않는다.** 무엇을 쓸지는 사실과 필요가 정하고, 시간은 거기에 따라온다. 비율이 어긋나면 고칠 것은 대개 머리말의 시간이지 본문이 아니다 — Day 028은 1,040낱말/40분(26.0)에서 산문을 줄여 850낱말로 맞췄는데, 시간을 50분으로 올렸으면 아무것도 잃지 않고 20.8이 됐다. 되풀이를 덜어 내는 것은 언제나 옳지만, 대역이 목표가 되는 순간 이 지표는 품질을 지키는 대신 해치기 시작한다.
- "직접 확인"은 그 일차 보고서에 명령과 출력이 그대로 남아 있는 것에만 붙인다. 소스를 읽어서 안 것은 "소스로 확인"이라고 적고 어느 파일인지 밝힌다. 실행해 보지 못한 것은 그렇다고 적는다.
- 파일의 줄 수를 본문에 적을 때는 독자가 편집기나 GitHub에서 보게 될 숫자를 적는다. 마지막 줄에 개행이 없는 파일은 `wc -l`이 한 줄 적게 세므로 그대로 옮기면 어긋난다.

**볼륨별 특이사항.**

- Crash Courses(볼륨 2): 레슨마다 하루. 레슨 README가 있으면 그 흐름을 따르되 이 템플릿으로 재구성한다.
- Generative UI(볼륨 11): Node.js 20+ 설치 스텝을 포함하고, 백엔드(Python)와 프론트엔드(Next.js) 스텝을 분리한다. 다이어그램에 두 프로세스와 그 사이 API 경계를 그린다.
- Always-on(볼륨 12): 스케줄러·웹훅·메일 발송 구성을 배포 다이어그램(`extra-deploy`)으로 추가한다.
- Fine-tuning(볼륨 14): GPU 또는 Colab 필요를 사전 준비에 명시한다.
- Agent Skills(볼륨 15): Python 앱이 아니라 코딩 에이전트용 스킬 파일이다. 설치(`npx skills add …`), 호출, 스킬이 하는 일의 흐름을 다이어그램으로 다룬다.
- 코드가 매우 큰 앱(예: Day 88, Day 101, 볼륨 11)은 핵심 파일만 다루고, 나머지는 컴포넌트 표에서 역할만 적는다.

## 5. 다이어그램 규격

**하루 세트.**

| 파일 | 내용 | 수 |
|---|---|---|
| `overview.d2` | 완성 아키텍처. 사용자, UI, 에이전트, 도구, LLM, 외부 API, 저장소를 컨테이너와 라벨 달린 화살표로 | 1 |
| `stepK.d2` | overview와 같은 배치. 이번 스텝에 추가된 요소는 `new` 클래스, 이전 것은 기본, 아직 안 만든 것은 `todo` 클래스로 흐리게. 스텝을 넘길수록 그림이 채워짐 | 스텝 수 |
| `sequence.d2` | 요청 하나가 사용자 → UI → 에이전트 → 도구/LLM → 응답으로 흐르는 시퀀스(`shape: sequence_diagram`) | 1 |
| `extra-{이름}.d2` | 필요할 때만: 상태 기계(CRAG, LangGraph), 인덱스 데이터 모델(RAG), 배포 구성(Always-on) | 0~2 |

**테마 `_tools/theme.d2`.** 모든 `.d2`는 첫 줄에서 테마를 가져온다. 종류를 나타내는 기본 클래스 다섯 개와 각각의 `-new`, `-todo` 변형 15개, 그리고 묶음 전용 `group` 하나로 모두 16개다.

| 클래스 | 용도 | 표현 |
|---|---|---|
| `person` | 사용자 | `shape: person` |
| `ours` | 이 리포의 코드(앱, 에이전트, 도구 함수) | 흰 사각형, 잉크색 테두리 |
| `ext` | 외부 API, LLM 제공자, 그리고 이 PC에서 제3자 런타임(Ollama·llama.cpp 등)이 돌리는 모델 | `shape: cloud`, 아주 옅은 회색 |
| `store` | DB, 벡터 저장소, 캐시 | `shape: cylinder` |
| `file` | 파일, 문서, 설정 | `shape: page` |
| `<기본>-new` (예: `ours-new`) | 이번 스텝에서 추가된 요소 | 주황 테두리 + 옅은 주황 채움 |
| `<기본>-todo` (예: `ext-todo`) | 아직 만들지 않았거나 이번 스텝 실행에서 거치지 않는 요소 | 흐린 회색 점선 |
| `group` | 노드가 아니라 "이것들은 한 덩어리"라는 경계 | 옅은 바탕, 머리카락 테두리, 흐린 라벨. 종류를 주장하지 않는다. 변형이 없으므로 step에서 흐려지지 않고 처음부터 보인다 — 묶음은 만들어 가는 대상이 아니라 읽기 위한 표시다 |

로컬 모델도 `ext`다 — 이 리포의 코드가 아니기 때문이다. 이 PC에서 돈다는 것은 라벨로 밝힌다(예: `Llama 3.2 (Ollama, 로컬)`). 2026-09-23 이전의 날들은 `ours`·`store`가 섞여 있었고 재배치 때 맞춘다.

묶음 컨테이너에 `ours`를 주면 안 된다 — `외부 API`를 묶은 상자가 "이 리포의 코드"로 칠해지면 겉모습이 거짓말을 한다(2026-09-21에 9개 일차 12곳을 `group`으로 고쳤다). `group`은 step이 덮어쓰지 않으므로 `-new`/`-todo` 변형을 두지 않는다.

`stepK.d2`는 `...@overview`로 배치를 가져온 뒤 `app.agent.class: ours-new`처럼 **단일 클래스**로 덧씌운다. 배열 덧씌우기(`x.class: [ours; new]`)는 선언 뒤에 오면 사용 중인 렌더러가 무시하므로 쓰지 않는다(2026-09-11 확인).

- 레이아웃은 ELK, 방향은 `direction: right`가 기본이고 세로가 자연스러운 경우 `down`. 손그림(`sketch`)은 쓰지 않는다.
- 라벨은 "한국어 역할 (식별자)" 형식. 예: `여행 에이전트 (travel_agent.py)`, `검색 도구 (SerpApiTools)`.
- 화살표 라벨에는 오가는 데이터를 적는다. 예: `질문 텍스트`, `JSON 결과`.
- **색이 아니라 모양이 종류를 말한다.** 강조색은 주황 하나뿐이고 `-new`에만 쓴다. 두 번째 강조색을 들이지 않는다 — 두 개가 되는 순간 "이번에 새로 붙은 것"이라는 신호가 사라진다.
- **글자는 12px 하나로 간다.** 한글은 그 아래에서 뭉개진다. 라벨이 길어 박스에 안 맞으면 글자를 줄이지 말고 라벨을 줄인다. 연결선 라벨은 `**` 글롭이 닿지 않아 테마가 따로 지정한다.
- 한 그림의 노드는 12개 이하. 넘치면 컨테이너로 묶는다.
- **중첩 컨테이너의 `direction`은 엣지가 하나라도 있으면 무시되고, 루트 방향이 그림 전체를 지배한다**(2026-09-21 확인: 루트 down + 안쪽 right = 159×296 세로, 루트 right + 안쪽 down = 288×163 가로. `dagre`도 같다). 그래서 중첩으로는 가로·세로를 섞을 수 없고, 어떻게 손봐도 "전부 길쭉" 아니면 "전부 납작"으로 갈린다. **2차원 배치가 필요하면 `grid-rows` / `grid-columns`를 쓴다** — 루트에도 컨테이너에도 먹고 엔진과 무관하다. 다만 grid 안의 화살표는 꺾이지 않으므로, grid는 안쪽에 화살표가 없는 묶음에만 쓴다(아래 화살표 규칙).
- **그리드 컨테이너는 자기 자손과 엣지를 가질 수 없다.** `box`에 `grid-columns`를 주고 `box -> box.a`를 쓰면 D2가 `edge from grid diagram "box" cannot enter itself`로 거부한다(2026-09-21 확인). 바깥에서 컨테이너로 들어오는 엣지는 괜찮고, 문제가 되는 것은 컨테이너 자신이 한쪽 끝인 경우뿐이다. 그럴 때는 엣지의 출발점을 컨테이너의 자식으로 내리거나, 두 엣지를 하나로 합친다.
- **연결선은 남의 도형을 가로지르면 안 된다**(`check.mjs`가 검사한다). 그리드는 엣지를 보지 않고 자리를 정하고, D2는 그 위에 **꺾임 없는 직선**을 긋는다 — 그래서 멀리 떨어진 두 칸을 이으면 사이에 있는 상자를 그대로 관통한다. ELK 배치는 돌아가게 경로를 잡지만 같은 내용이 두 배 가까이 길어진다(2026-09-23 측정: Day 005 overview가 943×662 → 1083×1479) — 다만 이 부담은 세로 상한을 1000px로 올리며 약해졌다(아래). **그 층을 ELK에 맡겨 꺾어 돌아가게 하는 것이 기본이고, 묶음끼리 잇는 것(엣지를 컨테이너 수준으로 올리는 것)도 된다** — 자식 하나하나를 가리키는 대신 묶음끼리 이으면, Day 005는 1137×440이 되면서 교차가 6건에서 0건으로 사라진 적도 있다.
- **종횡비를 지키는 아이콘(사람·구름·원통·문서)을 그리드 칸에 혼자 두지 않는다.** 그리드가 칸 크기를 줄맞춤하면 그 도형이 칸을 채우려고 통째로 늘어난다 — Day 031의 사람 아이콘이 **761×761**까지 커졌다. 테마에서 `width`/`height`를 줘도 막히지 않는다(2026-09-23 확인: 그리드 늘리기가 이긴다). 고치는 법은 구조뿐이다 — Day 019처럼 형제와 함께 컨테이너에 넣으면 같은 그림에서 64×63이 된다. `check.mjs`가 아이콘 높이 200px 상한으로 검사한다. **사람은 폭도 200px 상한으로 본다** — Day 045의 사람이 643×64로 옆으로 번졌다. 구름·원통·문서는 라벨이 길어 옆으로 넓어지는 것이 정상이라 폭을 재지 않는다.
- **화살표는 서로 겹치지 않고, 글자를 지나거나 글자에 걸치지 않는다 — 곧게 그어서 그렇게 안 되면 꺾는다**(2026-09-23 사용자 지시, `check.mjs` 20~23). 네 가지: (1) 두 화살표가 같은 선을 나눠 쓰지 않는다. (2) 선은 다른 화살표의 라벨이나 묶음 제목을 지나지 않는다 — sequence 그림에서 수명선이 메시지 라벨을 관통하는 것도 같다. (3) 라벨은 도형이나 다른 라벨 위에 얹히지 않는다 — 화살표가 라벨보다 짧으면 라벨이 양쪽 상자를 덮고 선은 보이지 않게 된다. (4) 곧은 화살표는 수평·수직 한 줄일 때만 쓰고, 나머지는 **꺾인 화살표**로 긋는다. 비스듬한 선은 쓰지 않는다.
- **꺾인 화살표는 ELK가 자리를 정한 층에서만 나온다.** grid로 자리를 정하면 D2는 칸 중심끼리 직선을 그을 뿐 경로를 잡지 않는다(2026-09-23 확인: 한 줄 세 칸에서 1번→3번 화살표가 2번 상자를 관통하고 1번→2번 화살표와 같은 선에 겹쳤다). 그래서 **화살표가 오가는 층에는 `grid-rows`/`grid-columns`를 주지 않고 ELK에 맡긴다.** grid는 안쪽에서 화살표가 오가지 않는 묶음(예: 외부 서비스 셋을 한 상자에 모아 두기)에만 쓰고, 그런 묶음에는 바깥 화살표를 묶음 자체에 잇는다. 측정(2026-09-23): overview 57장의 화살표 382개 중 꺾인 것 3개, 비스듬한 선 241개, 53장이 위 규칙 위반. 같은 overview 5장을 ELK로만 배치하자 위반 0.
- **겹침이나 관통을 피하려고 화살표를 지우지 않는다 — 꺾어서 살린다.** overview에 둘지 말지는 구조를 그리느냐 순서를 그리느냐로 정하지, 선을 긋기 어렵다는 이유로 정하지 않는다.
- **렌더된 `.svg`의 높이는 1000px 이하여야 한다**(`sequence.*`는 메시지 하나가 행 하나라 1500px 그대로). `check.mjs`가 검사한다. 꺾인 화살표를 쓰려면 그 층을 ELK에 맡겨야 하고, ELK는 층을 쌓아 그림을 세로로 키운다(실측 626~1396px) — 2026-09-23 사용자가 700 대신 1000px을 골랐다. 넘치면 안쪽에 화살표가 없는 묶음만 grid로 좁히고, 노드와 라벨을 줄인다.
- **세로 상한의 예외는 사용자 결정으로만 둔다.** `_tools/height-exceptions.json`에 적힌 날은 그 날의 overview·stepN 그림에 한해 적힌 높이까지 허용한다(그보다 커지면 다시 걸린다). 2026-09-26에 사용자가 7일(006·010·016·023·025·027·034)을 허락했다 — 모두 화살표 규칙은 통과하고, 실제 관계를 지우거나 합치지 않고는 더 줄일 수 없었던 날이다. 예외에는 이유를 함께 적는다.
- **`overview.d2`는 구조를 그리지 순서를 그리지 않는다.** 요청이 오가는 순서는 `sequence.d2`가 이미 맡고 있다. overview가 `사용자 → UI → 에이전트 → API → 도구 → …`처럼 한 줄짜리 체인이 되면 ELK가 홉마다 층을 하나씩 쌓아 세로로 길어진다 — 같은 내용을 관련된 것끼리 묶어 그리면 훨씬 납작해진다(2026-09-21 확인: Day 019 overview를 체인에서 묶음으로 바꾸자 768×1384 → 1093×446).
- 렌더된 `.svg`의 너비는 **1200px 이하**여야 한다(`sequence.*`는 배우가 가로로 늘어서므로 1400px). 본문이 그림을 축소하면 12px 글자가 같이 작아지고 한글이 먼저 뭉개진다. 라벨이 긴 상자를 `grid-columns`로 넷씩 세우면 폭이 금세 넘친다 — 줄을 나눈다(2026-09-21 확인: Day 021의 `grid-columns: 4`를 2로 바꾸자 1319×566 → 758×669). `check.mjs`가 검사한다.
- **한글 글리프는 SVG 안에 들어간다.** D2가 기본으로 쓰는 Source Sans Pro에는 한글이 없어서, 그대로 두면 (1) 글자 폭을 라틴 기준으로 재어 박스가 어긋나고 (2) 한국어 폰트가 없는 독자에게 두부(□)로 보인다. `_tools/fonts/build.py`가 Noto Sans KR(OFL)에서 `.d2`가 실제로 쓰는 글자만 추려 굽고, 렌더러가 그것을 D2에 넘긴다. 새 일차가 새 글자를 쓰면 `check.mjs`가 잡으므로 `python fonts/build.py` 후 `npm run render -- --force`를 돌린다. 서브셋은 `.d2`뿐 아니라 각 일차 README의 한국어 산문에서도 글자를 모은다 — 다이어그램 라벨만 긁으면 글꼴이 글을 제약하게 되고, 실제로 그 때문에 한 번 단어가 바뀌었다.

**렌더 결과.** `.svg`는 같은 폴더에 같은 이름으로 저장하고 커밋한다. README는 `![설명](diagrams/이름.svg)`로 참조한다.

## 6. 도구 파이프라인

**여러 일차를 동시에 쓸 때의 커밋 규칙.** git 인덱스는 저장소에 하나뿐이라 동시에 도는 작성자들이 스테이징 영역을 공유한다. `git add <내 폴더>` 뒤에 맨몸 `git commit`을 하면 **남이 스테이징해 둔 파일까지 함께 커밋된다**. 그래서 커밋은 반드시 경로를 지정해 한다 — `git commit -F - -- docs/tutorials/dayNNN-…` 형태면 인덱스에 무엇이 올라와 있든 그 경로만 들어간다.
- **경로는 "내가 고친 폴더"만 적는다.** `-- docs/tutorials` 같은 넓은 경로는 경로를 지정한 것처럼 보이지만 그 아래 남의 작업 중인 파일까지 담는다(2026-09-23에 내가 그렇게 해서 한 에이전트의 편집 중 파일을 쓸어 담았다).
- **미추적 파일은 `git add`를 먼저 해야 한다.** `git commit -- <폴더>`는 이미 추적 중인 파일의 변경만 담고 **새로 만든 파일은 빠뜨린다** — 새 일차의 `diagrams/`가 통째로 누락되는 형태로 나타난다. 커밋 뒤에 `git status --short -- <내 폴더>`로 남은 것이 없는지 확인한다.
- **`git reset`은 절대 쓰지 않는다.** 2026-09-22에 한 작성자가 자기 커밋이 섞인 것을 `git reset --soft HEAD~1`로 되돌렸는데, 그 사이 HEAD는 이미 다른 작성자의 커밋이었다 — 남의 커밋을 고아로 만들었다. 내용 손실은 없었지만(그 작성자가 재개되며 다시 커밋했다) 되돌리기는 동시 작업에서 남의 이력을 건드리는 일이 된다. 섞였으면 되돌리지 말고 보고한다.
- 커밋 전후로 `git status --short -- <내 폴더>`만 본다. 저장소 전체 status는 남의 작업 중인 파일을 보여 주므로 판단 근거가 되지 못한다.

`_tools/package.json`

```json
{
  "name": "awesome-llm-apps-tutorial-tools",
  "private": true,
  "type": "module",
  "scripts": {
    "render": "node render.mjs",
    "check": "node check.mjs",
    "scaffold": "node scaffold.mjs",
    "roadmap": "node roadmap.mjs",
    "test": "node --test --test-force-exit"
  },
  "devDependencies": { "@terrastruct/d2": "^0.1.33" }
}
```

**`render.mjs`.**

- 인자 없음: `docs/tutorials/day*/diagrams/*.d2` 전부. 인자 `day001` 등: 그 폴더만. `--force`: 변경 여부와 상관없이 전부 다시 렌더.
- 변경 감지는 mtime이 아니라 해시로 한다(git checkout은 mtime을 보존하지 않으므로). 렌더할 때 import를 펼친 최종 소스의 SHA-256을 `<!-- d2-source-sha256: … -->` 주석으로 SVG의 `</svg>` 바로 앞에 넣고, 다음 실행 때 같은 해시면 건너뛴다. 테마가 바뀌면 해시가 바뀌므로 모든 그림이 다시 렌더된다.
- import는 render.mjs가 텍스트로 펼친다. `...@경로` 한 줄을 그 파일(`.d2` 확장자 생략 가능, 경로는 그 파일 기준 상대 경로)의 내용으로 치환하며 재귀 import와 순환을 처리한다. 일차 폴더의 `.d2`는 첫 줄에 `...@../../_tools/theme`를 쓰고, `stepK.d2`는 `...@overview`로 배치를 그대로 가져온 뒤 클래스만 덧씌운다(`app.agent.class: ours-new`). 이 문법은 D2 CLI에서도 그대로 유효하다.
- D2의 ELK 레이아웃 워커가 Node 이벤트 루프를 붙잡아 프로세스가 스스로 끝나지 않으므로 `render.mjs`는 마지막에 `process.exit(code)`를 호출하고, 테스트는 `node --test --test-force-exit`로 돌린다.
- 컴파일 옵션: `layout: "elk"`, `sketch: false`, `pad: 20`, `noXMLTag: true`.
- 실패한 파일은 이름과 오류를 출력하고 마지막에 exit 1.

**`check.mjs`.** 다음을 검사하고 하나라도 실패하면 exit 1.

1. 모든 `day*/README.md`에 4절의 H2 제목 9개가 순서대로 있다(마지막 일차는 "다음 날 예고" 생략 허용).
2. README가 참조하는 상대 링크와 이미지 파일이 존재한다.
3. `diagrams/*.d2`마다 짝이 되는 `.svg`가 있고, `.svg` 안의 `d2-source-sha256` 주석이 현재 소스(import를 펼친 것)의 해시와 같다(다르면 "stale").
4. 본문의 코드 위치 표기 `` `경로:시작-끝` ``이 실제 파일을 가리키고 줄 범위가 파일 길이 안에 있다.
5. mermaid 코드 펜스가 없다.
6. 로드맵 README에 `days.json` 항목 수만큼 일차 행이 있고, 링크가 걸린 일차는 모두 존재하는 폴더를 가리킨다. (로드맵은 폴더가 있는 일차에만 링크를 걸고, 아직 없는 일차는 링크 없이 나열한다.)
7. 골격의 미작성 표시 `(작성 필요)`가 본문에 남아 있지 않다. (`scaffold.mjs`가 만든 골격의 빈칸 표시. `roadmap.mjs`도 이 문자열이 없는 일차만 완료로 센다.)
8. 렌더된 `.svg`의 너비가 1200px 이하다(sequence는 1400px).
9. 코드 발췌가 바로 앞에서 인용한 줄 범위와 정확히 일치한다.
10. 펜스 바깥의 각 줄은 백틱(`` ` ``) 개수가 짝수다(홀수면 코드 스팬이 안 닫혀 표가 깨진 것). 표 안에서 오류 문구를 인용할 때 특히 자주 깨진다(2026-09-12 Day 6 문제 해결 표에서 발견).
11. 코드 위치 인용에 파일 경로가 들어 있다(줄 번호만 남은 `:12-15` 형태는 오류). 펜스 밖에서 같은 줄이 소스 파일을 언급할 때만 검사한다(슬라이스·시각 표기 오탐 방지).
12. 더 해보기의 줄 번호 인용은 백틱 안에 파일 경로까지 들어 있다(서술문 속 "29행의 …"는 제외).
13. 코드 위치 인용이 저장소 밖(`.venv/`, `site-packages/`)을 가리키지 않는다. 서드파티 패키지 내부는 "소스로 확인"으로 적고 패키지와 버전을 밝힌다(2026-09-21 Day 2·12·13 병합 후 발견 — 다른 머신의 `.venv` 경로가 인용에 그대로 남아 있었다).
14. `uv run` 명령에는 모두 `--no-project`가 붙어 있다. 이 저장소는 루트에 `pyproject.toml`과 `uv.lock`이 있어 uv가 루트를 프로젝트로 인식하므로, 이 플래그 없이 `uv run`을 쓰면 독자가 앱 폴더에 만든 가상환경이 아니라 루트 환경이 쓰인다(2026-09-21 Day 1~17 전체에서 발견 — Day 18만 처음부터 이 플래그를 붙이고 있었다). 검사는 셸 펜스(bash, sh, powershell) 안쪽 명령만 본다. 태그 없는 펜스는 실패를 보여주는 시연일 수 있으므로 그곳의 미표시 `uv run`은 문서가 독자를 실수하게 만들지 않는 이상 보고되지 않는다.
15. 다이어그램에 쓰인 글자가 모두 임베드 폰트(`fonts/coverage.txt`)에 있다.
16. 렌더된 `.svg`의 높이가 1000px 이하다(sequence는 1500px). `_tools/height-exceptions.json`에 적힌 날의 overview·step은 거기 적힌 높이까지.
17. 연결선이 자기 양 끝이 아닌 잎 도형을 가로지르지 않는다.
18. 종횡비를 지키는 아이콘이 그리드 칸에 맞춰 늘어나지 않았다(높이 200px 이하, 사람은 폭도 200px 이하).
19. 단계 공개 불변식 넷을 지킨다 — stepN의 노드 id 집합이 overview와 같고(더 있거나 빠지면 오류), 클래스가 `-todo`로 끝나는 노드 수가 이전 step보다 늘지 않으며, 마지막 step에는 `-todo` 노드가 없고, `-todo`였던 노드가 다음 step에서 `-todo`를 벗어나면 그 step에서 `-new`로 끝난다(처음 드러나는 단계는 주황으로 — 평상 → `-new` 재강조는 관례이므로 막지 않는다).
20. 서로 다른 두 연결선이 같은 직선 위에서 겹치지 않는다(§5 화살표 규칙).
21. 선이 자기 라벨이 아닌 다른 화살표의 라벨이나 묶음 제목을 지나지 않는다(§5). sequence의 수명선도 선이다 — 긴 수명선이 메시지 라벨 뒤를 지나는 것도 걸린다(표본은 선 길이 1px마다, 2026-09-28).
22. 줄인 라벨 상자가 잎 도형이나 다른 라벨과 겹치지 않는다(§5).
23. `sequence`가 아닌 그림에서, 곧은 화살표는 수평·수직 한 줄일 때만 쓰고 비스듬한 화살표는 없다(§5).

실행: `cd docs/tutorials/_tools && npm install && npm run render && npm run check`.

## 7. 제작 순서와 커밋 규칙

1. **스캐폴딩.** 로드맵 README, `_tools` 일체, Day 1 완성본을 만들고 렌더·검사를 통과시킨 뒤 커밋한다. 도구는 작업 단위마다 따로 커밋해도 된다. 마지막 커밋 메시지: `docs(tutorials): scaffold 133-day series and Day 1`.
2. **검토.** 사용자가 Day 1의 톤, 깊이, 그림 스타일을 보고 조정 사항을 준다. 조정을 템플릿과 테마에 반영한 뒤 확장한다.
3. **볼륨 제작.** 볼륨 1부터 순서대로. 볼륨마다 커밋 하나. 메시지: `docs(tutorials): Volume {n} {볼륨명}, Day {a}-{b}`. 큰 볼륨(21일)은 중간 커밋을 허용한다.
4. **진도 기록.** 로드맵 README의 체크박스를 완료된 일차만큼 채운다. 새 세션은 로드맵과 이 문서를 먼저 읽고 이어간다.
5. **푸시.** 사용자가 요청할 때만 `git push origin main`.

## 8. 검증 (완료 기준)

일차 하나를 "완료"라고 부르려면 아래가 모두 그 시점에 실제로 확인되어야 한다.

- `npm run render`가 exit 0으로 끝나고 `.d2`마다 `.svg`가 있다.
- `npm run check`가 exit 0.
- 문서의 모든 명령은 앱의 README, `requirements.txt`, 실제 엔트리 파일과 대조했다(파일명과 경로가 존재함을 확인).
- API 키가 필요한 앱은 실행하지 않는다. 키 없이 가능한 확인(의존성 설치, `python -m py_compile`, `--help`)만 실행하고 그 결과를 문서의 "확인" 항목에 반영한다.

볼륨 하나를 완료하려면 추가로:

- 그 볼륨의 SVG 중 최소 3장을 브라우저로 열어 배치, 라벨 겹침, 한글 렌더링을 눈으로 확인한다.
- 로드맵 README의 해당 볼륨 체크박스와 링크를 갱신한다.

## 9. 위험과 대응

| 위험 | 대응 |
|---|---|
| upstream 동기화로 앱 코드가 바뀌어 줄 번호 참조가 어긋남 | `check.mjs`가 줄 범위 초과를 잡는다. 동기화 후에는 `npm run sync-audit`와 `npm run check`를 돌리고 어긋난 참조를 고친다(절차: 루트 `UPSTREAM_SYNC.md`). 코드 발췌는 줄 번호보다 함수·변수 이름을 기준으로 설명해 어긋나도 찾을 수 있게 한다 |
| 일부 앱이 폐기된 라이브러리 API를 쓰거나 현재 실행되지 않음 | 고치지 않고 "문제 해결" 절에 증상과 우회법을 적는다. 문서 상단 난이도 옆에 ⚠ 표시 |
| 대형 앱(수천~수만 줄)은 하루 분량을 넘음 | 핵심 파일과 요청 경로 하나만 다루고 나머지는 컴포넌트 표에 역할만 적는다 |
| D2 JS 렌더러의 import 처리 불확실 | render.mjs가 import를 텍스트로 펼치므로 렌더러의 import 지원에 의존하지 않는다(6절) |
| 다이어그램 수가 많아(약 900장) 일관성이 무너짐 | 정해진 테마 클래스 15개만 사용, `check.mjs`가 파일 세트 누락을 잡음, 볼륨마다 육안 표본 검사 |
| D2 렌더러 프로세스가 끝나지 않아 자동화가 멈춤 | 렌더 스크립트는 `process.exit`, 테스트는 `--test-force-exit`, 출력은 파이프 대신 파일로 |
| API 비용 | 문서에 대략치를 적고 로컬 모델 대안이 있는 앱은 함께 안내 |

## 부록 A. 전체 일정 (172일)

일차 번호와 폴더명은 여기서 고정한다. 코드 규모는 정렬 근거로 쓴 `.py/.ts/.tsx/.js/.jsx` 줄 수 합계다.
이 표는 `docs/tutorials/_tools/days.json`에서 생성한다 — 둘이 어긋나면 `days.json`이 옳다.

### 볼륨 1. 🌱 Starter AI Agents (Day 1–13, 13일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 001 | 📊 xAI Finance Agent | `starter_ai_agents/xai_finance_agent` | `day001-xai-finance-agent` | 134 |
| 002 | 🕸️ Web Scraping AI Agent | `starter_ai_agents/web_scraping_ai_agent` | `day002-web-scraping-ai-agent` | 272 |
| 003 | 🎙️ AI Blog to Podcast Agent | `starter_ai_agents/ai_blog_to_podcast_agent` | `day003-ai-blog-to-podcast-agent` | 86 |
| 004 | 🎵 AI Music Generator Agent | `starter_ai_agents/ai_music_generator_agent` | `day004-ai-music-generator-agent` | 93 |
| 005 | 🔄 Mixture of Agents | `starter_ai_agents/mixture_of_agents` | `day005-mixture-of-agents` | 103 |
| 006 | 📊 AI Data Analysis Agent | `starter_ai_agents/ai_data_analysis_agent` | `day006-ai-data-analysis-agent` | 121 |
| 007 | 😂 AI Meme Generator Agent (Browser) | `starter_ai_agents/ai_meme_generator_agent_browseruse` | `day007-ai-meme-generator-agent-browseruse` | 138 |
| 008 | 🩻 AI Medical Imaging Agent | `starter_ai_agents/ai_medical_imaging_agent` | `day008-ai-medical-imaging-agent` | 157 |
| 009 | ✨ Gemini Multimodal Agent | `starter_ai_agents/multimodal_ai_agent` | `day009-multimodal-ai-agent` | 167 |
| 010 | 💸 AI x402 Paying Agent | `starter_ai_agents/ai_x402_paying_agent` | `day010-ai-x402-paying-agent` | 255 |
| 011 | ❤️‍🩹 AI Breakup Recovery Agent | `starter_ai_agents/ai_breakup_recovery_agent` | `day011-ai-breakup-recovery-agent` | 282 |
| 012 | 🛫 AI Travel Agent (Local & Cloud) | `starter_ai_agents/ai_travel_agent` | `day012-ai-travel-agent` | 312 |
| 013 | 🔍 OpenAI Research Agent | `starter_ai_agents/openai_research_agent` | `day013-openai-research-agent` | 331 |

### 볼륨 2. 🧑‍🏫 Crash Courses (Day 14–34, 21일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 014 | Google ADK Crash Course · 1_starter_agent | `ai_agent_framework_crash_course/google_adk_crash_course/1_starter_agent` | `day014-adk-1-starter-agent` | 27 |
| 015 | Google ADK Crash Course · 2_model_agnostic_agent | `ai_agent_framework_crash_course/google_adk_crash_course/2_model_agnostic_agent` | `day015-adk-2-model-agnostic-agent` | 76 |
| 016 | Google ADK Crash Course · 3_structured_output_agent | `ai_agent_framework_crash_course/google_adk_crash_course/3_structured_output_agent` | `day016-adk-3-structured-output-agent` | 77 |
| 017 | Google ADK Crash Course · 4_tool_using_agent | `ai_agent_framework_crash_course/google_adk_crash_course/4_tool_using_agent` | `day017-adk-4-tool-using-agent` | 1367 |
| 018 | Google ADK Crash Course · 5_memory_agent | `ai_agent_framework_crash_course/google_adk_crash_course/5_memory_agent` | `day018-adk-5-memory-agent` | 276 |
| 019 | Google ADK Crash Course · 6_callbacks | `ai_agent_framework_crash_course/google_adk_crash_course/6_callbacks` | `day019-adk-6-callbacks` | 890 |
| 020 | Google ADK Crash Course · 7_plugins | `ai_agent_framework_crash_course/google_adk_crash_course/7_plugins` | `day020-adk-7-plugins` | 169 |
| 021 | Google ADK Crash Course · 8_simple_multi_agent | `ai_agent_framework_crash_course/google_adk_crash_course/8_simple_multi_agent` | `day021-adk-8-simple-multi-agent` | 88 |
| 022 | Google ADK Crash Course · 9_multi_agent_patterns | `ai_agent_framework_crash_course/google_adk_crash_course/9_multi_agent_patterns` | `day022-adk-9-multi-agent-patterns` | 745 |
| 023 | Google ADK Crash Course · adk_yaml_examples | `ai_agent_framework_crash_course/google_adk_crash_course/adk_yaml_examples` | `day023-adk-10-adk-yaml-examples` | 1 |
| 024 | OpenAI Agents SDK Crash Course · 1_starter_agent | `ai_agent_framework_crash_course/openai_sdk_crash_course/1_starter_agent` | `day024-openai-sdk-1-starter-agent` | 215 |
| 025 | OpenAI Agents SDK Crash Course · 2_structured_output_agent | `ai_agent_framework_crash_course/openai_sdk_crash_course/2_structured_output_agent` | `day025-openai-sdk-2-structured-output-agent` | 597 |
| 026 | OpenAI Agents SDK Crash Course · 3_tool_using_agent | `ai_agent_framework_crash_course/openai_sdk_crash_course/3_tool_using_agent` | `day026-openai-sdk-3-tool-using-agent` | 405 |
| 027 | OpenAI Agents SDK Crash Course · 4_running_agents | `ai_agent_framework_crash_course/openai_sdk_crash_course/4_running_agents` | `day027-openai-sdk-4-running-agents` | 1022 |
| 028 | OpenAI Agents SDK Crash Course · 5_context_management | `ai_agent_framework_crash_course/openai_sdk_crash_course/5_context_management` | `day028-openai-sdk-5-context-management` | 83 |
| 029 | OpenAI Agents SDK Crash Course · 6_guardrails_validation | `ai_agent_framework_crash_course/openai_sdk_crash_course/6_guardrails_validation` | `day029-openai-sdk-6-guardrails-validation` | 157 |
| 030 | OpenAI Agents SDK Crash Course · 7_sessions | `ai_agent_framework_crash_course/openai_sdk_crash_course/7_sessions` | `day030-openai-sdk-7-sessions` | 904 |
| 031 | OpenAI Agents SDK Crash Course · 8_handoffs_delegation | `ai_agent_framework_crash_course/openai_sdk_crash_course/8_handoffs_delegation` | `day031-openai-sdk-8-handoffs-delegation` | 302 |
| 032 | OpenAI Agents SDK Crash Course · 9_multi_agent_orchestration | `ai_agent_framework_crash_course/openai_sdk_crash_course/9_multi_agent_orchestration` | `day032-openai-sdk-9-multi-agent-orchestration` | 884 |
| 033 | OpenAI Agents SDK Crash Course · 10_tracing_observability | `ai_agent_framework_crash_course/openai_sdk_crash_course/10_tracing_observability` | `day033-openai-sdk-10-tracing-observability` | 642 |
| 034 | OpenAI Agents SDK Crash Course · 11_voice | `ai_agent_framework_crash_course/openai_sdk_crash_course/11_voice` | `day034-openai-sdk-11-voice` | 1056 |

### 볼륨 3. 🌱 Starter AI Agents (추가분) (Day 35–38, 4일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 035 | 📊 AI Data Visualization Agent | `starter_ai_agents/ai_data_visualisation_agent` | `day035-ai-data-visualisation-agent` | 182 |
| 036 | 🛡️ Life Insurance Coverage Advisor Agent | `starter_ai_agents/ai_life_insurance_advisor_agent` | `day036-ai-life-insurance-advisor-agent` | 414 |
| 037 | AI Reasoning Agent | `starter_ai_agents/ai_reasoning_agent` | `day037-ai-reasoning-agent` | 31 |
| 038 | 📈 AI Startup Trend Analysis Agent | `starter_ai_agents/ai_startup_trend_analysis_agent` | `day038-ai-startup-trend-analysis-agent` | 78 |

### 볼륨 4. 💬 Chat with X (Day 39–46, 8일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 039 | 📝 Chat with Substack | `advanced_llm_apps/chat_with_X_tutorials/chat_with_substack` | `day039-chat-with-substack` | 41 |
| 040 | 📚 Chat with Research Papers (ArXiv) (GPT & Llama3) | `advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers` | `day040-chat-with-research-papers` | 54 |
| 041 | 💬 Chat with GitHub (GPT & Llama3) | `advanced_llm_apps/chat_with_X_tutorials/chat_with_github` | `day041-chat-with-github` | 108 |
| 042 | 📄 Chat with PDF (GPT & Llama3) | `advanced_llm_apps/chat_with_X_tutorials/chat_with_pdf` | `day042-chat-with-pdf` | 148 |
| 043 | 📽️ Chat with YouTube Videos | `advanced_llm_apps/chat_with_X_tutorials/chat_with_youtube_videos` | `day043-chat-with-youtube-videos` | 354 |
| 044 | 📨 Chat with Gmail | `advanced_llm_apps/chat_with_X_tutorials/chat_with_gmail` | `day044-chat-with-gmail` | 40 |
| 045 | Streaming AI Chatbot | `advanced_llm_apps/chat_with_X_tutorials/streaming_ai_chatbot` | `day045-streaming-ai-chatbot` | 199 |
| 046 | ✨ The Magician IA Reader: AI-Powered NLP & Tarot Insights ✨ | `advanced_llm_apps/chat-with-tarots` | `day046-chat-with-tarots` | 216 |

### 볼륨 5. 📀 RAG (Day 47–70, 24일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 047 | 🦙 Local RAG Agent | `rag_tutorials/local_rag_agent` | `day047-local-rag-agent` | 42 |
| 048 | 🔄 Llama 3.1 Local RAG | `rag_tutorials/llama3.1_local_rag` | `day048-llama3.1-local-rag` | 80 |
| 049 | 🔍 Autonomous RAG | `rag_tutorials/autonomous_rag` | `day049-autonomous-rag` | 144 |
| 050 | 🔥 Agentic RAG with Embedding Gemma | `rag_tutorials/agentic_rag_embedding_gemma` | `day050-agentic-rag-embedding-gemma` | 151 |
| 051 | 🧩 RAG-as-a-Service | `rag_tutorials/rag-as-a-service` | `day051-rag-as-a-service` | 190 |
| 052 | ⛓️ Basic RAG Chain | `rag_tutorials/rag_chain` | `day052-rag-chain` | 200 |
| 053 | 👀 Hybrid Search RAG (Cloud) | `rag_tutorials/hybrid_search_rag` | `day053-hybrid-search-rag` | 215 |
| 054 | 🧐 Agentic RAG with Reasoning | `rag_tutorials/agentic_rag_with_reasoning` | `day054-agentic-rag-with-reasoning` | 251 |
| 055 | 🖥️ Local Hybrid Search RAG | `rag_tutorials/local_hybrid_search_rag` | `day055-local-hybrid-search-rag` | 257 |
| 056 | 🩺 RAG Failure Diagnostics Clinic | `rag_tutorials/rag_failure_diagnostics_clinic` | `day056-rag-failure-diagnostics-clinic` | 299 |
| 057 | ✨ RAG Agent with Cohere | `rag_tutorials/rag_agent_cohere` | `day057-rag-agent-cohere` | 319 |
| 058 | 🔄 Contextual AI RAG Agent | `rag_tutorials/contextualai_rag_agent` | `day058-contextualai-rag-agent` | 328 |
| 059 | 📰 AI Blog Search (RAG) | `rag_tutorials/ai_blog_search` | `day059-ai-blog-search` | 383 |
| 060 | 📠 RAG with Database Routing | `rag_tutorials/rag_database_routing` | `day060-rag-database-routing` | 387 |
| 061 | 🔄 Corrective RAG (CRAG) | `rag_tutorials/corrective_rag` | `day061-corrective-rag` | 468 |
| 062 | 🤔 Gemini Agentic RAG | `rag_tutorials/gemini_agentic_rag` | `day062-gemini-agentic-rag` | 476 |
| 063 | 🕸️ Knowledge Graph RAG with Citations | `rag_tutorials/knowledge_graph_rag_citations` | `day063-knowledge-graph-rag-citations` | 524 |
| 064 | 🐋 Deepseek Local RAG Agent | `rag_tutorials/deepseek_local_rag_agent` | `day064-deepseek-local-rag-agent` | 526 |
| 065 | 🖼️ Vision RAG | `rag_tutorials/vision_rag` | `day065-vision-rag` | 554 |
| 066 | 📎 Typed Agentic RAG with Pydantic AI | `rag_tutorials/agentic_typed_rag_pydanticai` | `day066-agentic-typed-rag-pydanticai` | 1225 |
| 067 | 🧬 Multimodal Agentic RAG | `rag_tutorials/multimodal_agentic_rag` | `day067-multimodal-agentic-rag` | 1609 |
| 068 | 🧠 Agentic RAG with GPT-5 | `rag_tutorials/agentic_rag_gpt5` | `day068-agentic-rag-gpt5` | 217 |
| 069 | 🧠 Math Tutor Agent – Agentic RAG with Feedback Loop | `rag_tutorials/agentic_rag_math_agent` | `day069-agentic-rag-math-agent` | 505 |
| 070 | 🐋 Qwen 3 Local RAG Reasoning Agent | `rag_tutorials/qwen_local_rag` | `day070-qwen-local-rag` | 522 |

### 볼륨 6. 💾 LLM Apps with Memory (Day 71–77, 7일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 071 | 💬 Llama3 Stateful Chat | `advanced_llm_apps/llm_apps_with_memory_tutorials/llama3_stateful_chat` | `day071-llama3-stateful-chat` | 37 |
| 072 | 💾 AI ArXiv Agent with Memory | `advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory` | `day072-ai-arxiv-agent-memory` | 65 |
| 073 | 📝 LLM App with Personalized Memory | `advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory` | `day073-llm-app-personalized-memory` | 75 |
| 074 | 🧠 Multi-LLM Application with Shared Memory | `advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory` | `day074-multi-llm-memory` | 94 |
| 075 | 🛩️ AI Travel Agent with Memory | `advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory` | `day075-ai-travel-agent-memory` | 101 |
| 076 | 🗄️ Local ChatGPT Clone with Memory | `advanced_llm_apps/llm_apps_with_memory_tutorials/local_chatgpt_with_memory` | `day076-local-chatgpt-with-memory` | 137 |
| 077 | 🎯 AI Career Coach with Memory (ADK Multi-Agent) | `advanced_llm_apps/llm_apps_with_memory_tutorials/adk_career_coach_agent_memory` | `day077-adk-career-coach-agent-memory` | 312 |

### 볼륨 7. 🚀 Advanced AI Agents (Day 78–111, 34일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 078 | 📈 AI Investment Agent | `advanced_ai_agents/single_agent_apps/ai_investment_agent` | `day078-ai-investment-agent` | 27 |
| 079 | 🎬 AI Movie Production Agent | `advanced_ai_agents/single_agent_apps/ai_movie_production_agent` | `day079-ai-movie-production-agent` | 85 |
| 080 | 🧬 AI Self-Evolving Agent | `advanced_ai_agents/multi_agent_apps/ai_self_evolving_agent` | `day080-ai-self-evolving-agent` | 86 |
| 081 | 🗞️ AI Journalist Agent | `advanced_ai_agents/single_agent_apps/ai_journalist_agent` | `day081-ai-journalist-agent` | 92 |
| 082 | 🔬 AI Research Planner & Executor (Google Interactions API) | `advanced_ai_agents/single_agent_apps/research_agent_gemini_interaction_api` | `day082-research-agent-gemini-interaction-api` | 103 |
| 083 | 🔍 AI Deep Research Agent | `advanced_ai_agents/single_agent_apps/ai_deep_research_agent` | `day083-ai-deep-research-agent` | 185 |
| 084 | 📑 AI Meeting Agent | `advanced_ai_agents/single_agent_apps/ai_meeting_agent` | `day084-ai-meeting-agent` | 186 |
| 085 | 🧠 AI Mental Wellbeing Agent | `advanced_ai_agents/multi_agent_apps/ai_mental_wellbeing_agent` | `day085-ai-mental-wellbeing-agent` | 226 |
| 086 | 🏋️‍♂️ AI Health & Fitness Agent | `advanced_ai_agents/single_agent_apps/ai_health_fitness_agent` | `day086-ai-health-fitness-agent` | 245 |
| 087 | 🏗️ AI System Architect Agent | `advanced_ai_agents/single_agent_apps/ai_system_architect_r1` | `day087-ai-system-architect-r1` | 318 |
| 088 | 🤝 AI Consultant Agent | `advanced_ai_agents/single_agent_apps/ai_consultant_agent` | `day088-ai-consultant-agent` | 320 |
| 089 | 🚀 AI Product Launch Intelligence Agent | `advanced_ai_agents/multi_agent_apps/product_launch_intelligence_agent` | `day089-product-launch-intelligence-agent` | 483 |
| 090 | 🛡️ Trust-Gated Multi-Agent Research Team | `advanced_ai_agents/multi_agent_apps/trust_gated_agent_team` | `day090-trust-gated-agent-team` | 651 |
| 091 | 👨🏻‍💼 AI Sales Intelligence Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_sales_intelligence_agent_team` | `day091-ai-sales-intelligence-agent-team` | 656 |
| 092 | 📊 AI VC Due Diligence Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_vc_due_diligence_agent_team` | `day092-ai-vc-due-diligence-agent-team` | 671 |
| 093 | 🔍 AI Fraud Investigation Agent | `advanced_ai_agents/single_agent_apps/ai_fraud_investigation_agent` | `day093-ai-fraud-investigation-agent` | 935 |
| 094 | 💰 AI Financial Coach Agent | `advanced_ai_agents/multi_agent_apps/ai_financial_coach_agent` | `day094-ai-financial-coach-agent` | 968 |
| 095 | 🏚️ 🍌 AI Home Renovation Agent with Nano Banana Pro | `advanced_ai_agents/multi_agent_apps/ai_home_renovation_agent` | `day095-ai-home-renovation-agent` | 1076 |
| 096 | 🧠 DevPulse AI - Multi-Agent Signal Intelligence | `advanced_ai_agents/multi_agent_apps/devpulse_ai` | `day096-devpulse-ai` | 1519 |
| 097 | 📡 Earnings Call Analyst Agent | `advanced_ai_agents/single_agent_apps/earnings_call_analyst_agent` | `day097-earnings-call-analyst-agent` | 2277 |
| 098 | 🎧 AI Social Media News and Podcast Agent | `advanced_ai_agents/multi_agent_apps/ai_news_and_podcast_agents` | `day098-ai-news-and-podcast-agents` | 32492 |
| 099 | 🛡️ AI Agent Governance - Policy-Based Sandboxing | `advanced_ai_agents/single_agent_apps/ai_agent_governance` | `day099-ai-agent-governance` | 613 |
| 100 | 🛒 AI Customer Support Agent with Memory | `advanced_ai_agents/single_agent_apps/ai_customer_support_agent` | `day100-ai-customer-support-agent` | 206 |
| 101 | 🚀 AI Email GTM Reachout Agent | `advanced_ai_agents/single_agent_apps/ai_email_gtm_reachout_agent` | `day101-ai-email-gtm-reachout-agent` | 1097 |
| 102 | 💰 AI Personal Finance Planner | `advanced_ai_agents/single_agent_apps/ai_personal_finance_agent` | `day102-ai-personal-finance-agent` | 68 |
| 103 | 🍽️ AI Recipe & Meal Planning Agent | `advanced_ai_agents/single_agent_apps/ai_recipe_meal_planning_agent` | `day103-ai-recipe-meal-planning-agent` | 376 |
| 104 | 🔥 AI Startup Insight with Firecrawl FIRE-1 Agent | `advanced_ai_agents/single_agent_apps/ai_startup_insight_fire1_agent` | `day104-ai-startup-insight-fire1-agent` | 267 |
| 105 | 🌍 AQI Analysis Agent | `advanced_ai_agents/multi_agent_apps/ai_aqi_analysis_agent` | `day105-ai-aqi-analysis-agent` | 539 |
| 106 | ⚡ Codebase Migration & Refactor Planner (LangGraph) | `advanced_ai_agents/multi_agent_apps/ai_codebase_migration_agent` | `day106-ai-codebase-migration-agent` | 1007 |
| 107 | 🔍 AI Domain Deep Research Agent | `advanced_ai_agents/multi_agent_apps/ai_domain_deep_research_agent` | `day107-ai-domain-deep-research-agent` | 273 |
| 108 | AI Email GTM Outreach Agent | `advanced_ai_agents/multi_agent_apps/ai_email_gtm_outreach_agent` | `day108-ai-email-gtm-outreach-agent` | 360 |
| 109 | AI Speech Trainer Agent | `advanced_ai_agents/multi_agent_apps/ai_speech_trainer_agent` | `day109-ai-speech-trainer-agent` | 908 |
| 110 | 📰 Multi-Agent AI Researcher | `advanced_ai_agents/multi_agent_apps/multi_agent_researcher` | `day110-multi-agent-researcher` | 125 |
| 111 | 🤝 Multi-Agent Trust Layer - Secure Agent-to-Agent Communication | `advanced_ai_agents/multi_agent_apps/multi_agent_trust_layer` | `day111-multi-agent-trust-layer` | 793 |

### 볼륨 8. 🤝 Multi-agent Teams (Day 112–126, 15일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 112 | 💲 AI Finance Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_finance_agent_team` | `day112-ai-finance-agent-team` | 45 |
| 113 | 👨‍🏫 AI Teaching Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_teaching_agent_team` | `day113-ai-teaching-agent-team` | 207 |
| 114 | ✨ Multimodal Design Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_design_agent_team` | `day114-multimodal-design-agent-team` | 264 |
| 115 | 💻 Multimodal Coding Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_coding_agent_team` | `day115-multimodal-coding-agent-team` | 282 |
| 116 | 🎨 AI Game Design Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_game_design_agent_team` | `day116-ai-game-design-agent-team` | 290 |
| 117 | 🧲 AI Competitor Intelligence Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_competitor_intelligence_agent_team` | `day117-ai-competitor-intelligence-agent-team` | 343 |
| 118 | 👨‍💼 AI Services Agency | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_services_agency` | `day118-ai-services-agency` | 369 |
| 119 | 🧭 AG2 Adaptive Research Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ag2_adaptive_research_team` | `day119-ag2-adaptive-research-team` | 402 |
| 120 | 💼 AI Recruitment Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_recruitment_agent_team` | `day120-ai-recruitment-agent-team` | 522 |
| 121 | 👨‍⚖️ AI Legal Agent Team (Cloud & Local) | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_legal_agent_team` | `day121-ai-legal-agent-team` | 664 |
| 122 | 🎨 🍌 Multimodal UI/UX Feedback Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/multimodal_uiux_feedback_agent_team` | `day122-multimodal-uiux-feedback-agent-team` | 834 |
| 123 | 🏠 AI Real Estate Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_real_estate_agent_team` | `day123-ai-real-estate-agent-team` | 1665 |
| 124 | 🌏 AI Travel Planner Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_travel_planner_agent_team` | `day124-ai-travel-planner-agent-team` | 8081 |
| 125 | 🔍 AI SEO Audit Team | `advanced_ai_agents/multi_agent_apps/agent_teams/ai_seo_audit_team` | `day125-ai-seo-audit-team` | 357 |
| 126 | ⚖️ LLM Panel Agent Team | `advanced_ai_agents/multi_agent_apps/agent_teams/llm_panel_agent_team` | `day126-llm-panel-agent-team` | 267 |

### 볼륨 9. ♾️ MCP AI Agents (Day 127–133, 7일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 127 | 📑 Notion MCP Agent | `mcp_ai_agents/notion_mcp_agent` | `day127-notion-mcp-agent` | 124 |
| 128 | 🐙 GitHub MCP Agent | `mcp_ai_agents/github_mcp_agent` | `day128-github-mcp-agent` | 150 |
| 129 | ♾️ Browser MCP Agent | `mcp_ai_agents/browser_mcp_agent` | `day129-browser-mcp-agent` | 180 |
| 130 | 🔌 OpenAI Remote MCP Tool Bridge | `mcp_ai_agents/openai_remote_mcp_bridge` | `day130-openai-remote-mcp-bridge` | 269 |
| 131 | 🌍 AI Travel Planner MCP Agent | `mcp_ai_agents/ai_travel_planner_mcp_agent_team` | `day131-ai-travel-planner-mcp-agent-team` | 320 |
| 132 | 🔀 Multi-MCP Agent Router | `mcp_ai_agents/multi_mcp_agent_router` | `day132-multi-mcp-agent-router` | 371 |
| 133 | 🚀 Multi-MCP Intelligent Assistant | `mcp_ai_agents/multi_mcp_agent` | `day133-multi-mcp-agent` | 158 |

### 볼륨 10. 🎮 Autonomous Game-Playing (Day 134–136, 3일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 134 | ♜ AI Chess Agent | `advanced_ai_agents/autonomous_game_playing_agent_apps/ai_chess_agent` | `day134-ai-chess-agent` | 249 |
| 135 | 🎮 AI 3D Pygame Agent | `advanced_ai_agents/autonomous_game_playing_agent_apps/ai_3dpygame_r1` | `day135-ai-3dpygame-r1` | 272 |
| 136 | 🎲 AI Tic-Tac-Toe Agent | `advanced_ai_agents/autonomous_game_playing_agent_apps/ai_tic_tac_toe_agent` | `day136-ai-tic-tac-toe-agent` | 890 |

### 볼륨 11. 🗣️ Voice AI Agents (Day 137–140, 4일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 137 | 📞 Customer Support Voice Agent | `voice_ai_agents/customer_support_voice_agent` | `day137-customer-support-voice-agent` | 393 |
| 138 | 🔊 Voice RAG Agent (OpenAI SDK) | `voice_ai_agents/voice_rag_openaisdk` | `day138-voice-rag-openaisdk` | 401 |
| 139 | 🗣️ AI Audio Tour Agent | `voice_ai_agents/ai_audio_tour_agent` | `day139-ai-audio-tour-agent` | 695 |
| 140 | 🛡️ Insurance Claim Live Agent Team | `voice_ai_agents/insurance_claim_live_agent_team` | `day140-insurance-claim-live-agent-team` | 4571 |

### 볼륨 12. 🖼️ Generative UI (Day 141–147, 7일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 141 | 🔍 AI Deep Research Agent | `generative_ui_agents/ai-deep-research-agent` | `day141-genui-deep-research-agent` | 1606 |
| 142 | 🪙 AI Financial Coach Agent | `generative_ui_agents/ai-financial-coach-agent` | `day142-genui-financial-coach-agent` | 1846 |
| 143 | 🗂️ Generative UI Starter Project | `generative_ui_agents/generative-ui-starter-project` | `day143-genui-generative-ui-starter-project` | 2896 |
| 144 | 📊 AI Dashboard Canvas Agent | `generative_ui_agents/ai-dashboard-canvas-agent` | `day144-genui-dashboard-canvas-agent` | 3124 |
| 145 | ✈️ MCP Apps Generative UI Showcase | `generative_ui_agents/mcp-apps-generative-ui-showcase` | `day145-genui-mcp-apps-generative-ui-showcase` | 4352 |
| 146 | 🛠️ AI MCP App Builder | `generative_ui_agents/ai-mcp-app-builder` | `day146-genui-mcp-app-builder` | 7122 |
| 147 | 🎛️ AI Shadcn Component Generator | `generative_ui_agents/ai-shadcn-component-generator` | `day147-genui-shadcn-component-generator` | 7598 |

### 볼륨 13. 🛰️ Always-on Agents (Day 148–149, 2일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 148 | 📰 Always-on Hacker News Briefing Agent | `always_on_agents/always_on_hn_briefing_agent` | `day148-always-on-hn-briefing-agent` | 883 |
| 149 | 📡 Release Radar Agent | `always_on_agents/release_radar_agent` | `day149-release-radar-agent` | 1283 |

### 볼륨 14. 🎯 LLM Optimization (Day 150–151, 2일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 150 | 🧠 Headroom Context Optimization | `advanced_llm_apps/llm_optimization_tools/headroom_context_optimization` | `day150-headroom-context-optimization` | 203 |
| 151 | 🎯 Toonify Token Optimization | `advanced_llm_apps/llm_optimization_tools/toonify_token_optimization` | `day151-toonify-token-optimization` | 697 |

### 볼륨 15. 🔧 LLM Fine-tuning (Day 152–153, 2일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 152 | 🦙 Llama 3.2 Fine-tuning | `advanced_llm_apps/llm_finetuning_tutorials/llama3.2_finetuning` | `day152-llama3.2-finetuning` | 63 |
| 153 | 🦥 Gemma 3 Fine-tuning | `advanced_llm_apps/llm_finetuning_tutorials/gemma3_finetuning` | `day153-gemma3-finetuning` | 90 |

### 볼륨 16. 🧩 Agent Skills (Day 154–161, 8일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 154 | 🧠 Advisor Orchestrator Worker | `agent_skills/advisor-orchestrator-worker` | `day154-advisor-orchestrator-worker` | 0 |
| 155 | 🎙️ Thinking Out Loud | `agent_skills/thinking-out-loud` | `day155-thinking-out-loud` | 0 |
| 156 | 🏺 Commit Archaeologist | `agent_skills/commit-archaeologist` | `day156-commit-archaeologist` | 388 |
| 157 | 🩺 Dependency Doctor | `agent_skills/dependency-doctor` | `day157-dependency-doctor` | 485 |
| 158 | 🔭 Scope Creep Detector | `agent_skills/scope-creep-detector` | `day158-scope-creep-detector` | 528 |
| 159 | ⚰️ Project Graveyard | `agent_skills/project-graveyard` | `day159-project-graveyard` | 555 |
| 160 | 👁️ First Reader | `agent_skills/first-reader` | `day160-first-reader` | 1248 |
| 161 | ♾️ Self-Improving Agent Skills | `agent_skills/self-improving-agent-skills` | `day161-self-improving-agent-skills` | 2740 |

### 볼륨 17. 🔎 AI 브라우저 도구 (Day 162–163, 2일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 162 | 🪡 Needle - A New Way to Find | `advanced_llm_apps/needle` | `day162-needle` | 1545 |
| 163 | 🌀 Ripple - Change One Thing, Find What Else Needs to Change | `advanced_llm_apps/ripple` | `day163-ripple` | 1659 |

### 볼륨 18. 🧪 기타 LLM 앱 (Day 164–167, 4일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 164 | 🔄 GPT-OSS Advanced Critique & Improvement Loop | `advanced_llm_apps/gpt_oss_critique_improvement_loop` | `day164-gpt-oss-critique-improvement-loop` | 228 |
| 165 | 📄 Resume & Job Matcher | `advanced_llm_apps/resume_job_matcher` | `day165-resume-job-matcher` | 93 |
| 166 | ThinkPath Chatbot  🧠 | `advanced_llm_apps/thinkpath_chatbot_app` | `day166-thinkpath-chatbot-app` | 348 |
| 167 | Cursor Ai Experiments | `advanced_llm_apps/cursor_ai_experiments` | `day167-cursor-ai-experiments` | 323 |

### 볼륨 19. 🛠️ 독립 앱·도구 (Day 168–169, 2일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 168 | ✏️ Excaliflow - Hand-Drawn Diagrams with Live Animated Flows | `advanced_llm_apps/excaliflow` | `day168-excaliflow` | 1067 |
| 169 | 📺 Take Back Your TV | `advanced_llm_apps/take-back-your-tv` | `day169-take-back-your-tv` | 0 |

### 볼륨 20. 🧩 Agent Skills (추가분) (Day 170, 1일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 170 | 🧾 Notary | `agent_skills/notary` | `day170-notary` | 427 |

### 볼륨 21. 🔌 코딩 에이전트 플러그인 (Day 171, 1일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 171 | 🎬 Open Capture | `plugins/open-capture` | `day171-open-capture` | 0 (소스가 모두 `.mjs`라 이 셈법에 안 잡힘. `.mjs`는 18392줄) |

### 볼륨 22. ♾️ MCP AI Agents (추가분) (Day 172, 1일)

| Day | 앱 | 원본 경로 | 폴더 | 코드 규모(줄) |
|---|---|---|---|---|
| 172 | 📦 Dependency Upgrade Advisor | `mcp_ai_agents/dependency_upgrade_advisor` | `day172-dependency-upgrade-advisor` | 307 |
