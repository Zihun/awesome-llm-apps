# Day 168 · ✏️ Excaliflow - Hand-Drawn Diagrams with Live Animated Flows

> 볼륨 19 🛠️ 독립 앱·도구 · 난이도 ★☆☆ · 예상 소요 160분(앱은 작고 키도 없지만, 터미널 둘에서 가드를 직접 만들고 줄을 빼 가며 시험하고(줄 빼기 시험이 셋입니다), 서버를 띄워 curl로 열다섯 번 물어보고, 화면 소스 9,100줄에서 그림 그리는 길을 따라 읽는 데 시간이 듭니다) · API 비용 0원(이 문서는 AI 제안용 키를 하나도 정하지 않아 LLM도 외부 API도 부르지 않습니다) · 원본 앱: `advanced_llm_apps/excaliflow`

## 오늘 만들 것

원본 README의 새 절 "🛠️ Standalone Apps & Tools"에 들어 있는 손그림 다이어그램 도구를 따라 봅니다. 같은 절의 Needle과 Ripple은 [볼륨 17](../day162-needle/README.md)에서 이미 다뤘으니, 이 절에서 남은 앱이 Excaliflow입니다. 이 날은 2026-10-22의 upstream 동기화로 계획에 더해졌습니다. 같은 절에 나중에 들어온 Take Back Your TV는 다음 날(Day 169)에 다룹니다.

먼저 밝힐 것이 있습니다. **이 문서가 따라가는 앱의 기본 상태는 LLM을 부르지 않습니다.** 이 문서를 처음 쓴 시점(`7c2cadac`)의 앱에는 모델도 키도 아예 없었습니다. 원본은 이후 Tab으로 다음 노드를 제안하는 AI 기능을 더했고(`server.js`의 `/api/suggest-next`), Gemini·OpenAI·Anthropic·Ollama 키가 환경변수나 화면의 BYOK 칸에 있을 때만 그 서비스를 부릅니다. 이 문서는 키를 하나도 정하지 않았으므로 아래 모든 실험에서 LLM 호출은 없습니다. 앱은 AI 에이전트나 RAG 파이프라인 같은 구조를 Excalidraw 같은 손그림 캔버스에 그리고, 화살표 위로 알갱이가 흘러가게 하는 도구입니다. 구성은 `index.html` 9,161줄(화면, 그림 엔진, 애니메이션이 한 파일), `server.js` 372줄(Node 내장 모듈만 쓰는 정적 서버와 AI 제안 프록시), `verify.js` 695줄과 `test-ai-proxy.cjs` 67줄(`npm test`)입니다. `package.json`에 `dependencies`가 없습니다. 원본 폴더에는 MCP 앱(`mcp-app/`)도 생겼지만 이 문서는 다루지 않습니다. 원본 README의 "Standalone Web Studio" 쪽만 따라갑니다.

이 문서는 브라우저를 열지 않았고 `npm`도 돌리지 않았습니다. 서버와 시험은 `node`로 직접 돌렸고, 그림이 실제로 어떻게 보이는지, PNG와 영상이 실제로 어떻게 나오는지는 직접 보지 못했습니다. 그 부분은 소스로만 읽었다고 그때마다 적습니다. 원본이 `7c2cadac` 뒤로 크게 바뀌어(시작 템플릿 제거, 서버 기본 주소, 시험 열두 묶음 등) 이 문서를 최신 소스(`8d0e5935`)에 맞춰 고쳤습니다. 고친 뒤 Step 1~7의 명령을 새 실습 폴더에서 처음부터 순서대로 최신 소스로 다시 돌려 출력을 확인했고, 돌려 보지 못한 것은 그때마다 적었습니다. 알게 된 것은 여섯입니다.

1. 시험 열두 묶음은 `index.html`의 `<script>`를 정규식으로 뽑아 가짜 브라우저(`node:vm`) 안에서 돌립니다. 통과해도 진짜 브라우저의 동작은 보증되지 않습니다(Step 1).
2. 이 문서를 처음 쓸 때 `server.listen(PORT, …)`에는 주소가 없어서 `npm start`가 **모든 인터페이스에** 들었습니다. 원본이 이후 `HOST` 환경변수(기본 `127.0.0.1`)를 받도록 고쳐 지금은 기본이 루프백입니다. 그래도 이 문서는 가드로 `127.0.0.1`에만 듣게 했고, 듣기 시작한 뒤 실제로 묶인 주소를 다시 확인하게 했습니다(Step 2).
3. 서버는 폴더의 파일을 가리지 않고 내줍니다. `server.js`와 `package.json`은 물론, 가짜로 만든 `.env`도 나왔습니다. 폴더 밖 요청(`..`)은 403입니다. 그런데 `GET /%00` 한 번이면 서버가 예외로 끝납니다(Step 3).
4. 화면은 서버의 `/api/ai-status`를 한 번 묻고, AI 제안을 쓸 때만 제안 요청을 보냅니다. 그것 말고 바깥에 닿는 곳은 **글꼴 요청**입니다. README는 "zero dependencies"라고 하지만 화면은 실행 중에 제3자 서버 셋에서 글꼴을 받으니, npm 의존성이 없다는 뜻으로 읽어야 맞습니다(Step 4).
5. 손그림은 무작위가 아니라 요소가 가진 `seed`와 `versionNonce`가 정합니다. 둘이 같으면 같은 윤곽입니다. 도형을 옮기거나 크기를 바꾸면 `versionNonce`가 올라 윤곽이 다시 뽑히고, 저장했다 되살리면 1로 돌아가므로 손댄 도형은 다시 열면 모양이 바뀝니다(소스와 가짜 DOM 시험으로 확인, Step 5).
6. 흐름은 그래프를 넓이 우선으로 훑어 얻은 깊이로 시간차를 둡니다. 소스의 산수로는 4초 영상이 기본 속도에서 처음과 이어지지 않습니다(영상은 만들어 보지 않았습니다. Step 6·7).

![완성 아키텍처](diagrams/overview.svg)

위 그림은 묶음 사이의 관계를 보입니다. 묶음 안의 관계는 시험이 도는 길을 그린 [`extra-tests`](diagrams/extra-tests.svg)(Step 1)와 화면 안의 장면·저장 관계를 그린 [`extra-scene`](diagrams/extra-scene.svg)(Step 5·7)에 그렸고, 요청의 순서는 아래 "요청 한 건이 흐르는 과정"에 그렸습니다.

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| Node.js 18 이상 | 서버, 시험, 가드. `package.json`의 `engines`가 18 이상입니다. 이 문서는 24.12.0으로 확인했습니다 | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 참고 |
| bash(Git Bash), curl | 아래 명령 전부. **이 문서는 Windows의 Git Bash 기준입니다**(`cygpath`와 `netstat -ano`를 씁니다. macOS·Linux에서는 `LABW`를 `LAB`과 같은 경로로 두고, `netstat` 줄을 `lsof -iTCP:"$PORT" -sTCP:LISTEN`으로 바꿔야 하며 이 문서는 그렇게 돌려 보지 않았습니다) | Windows는 Git for Windows |
| git, 이 저장소의 클론 | 원본 폴더를 읽고 사본을 만듭니다 | `git clone https://github.com/Shubhamsaboo/awesome-llm-apps` |
| npm | **필요 없습니다.** 의존성도 설치 스크립트도 없습니다. `npm start`는 `node server.js`, `npm test`는 `node verify.js && node --test test-ai-proxy.cjs`일 뿐이라(`package.json:7-8`) 이 문서는 `node`를 바로 불렀습니다 | 없음 |
| 웹 브라우저 | 앱 화면을 진짜로 쓸 때만. **이 문서는 열지 않았습니다.** 열면 브라우저가 Step 4의 글꼴 주소들에 닿습니다 | 아무 최신 브라우저 |
| API 키 | **필요 없습니다.** | 없음 |

터미널은 둘을 씁니다. 터미널 A에서 서버를 띄우고, 나머지 명령은 터미널 B에서 칩니다. 두 터미널 모두 Step 1의 환경 파일을 불러옵니다.

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 정적 서버 | GET·HEAD만 받아 폴더의 파일을 내준다. 경로 밖 요청 403 | `advanced_llm_apps/excaliflow/server.js:306-362` |
| AI 제안 프록시 | `/api/ai-status`, `/api/suggest-next`. 키가 있을 때만 모델 서비스를 부른다 | `advanced_llm_apps/excaliflow/server.js:26-241`, `246-304` |
| 서버 시작 | `PORT`(기본 3000)와 `HOST`(기본 `127.0.0.1`)로 듣는다. 직접 실행했을 때만 | `advanced_llm_apps/excaliflow/server.js:5`, `365-370` |
| 장면 상태 | 요소·선택·확대·흐름 설정·탭·AI 설정을 한 객체에 | `advanced_llm_apps/excaliflow/index.html:1712-1771` |
| 손그림 엔진 | 씨앗 난수(`mulberry32`)로 윤곽·빗금 경로를 만들고 캐시 | `advanced_llm_apps/excaliflow/index.html:1680-2301` |
| 화살표 기하 | 도형 둘레 위 결합, 곡선·꺾임·직선 | `advanced_llm_apps/excaliflow/index.html:2303-2780` |
| 흐름 | 그래프 깊이, 알갱이 그리기, 노드 펄스 | `advanced_llm_apps/excaliflow/index.html:2782-2877`, `3166-3301` |
| AI 제안(Ghost Tab) | Tab으로 다음 노드 후보를 받아 흐린 노드로 보이고 Tab으로 받아들인다 | `advanced_llm_apps/excaliflow/index.html:4080-4822` |
| 내보내기 | 2배 PNG, 클립보드, 애니메이션 SVG, 4초 WebM | `advanced_llm_apps/excaliflow/index.html:6744-7237` |
| 탭·자동 저장 | `localStorage`, 탭 만들기·복제·닫기, JSON 가져오기·내보내기 | `advanced_llm_apps/excaliflow/index.html:7265-7885` |
| 그리기 루프 | 바뀐 층(정적·상호작용)만 다시 그리고, 알갱이가 도는 동안은 매 프레임 돈다 | `advanced_llm_apps/excaliflow/index.html:8890-9060` |
| 시험 | 가짜 브라우저 안에서 12묶음, 그리고 AI 프록시 시험 | `advanced_llm_apps/excaliflow/verify.js:1-695`, `advanced_llm_apps/excaliflow/test-ai-proxy.cjs:1-67` |
| 이 문서의 가드·확인 스크립트 | 루프백 가드, 서버 확인, 장면 확인 | 코드 없음(Step 1~2·5에서 직접 만듦) |

## 단계별 진행

### Step 1. 앱을 사본으로 두고 시험을 돌린다

**목적.** 원본에는 아무것도 쓰지 않고 사본에서 시험이 도는지 봅니다. 이 시험이 무엇을 시험하는지도 봅니다.

**할 일.** 저장소 루트에서 시작합니다. `LAB`은 저장소 밖의 새 폴더로 자기 경로로 바꿉니다. 블록은 `LAB`이 비었거나 자리 표시 값 그대로이거나 절대 경로가 아니거나 `.claude`·`.agents` 같은 에이전트 설정 폴더(또는 `CLAUDE_CONFIG_DIR`) 아래이면 폴더를 하나도 만들지 않고 멈춥니다(대소문자는 가리지 않습니다). 환경 파일은 HOME·USERPROFILE·CLAUDE_CONFIG_DIR·TEMP를 이 폴더로 돌리고, 프록시 변수를 지우고 `NO_PROXY`를 루프백으로 둡니다. Node 24의 `NODE_USE_ENV_PROXY`가 켜져 있으면 루프백 요청도 프록시로 갈 수 있기 때문입니다([Day 163](../day163-ripple/README.md) Step 1). 이후 블록에서 파일을 만드는 줄은 모두 `"${LAB:?}/…"` 절대 경로로 씁니다.

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d168-lab          # 저장소 밖의 새 폴더(자기 절대 경로로 바꾼다)
_ok=1; _n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
case "$LAB" in ""|/path/to/*) echo "LAB을 자기 경로로 바꾸세요"; _ok=0 ;; esac
case "$LAB" in /*|[A-Za-z]:[/\\]*) ;; *) echo "LAB은 절대 경로여야 합니다: $LAB"; _ok=0 ;; esac
case "$(_n "$LAB")/" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $LAB"; _ok=0 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  _c=$(_n "$CLAUDE_CONFIG_DIR")
  case "$(_n "$LAB")/" in "${_c%/}"/*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; _ok=0 ;; esac
fi
[ "$_ok" = 1 ] && mkdir -p "$LAB/home" "$LAB/tmp" "$LAB/work" && cat > "$LAB/env.sh" <<'EOF'
# Day 168 작업 셸의 환경. 이 문서의 모든 명령은 이 파일을 불러온 셸에서 돌린다.
: "${REPO:?REPO를 먼저 정하세요}" "${LAB:?LAB을 먼저 정하세요}"
_n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
_lab=$(cd "$LAB" 2>/dev/null && pwd -P) || { echo "LAB 폴더가 없습니다: $LAB"; return 1; }
_low="$(_n "$_lab")/"
case "$_low" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $_lab"; return 1 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && _cfg=$(cd "$CLAUDE_CONFIG_DIR" 2>/dev/null && pwd -P); then
  _cfg="$(_n "$_cfg")/"
  case "$_low" in "$_cfg"*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; return 1 ;; esac
fi
export HOME="$LAB/home" USERPROFILE="$LAB/home" CLAUDE_CONFIG_DIR="$LAB/home/.claude"
export TEMP="$LAB/tmp" TMP="$LAB/tmp" TMPDIR="$LAB/tmp"
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost,::1 no_proxy=127.0.0.1,localhost,::1
export LABW=$(cygpath -m "$_lab")               # node에 넘기는 Windows 꼴 경로
export APP="$LAB/work/excaliflow" APPW="$LABW/work/excaliflow"
export PORT="${PORT:-47520}"                    # 이미 쓰는 프로그램이 있으면 PORT를 바꿔서 다시 불러온다
EOF
[ "$_ok" = 1 ] && source "$LAB/env.sh" && cd "$LAB/work"
```

앱 폴더를 사본으로 가져오고 시험을 돌립니다. `package.json`의 `test`는 `node verify.js`에 이어 `node --test test-ai-proxy.cjs`를 부릅니다. 이 문서는 앞쪽 `verify.js`만 돌립니다(`test-ai-proxy.cjs`는 아래에서 소스로만 읽습니다).

```bash
[ -e "${LAB:?}/work/excaliflow" ] || cp -r "${REPO:?}/advanced_llm_apps/excaliflow" "${LAB:?}/work/excaliflow"
ls -A "${LAB:?}/work/excaliflow"
cd "${LAB:?}/work/excaliflow" && node verify.js | cut -c1-57
```

![Step 1까지의 구성](diagrams/step1.svg)

**확인.** `ls -A`는 `.gitignore index.html mcp-app package.json README.md server.js test-ai-proxy.cjs verify.js`를 보여 주고, 시험은 다음과 같이 끝납니다.

> 아래 출력은 최신 소스(`8d0e5935`)의 `verify.js`를 사본에서 실제로 돌려 얻은 것입니다(각 줄은 57바이트에서 잘랐습니다). 이 문서를 처음 쓸 때(`7c2cadac`)는 여덟 묶음이었습니다.

```text
--- Excaliflow Automated Verification Suite ---
[PASS] 1. Zero syntax or runtime initialization errors (c
[PASS] 2. Zero-bleed analytical interior clipping & doubl
[PASS] 3. 1-click unselected arrow endpoint grabbing, per
[PASS] 4. Direct bound-arrow middle shaft drag + Straight
[PASS] 5. Font families (Hand/Sans/Code), Tool Lock (Q), 
[PASS] 6. Port-wire drag to empty canvas, no-op click und
[PASS] 7. Untrusted JSON import validation, Excalidraw ar
[PASS] 8. Multi-canvas tabs (create, switch, fork/duplica
[PASS] 9. 4 Studio Surfaces, Dot Grid (G), Pure Arrow Geo
[PASS] 10. Phase 2: Magnetic snap guides, Align/Distribut
[PASS] 11. Phase 3: Self-contained Animated SVG export (c
[PASS] 12. Phase 4: server.js AI proxy guards & Ghost Tab

ALL EXCALIFLOW VERIFICATION CHECKS PASSED SUCCESSFULLY!
```

이 시험이 도는 방식이 이 앱의 구조를 알려 줍니다. `verify.js:7-11`는 `index.html`에서 `<script>…</script>` 한 덩어리를 정규식으로 뽑고, `verify.js:89-136`의 가짜 `window`·`document`·`Path2D`·캔버스 안에서 `vm.runInContext`로 돌립니다. 그래서 시험은 화면 그림을 보지 않고 **함수를 직접 부릅니다**. 예를 들어 타원과 마름모의 빗금 점이 도형 안에 있는지 수식으로 따지고(2번), 화살표 끝점을 끌어 다른 도형에 다시 붙이고(3번), 가져오기 JSON에서 허용되지 않은 요소 종류가 걸러지는지(7번), 탭을 만들고 복제하고 `localStorage`에 저장했다 되살리는지(8번), 애니메이션 SVG 내보내기 문자열(11번), AI 제안 후보를 Tab으로 받는 상태 기계(12번)를 봅니다. 가짜로 만든 것이 캔버스와 DOM이어서, 이 시험이 통과해도 **진짜 브라우저에서 그림이 어떻게 보이는지는 보증되지 않습니다**. 7번은 서버도 시험합니다. `server.js`를 `require`해서(`require.main !== module`이라 듣기 시작은 하지 않습니다) 가짜 요청 객체를 `server.emit('request', …)`로 넣고 405·400·403·200을 확인합니다(`verify.js:433-462`). 12번은 같은 방식으로 `GET /api/ai-status`가 200이고 깨진 JSON이나 `sourceNode` 없는 본문이 400인지 봅니다(`verify.js:647-656`). 모델 서비스를 실제로 부르는 시험은 없습니다. 같은 일을 하는 `test-ai-proxy.cjs`는 `server.listen(0, '127.0.0.1')`로 진짜 포트를 열고 `fetch`를 가짜로 바꿔, Ollama 주소가 `[::1]`·`127.0.0.1`·`localhost`면 통과시키고 `[::]` 같은 다른 주소는 모델 서비스에 닿기 전에 502로 막는지 봅니다(`test-ai-proxy.cjs:6-67`). 이 문서는 그 파일을 돌리지 않았습니다. Step 3에서 `verify.js` 7번이 보는 것을 진짜 HTTP로 다시 확인합니다.

![시험이 도는 길](diagrams/extra-tests.svg)

### Step 2. 서버를 읽고, 가드 아래서 띄운다

**목적.** 서버가 어느 주소에 듣는지 소스로 확인하고, 독자의 컴퓨터를 바깥에 열지 않고 띄웁니다.

**읽기(소스로 확인).** `server.js`는 `http.createServer` 하나가 전부입니다(`243-363`). 이 문서를 처음 쓸 때는 이것이 정적 파일 서버뿐이었고, 지금은 맨 앞에 AI 제안용 두 길이 붙었습니다. `GET /api/ai-status`는 서버 환경변수에 모델 서비스 키가 있는지를 돌려주고(`246-254`), `POST /api/suggest-next`는 본문을 64KiB까지 받아(`26`, `71-103`) 선택한 노드 다음에 올 후보 셋을 모델 서비스에 묻습니다(`256-304`). 키는 서버의 `GEMINI_API_KEY`·`OPENAI_API_KEY`·`ANTHROPIC_API_KEY`나 `OLLAMA_BASE_URL`에서 찾고(`30-60`), 요청 본문의 `byok`로 화면에서 넘긴 값이 있으면 그것을 씁니다(`272-290`). 둘 다 없으면 503입니다(`292-295`). 이 문서는 키를 정하지 않았으므로 이 길은 소스로만 읽었고 부르지 않았습니다. 나머지는 예전과 같은 순서입니다. GET·HEAD가 아니면 405(`306-310`), 주소를 `decodeURIComponent`로 풀고 실패하면 400(`312-319`), `/`는 `index.html`로 바꾸고(`321`), 폴더 `ROOT`를 기준으로 `path.resolve`해서 `ROOT` 밖이면 403(`322-328`), `fs.stat`으로 파일이 아니면 404(`330-335`), 확장자로 콘텐츠 형식을 정해 `Cache-Control: no-cache`와 함께 내줍니다(`337-361`). 형식 표에 없는 확장자는 `application/octet-stream`입니다(`338`). 서버는 `require.main === module`일 때만 듣기 시작합니다(`365`). 이 조건 때문에 시험이 `require`해도 포트를 열지 않습니다.

듣는 줄은 이렇습니다.

```js
// advanced_llm_apps/excaliflow/server.js:5, 366-368
const PORT = Number(process.env.PORT) || 3000;
  const HOST = process.env.HOST || '127.0.0.1';
  server.listen(PORT, HOST, () => {
    console.log(`Excaliflow Studio running at http://${HOST === '0.0.0.0' ? 'localhost' : HOST}:${PORT}`);
```

이 문서를 처음 쓸 때의 `listen`에는 주소가 없었습니다(`server.listen(PORT, () => …)`). [Node 문서](https://nodejs.org/docs/latest-v24.x/api/net.html)는 `server.listen`의 `host`가 빠지면 "the server will accept connections on the unspecified IPv6 address (`::`) when IPv6 is available, or the unspecified IPv4 address (`0.0.0.0`) otherwise"라고 합니다. 그래서 그때의 `npm start`는 같은 네트워크의 다른 컴퓨터도 닿을 수 있는 모든 인터페이스에 들었습니다. 원본이 이후 `HOST` 환경변수를 받고 기본을 `127.0.0.1`로 두도록 고쳤습니다(`366-367`). 지금은 `HOST=0.0.0.0`처럼 일부러 정해야 바깥에 열립니다. 이 문서는 가드 없이 띄워서 이것을 확인하지는 않았고, 문서와 소스로 읽었습니다. 포트는 `PORT` 환경변수입니다(`5`). 그래도 가드는 남겨 둡니다. `HOST`를 잘못 정한 셸이나, 아래 `/%00`처럼 서버가 죽는 시험을 하는 동안 바깥을 확실히 닫아 두는 쪽이 안전하기 때문입니다.

**할 일.** 가드 `guard.mjs`와 실행기 `serve.mjs`를 만듭니다. 가드는 세 가지를 합니다. 첫째, `net.Server.prototype.listen`을 바꿔 받은 인자를 쓰지 않고 `(포트, "127.0.0.1", 콜백)`을 새로 만들어 넘기고, 루프백이 아닌 주소는 거부합니다. 듣기 시작하면 `server.address().address`를 다시 읽어 `127.0.0.1`이 아니면 로그에 그 주소를 적고 프로세스를 끝냅니다. 둘째, 루프백 밖 연결을 소켓을 열기 전에 막습니다. `net.connect`·`http`·`fetch`는 `Socket#connect`에 인자를 배열 하나로 정리해 넘기므로 가드는 배열이면 펼쳐서 host를 꺼냅니다. `net.connect`·`net.createConnection`·`fetch`도 같은 눈으로 감쌌습니다. 셋째, 예약 주소 `192.0.2.1`을 `net.connect`와 `fetch` 두 길로 먼저 시도해 둘 다 막히는지 단언합니다. 실행기는 가드를 불러온 뒤 `server.js`를 `node server.js`와 똑같이 "처음 실행한 파일"로 돌립니다. 가드를 부르는 줄을 빼면 `armed`가 없어 실행기가 멈춥니다. 가드 안의 줄은 뺀 판을 아래 확인에서 돌려 봅니다.

```bash
cat > "${LAB:?}/guard.mjs" <<'EOF'
// 독자용 가드. 서버가 듣는 주소를 127.0.0.1로 못 박고, 루프백 밖으로 나가는 연결은 모두 막는다.
import net from "node:net";
import { appendFileSync } from "node:fs";

const LOOP = new Set(["127.0.0.1", "localhost", "::1"]);
const note = (s) => appendFileSync(process.env.LABW + "/lab-guard.log", s + "\n");
const block = (what) => Object.assign(new Error("lab guard blocked " + what), { code: "ELABGUARD" });

// 1) listen: 주소를 우리가 정해서 넘기고, 듣기 시작하면 실제로 묶인 주소를 다시 본다.
const realListen = net.Server.prototype.listen;
net.Server.prototype.listen = function (...args) {
  const cb = typeof args.at(-1) === "function" ? args.at(-1) : undefined;
  const a0 = args[0];
  const port = a0 && typeof a0 === "object" ? a0.port : a0;
  const host = a0 && typeof a0 === "object" ? a0.host : typeof args[1] === "string" ? args[1] : undefined;
  if (!/^\d+$/.test(String(port))) throw block("listen " + JSON.stringify(args.filter((a) => typeof a !== "function")));
  if (host !== undefined && !LOOP.has(host)) throw block("listen " + host);
  this.once("listening", () => {
    const got = this.address().address;                 // 상수가 아니라 실제 주소를 적는다
    note("listen " + port + " -> " + got);
    if (got !== "127.0.0.1") { console.error("가드: " + got + "에 열렸습니다. 끕니다"); process.exit(1); }
  });
  return realListen.call(this, Number(port), "127.0.0.1", cb);
};

// 2) connect: net.connect·http·fetch는 모두 Socket#connect에 인자를 "배열" 하나로 정리해 넘긴다.
//    배열이면 펼쳐서 host를 꺼낸다. 루프백 밖은 소켓을 열기 전에 거부한다. (경로·파이프는 로컬이다.)
const hostOf = (args) => {
  const a = Array.isArray(args[0]) ? args[0] : args;
  const o = a[0];
  if (o && typeof o === "object") return o.path ? "localhost" : o.host ?? "localhost";
  if (typeof o === "string" && !/^\d+$/.test(o)) return "localhost";
  return typeof a[1] === "string" ? a[1] : "localhost";
};
const wrap = (real) => function (...args) {
  const host = hostOf(args);
  if (!LOOP.has(host)) { note("connect " + host + " blocked"); throw block("connect " + host); }
  return real.apply(this, args);
};
net.Socket.prototype.connect = wrap(net.Socket.prototype.connect);
net.connect = wrap(net.connect);
net.createConnection = wrap(net.createConnection);

// 3) fetch: 주소의 host를 먼저 본다.
const realFetch = globalThis.fetch;
globalThis.fetch = (input, init) => {
  const u = new URL(typeof input === "string" || input instanceof URL ? input : input.url);
  if (!LOOP.has(u.hostname) && u.hostname !== "[::1]") { note("fetch " + u.hostname + " blocked"); return Promise.reject(block("fetch " + u.hostname)); }
  return realFetch(input, init);
};

// 예약 주소(192.0.2.1)로 먼저 단언한다: net.connect와 fetch 두 길 모두 막혀야 한다.
const mustBlock = async (what, fn) => {
  try { await fn(); } catch (e) { if ((e.code ?? e.cause?.code) === "ELABGUARD") return; throw e; }
  throw new Error("가드가 192.0.2.1을 막지 않았습니다 (" + what + ")");
};
await mustBlock("net.connect", () => net.connect({ host: "192.0.2.1", port: 9 }));
await mustBlock("fetch", () => fetch("http://192.0.2.1/"));
export const armed = true;
EOF
cat > "${LAB:?}/serve.mjs" <<'EOF'
// 앱 서버를 가드 아래서 띄운다. 이 줄들을 빼면 armed가 없어 서버가 뜨지 않는다.
// npm start와 같은 길(node server.js)을 그대로 타도록, server.js를 "처음 실행한 파일"로 돌린다.
import Module from "node:module";
import { armed } from "./guard.mjs";
if (armed !== true) throw new Error("가드가 없습니다");
process.argv[1] = process.env.APPW + "/server.js";
Module.runMain();
EOF
ls "${LAB:?}"
```

터미널 A에서 서버를 띄웁니다. 터미널 B에서는 어디에 듣는지 봅니다.

```bash
# 터미널 A
cd awesome-llm-apps && export REPO="$PWD" LAB=/path/to/d168-lab   # Step 1과 같은 경로
source "${LAB:?}/env.sh" && node "${LABW:?}/serve.mjs"
```

```bash
# 터미널 B (REPO·LAB을 같게 정하고 env.sh를 불러온 뒤)
netstat -ano | grep LISTENING | grep ":${PORT:?} "
cat "${LAB:?}/lab-guard.log"
```

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 터미널 A는 `Excaliflow Studio running at http://127.0.0.1:47520`을 찍고 멈추지 않습니다(`Ctrl+C`로 끌 때까지. 이 문서를 처음 쓸 때의 앱은 `http://localhost:47520`을 찍었습니다). 터미널 B의 출력은 다음과 같습니다(PID는 환경마다 다릅니다).

```text
  TCP    127.0.0.1:47520        0.0.0.0:0              LISTENING       49820
connect 192.0.2.1 blocked
fetch 192.0.2.1 blocked
listen 47520 -> 127.0.0.1
```

`lab-guard.log`는 실행 때마다 줄이 쌓입니다. 앞 두 줄은 가드가 시작하며 `192.0.2.1`을 `net.connect`와 `fetch`로 시도해 둘 다 막은 단언이고, 마지막 줄은 가드가 `listen(47520)`에 대해 실제로 묶인 주소가 `127.0.0.1`이었다고 적은 기록입니다(가드가 `server.address()`에서 읽은 값이지 상수가 아닙니다). 이 문서를 처음 쓸 때의 앱은 **주소 없이** `listen(47520)`을 불렀고, 지금의 앱은 `listen(47520, '127.0.0.1')`을 부릅니다. 가드는 어느 쪽이든 같은 줄을 남깁니다. 앱 소스는 한 글자도 고치지 않았습니다.

이 문서는 가드의 줄을 하나씩 빼 보는 시험도 했습니다(지금의 앱 `8d0e5935`로 다시 돌린 것입니다). 모든 인터페이스에 실제로 묶는 판은 돌리지 않았습니다. 가드는 앱이 넘긴 주소를 쓰지 않고 `127.0.0.1`을 새로 넘기므로, 앱이 주소를 스스로 정하게 바뀐 뒤에도 아래 결과는 같습니다.

- 실행기에서 가드를 부르는 `import` 줄을 빼면 `ReferenceError: armed is not defined`로 멈춥니다(종료 코드 1, 서버는 뜨지 않습니다).
- 가드의 `listen` 호출에서 `"127.0.0.1"` 인자를 빼면 `listen`이 주소 없이 넘어갑니다. 이 판은 주소 없는 호출을 받으면 실제로는 루프백에만 묶고 `server.address()`가 `::`를 돌려주는 것처럼 꾸미는 기록기(작성자가 따로 쓴 열 줄 남짓의 `--import` 파일이고 이 문서에는 싣지 않았습니다)를 앞에 두고 돌렸습니다. 가드는 `가드: ::에 열렸습니다. 끕니다`를 찍고 종료 코드 1로 끝났고, 가드 기록에는 `listen 47520 -> ::`이 남았습니다. 진짜 `::` bind는 일어나지 않았습니다. 기록기 없이 같은 판을 돌리면 작성자의 샌드박스가 주소 없는 `listen`을 `127.0.0.1`로 바꿔 버려 가드가 아무것도 잡지 못하고 서버가 그대로 떴습니다(이 문서의 가드 줄이 막은 것이 아닙니다).
- 가드의 `connect` 감시 세 줄(`Socket#connect`·`net.connect`·`net.createConnection`)을 빼면 단언이 멈춰야 합니다. 이 문서를 쓴 환경에서는 다른 안전 장치가 `192.0.2.1` 연결을 따로 막고 있었습니다. 그래도 가드의 막음은 오류 이름 `ELABGUARD`로 구분하므로 그 장치가 막은 것을 가드의 성공으로 치지 않고, 세 줄을 뺀 판은 `Error: 가드가 192.0.2.1을 막지 않았습니다 (net.connect)`를 찍고 종료 코드 1로 멈췄습니다(돌려서 확인). 그 연결은 다른 장치가 막았습니다.

가드가 루프백 연결은 통과시키는지는 따로 확인했습니다. 같은 가드 아래서 `http.get`과 `fetch`로 `127.0.0.1`·`localhost`의 자기 서버를 부르면 200이었고, `127.0.0.2`는 `ELABGUARD`로 막혔습니다.

### Step 3. 서버가 내주는 것을 curl로 묻는다

**목적.** 소스로 읽은 경로 처리를 진짜 HTTP로 확인하고, 폴더 안의 무엇이 밖으로 나가는지 봅니다.

**할 일.** 사본에 가짜 `.env`를 하나 둡니다. 이 앱은 `.env`를 읽지 않지만 `.gitignore`가 `.env`를 적어 두었으니(`.gitignore:6`) 개발자가 둘 법한 파일입니다. 질문 스크립트는 `curl`에 `--noproxy '*'`를 붙이고, 폴더 밖 요청은 `--path-as-is`로 보냅니다(없으면 curl이 `/../`를 먼저 접어 버려 서버까지 오지 않습니다). 터미널 B에서 돌립니다.

```bash
cat > "${LAB:?}/probe.sh" <<'EOF'
U="http://127.0.0.1:${PORT:?}"
show() { # 상태 코드, 콘텐츠 형식, 크기를 한 줄로
  printf '%-30s' "$1"
  shift
  curl -s --noproxy '*' -o /dev/null -w '%{http_code} %{content_type} %{size_download}B\n' "$@"
}
show "GET /"                         "$U/"
show "GET /index.html?x=1"           "$U/index.html?x=1"
show "GET /server.js"                "$U/server.js"
show "GET /package.json"             "$U/package.json"
show "GET /.gitignore"               "$U/.gitignore"
show "GET /.env (fake file)"         "$U/.env"
show "GET /nope.txt"                 "$U/nope.txt"
show "GET /../package.json"          --path-as-is "$U/../package.json"
show "GET /%2e%2e/package.json"      --path-as-is "$U/%2e%2e/package.json"
show "GET /%E0%A4%A"                 --path-as-is "$U/%E0%A4%A"
show "POST /index.html"              -X POST "$U/index.html"
show "HEAD /"                        -I "$U/"
curl -s --noproxy '*' -I "$U/" | tr -d '\r' | grep -iE '^(content-type|cache-control|content-length)'
EOF
echo "OPENAI_API_KEY=fake-not-a-real-key" > "${APP:?}/.env"   # 가짜 값
bash "${LAB:?}/probe.sh"
rm -f "${APP:?}/.env"                                         # 정확한 경로 하나만 지운다
```

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 출력은 다음과 같습니다. 이 출력은 최신 앱(`8d0e5935`)을 가드 아래서 띄우고 실제로 돌려 얻은 것입니다. 크기 숫자는 사본 파일의 바이트 수와 같습니다(`index.html` 363,051, `server.js` 12,712, `package.json` 349, `.gitignore` 48). 처음 쓸 때(`7c2cadac`)는 `213804B`, `2572B`, `316B`, `35B`였습니다.

```text
GET /                         200 text/html; charset=utf-8 363051B
GET /index.html?x=1           200 text/html; charset=utf-8 363051B
GET /server.js                200 application/javascript; charset=utf-8 12712B
GET /package.json             200 application/json; charset=utf-8 349B
GET /.gitignore               200 application/octet-stream 48B
GET /.env (fake file)         200 application/octet-stream 35B
GET /nope.txt                 404 text/plain; charset=utf-8 13B
GET /../package.json          403 text/plain; charset=utf-8 13B
GET /%2e%2e/package.json      403 text/plain; charset=utf-8 13B
GET /%E0%A4%A                 400 text/plain; charset=utf-8 15B
POST /index.html              405 text/plain; charset=utf-8 22B
HEAD /                        200 text/html; charset=utf-8 0B
Content-Type: text/html; charset=utf-8
Content-Length: 363051
Cache-Control: no-cache
```

읽을 것은 셋입니다. 첫째, 쿼리 문자열은 버려지고(`split('?')[0]`, `server.js:244`, `314`) `363051B`는 `index.html`의 크기와 같습니다. 둘째, **폴더 안의 파일은 가리지 않고 나갑니다.** `server.js`, `package.json`, 숨김 파일 `.gitignore`, 그리고 가짜 `.env`까지 200입니다. 이 앱의 서버에는 허용 목록이 없습니다. 가드 덕에 이 문서의 서버는 루프백에서만 열렸습니다. 지금의 `npm start`도 기본은 루프백(Step 2)이지만, `HOST=0.0.0.0`처럼 바깥에 열면 이 폴더에 둔 파일이 같은 네트워크에 보입니다. 처음 쓸 때의 앱은 기본이 모든 인터페이스였습니다. 앱 폴더에 비밀 파일을 두지 않는 것으로 막습니다. 셋째, 폴더 밖 요청은 `..`로도 퍼센트 인코딩 `%2e%2e`로도 403입니다. `startsWith(ROOT + path.sep)`로 비교하므로 이름이 `excaliflow`로 시작하는 옆 폴더도 걸러집니다(`server.js:324`). 다만 이 검사는 링크를 풀지 않은 `path.resolve` 결과로 하고, 그 뒤 `fs.stat`·`fs.readFile`은 링크를 따라갑니다(`server.js:322-324`, `330`, `350`). 그래서 폴더 **안**에 둔 심볼릭 링크가 밖을 가리키면 그 대상이 나가야 합니다. 시험하지는 않았고 소스로 읽었습니다.

마지막으로 하나 더 물어봅니다. 소스를 읽으면 처리기에 `try`가 없습니다. `decodeURIComponent`는 `%00`을 널 문자로 풀고(`server.js:314`), `fs.stat`은 경로에 널이 있으면 비동기 콜백이 아니라 **동기로 예외를 던집니다**(`330`). 요청 하나로 서버가 끝날 수 있다는 뜻입니다. 처음 쓸 때의 처리기는 보통 함수였고 지금은 `async` 함수(`243`)이므로, 예외가 처리기 밖으로 새는 대신 거부된 약속이 됩니다. 이 거부를 받는 곳이 없어 Node가 프로세스를 끝낸다고 읽었고(Node 15부터 처리되지 않은 거부의 기본 동작은 종료입니다), 최신 앱을 띄워 실제로 확인했습니다. 터미널 B에서 확인합니다. 이 블록 뒤에는 터미널 A의 서버가 없으니, 이후 단계(서버를 쓰지 않습니다)를 위해 다시 띄울 필요는 없습니다.

```bash
curl -s --noproxy '*' -o /dev/null -w '%{http_code}\n' --path-as-is "http://127.0.0.1:${PORT:?}/%00"
curl -s --noproxy '*' -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:${PORT:?}/"
```

```text
000
000
```

`000`은 curl이 HTTP 응답을 받지 못했다는 뜻입니다. 첫 요청에서 서버가 죽었고 둘째 요청은 연결이 거절됐습니다. 터미널 A에는 `TypeError [ERR_INVALID_ARG_VALUE]: The argument 'path' must be a string, Uint8Array, or URL without null bytes.`가 찍히고, 호출 줄 `at Object.stat (node:fs:1649:16)`와 `at Server.<anonymous> (…\server.js:330:6)`, 끝줄 `Node.js v24.12.0`이 이어지며 프로세스가 끝납니다(`netstat`에도 더는 듣는 소켓이 없었습니다). 위 두 `000`과 이 오류는 최신 앱(`8d0e5935`)으로 얻은 출력입니다. 처음 쓸 때(`7c2cadac`)는 호출 줄이 `server.js:51`이었습니다. `HOST=0.0.0.0`처럼 바깥에 열려 있으면 같은 네트워크의 누구나 요청 하나로 끌 수 있습니다(처음 쓸 때의 `npm start`는 기본이 그랬습니다). 가드는 이것을 막지 않습니다(막는 것은 주소입니다).

### Step 4. 화면이 부르는 바깥 주소를 소스로 센다

**목적.** 화면이 열릴 때 브라우저가 어디에 닿는지 모두 찾습니다. 이 문서는 브라우저를 열지 않았으므로 소스로만 확인합니다.

**할 일.** 주소가 든 줄과, 네트워크를 쓸 만한 호출을 찾습니다. 터미널 B에서 돌립니다.

```bash
grep -nE 'https?://' "${APP:?}/index.html" | cut -c1-110
grep -cE "fetch\(|XMLHttpRequest|WebSocket|sendBeacon|<script src|import\(" "${APP:?}/index.html"
grep -c "<script" "${APP:?}/index.html"
```

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 출력은 다음과 같습니다. 이 문서를 처음 쓸 때의 출력은 여섯 줄(7·8·9·14·21·28행)과 `0`, `1`이었습니다. 원본이 AI 제안을 더하면서 달라졌고, 아래는 최신 사본(`8d0e5935`)에 이 블록의 `grep`을 그대로 돌려 얻은 출력입니다.

```text
8:  <link rel="preconnect" href="https://fonts.googleapis.com" />
9:  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
10:  <link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;500;600;700&family=Geist+Mono:wgh
15:      src: url('https://esm.sh/@excalidraw/excalidraw@0.18.0/dist/prod/fonts/Excalifont/Excalifont-Regular-
22:      src: url('https://unpkg.com/@excalidraw/excalidraw@0.17.6/dist/excalidraw-assets/Virgil.woff2') forma
29:      src: url('https://unpkg.com/@excalidraw/excalidraw@0.17.6/dist/excalidraw-assets/Cascadia.woff2') for
1565:      <input id="aiOllamaUrlInput" type="text" class="ai-input" value="http://localhost:11434" />
1737:        byokOllamaUrl: 'http://localhost:11434'
4340:          `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateC
4358:        const base = (state.ai.byokOllamaUrl || 'http://localhost:11434').replace(/\/+$/, '');
4380:        const res = await fetch('https://api.openai.com/v1/chat/completions', {
4790:      if (ollamaIn) ollamaIn.value = state.ai.byokOllamaUrl || 'http://localhost:11434';
7149:        `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${bounds.x} ${bounds.y} ${bounds.width} ${bounds.height}" width="${
8526:        state.ai.byokOllamaUrl = String(document.getElementById('aiOllamaUrlInput')?.value || 'http://loc
10
1
```

주소가 든 줄은 둘로 갈립니다. 첫째는 여전히 **글꼴**입니다. `fonts.googleapis.com`의 CSS가 Assistant·Geist Mono·Geist·Nunito·Patrick Hand 다섯 가족을 달라고 하고(`10`), 손글씨 글꼴 Excalifont는 `esm.sh`에서 `@excalidraw/excalidraw@0.18.0`의 woff2로(`15`), Virgil과 Cascadia는 `unpkg.com`에서 `0.17.6`의 woff2로 받습니다(`22`, `29`). 판이 고정되어 있어 바뀌지 않지만 모두 제3자 서버입니다. `fonts.gstatic.com`은 `preconnect`가 있어(`9`) 브라우저가 화면을 열 때 그 호스트에 연결(DNS·TCP·TLS)을 미리 엽니다. 실제 글꼴 파일이 거기서 오는지는 `fonts.googleapis.com`이 돌려주는 CSS에 달려 있고 이 문서는 그것을 가져와 보지 않았습니다. 둘째는 새로 생긴 **AI 제안 설정**입니다. 1565·1737·4358·4790·8526행은 Ollama 주소 입력칸의 기본값 `http://localhost:11434`이고, 4340행(Gemini)과 4380행(OpenAI)은 화면이 BYOK(자기 키 직접 입력)로 모델 서비스를 직접 부르는 주소입니다. 7149행은 SVG 내보내기 문자열의 XML 이름공간 선언이라 요청이 아닙니다. 그래서 `fetch` 계열의 개수는 더 이상 0이 아닙니다. 두 번째 숫자 10은 `fetch(`가 든 줄의 수입니다. 진짜 호출은 여덟(AI 상태 `4156`, AI 제안 `4339`·`4360`·`4380`·`4444`, MCP 브리지 `8724`·`8810`·`8829`)이고, 나머지 둘은 함수 이름 `scheduleGhostPrefetch(`(`4488`, `8220`)가 패턴에 걸린 것입니다. 이 가운데 `/api/ai-status`(`4156`)는 화면이 열릴 때 `http`로 열렸으면 한 번 부르는 자기 서버 요청이고(`8715`), `/api/suggest-next`(`4444`)는 AI 제안을 쓸 때만 갑니다. 모델 서비스로 직접 가는 `4339`·`4360`·`4380`은 BYOK를 켜고 파일을 `file://`로 열었을 때의 길입니다(`4454-4456`). `/api/diagram/…`(`8724`, `8810`, `8829`)는 주소에 `?diagram=` 인자를 붙여 MCP 앱과 이어 쓸 때만 갑니다(`8719-8723`). 이 문서의 실험처럼 `file://`가 아니라 `http://127.0.0.1:…`로 열고 키도 정하지 않으면 AI 제안 요청은 나가지 않으며 서버는 `/api/ai-status`에 `available: false`로만 답합니다(소스로 읽었고 브라우저를 열어 본 것은 아닙니다). 세 번째 숫자 1이 말하듯 스크립트는 여전히 인라인 하나뿐이고, `WebSocket`·`XMLHttpRequest`·`sendBeacon`·외부 `<script src>`는 한 줄도 없습니다. 글꼴 요청은 독자의 IP를 글꼴 서버들에 알립니다. 오프라인이어도 앱은 죽지 않습니다. 글꼴 목록이 대체 글꼴로 이어지고(`FONT_MAP`, `index.html:1597-1601`) 로딩 대기는 `Promise.allSettled`입니다(`8657`). 원본 README는 이 문서를 처음 쓸 때 첫머리에서 "Runs in a single HTML file with zero dependencies"라고 했고, 지금은 "Zero-dependency Standalone Web Studio"(`README.md:6`)라고 하지만, 화면은 실행 중에 제3자 서버 셋에서 글꼴을 받습니다. npm 의존성이 없다는 뜻으로 읽어야 맞습니다.

### Step 5. 장면 모델과 손그림 엔진

**목적.** 화면 소스 9,100줄에서 그림이 나오는 길을 따라가고, 시험이 쓰는 방식으로 장면을 직접 불러 봅니다.

**읽기(소스로 확인).** 장면은 `state.elements` 배열 하나입니다(`index.html:1716`). 요소는 `createElement`가 만들고(`5108-5144`), 만드는 종류는 사각형·타원·마름모·화살표·자유 그리기·글·스티커에 영역(`zone`)이 더해져 여덟이며, 가져오기가 받는 목록(`6747`)에는 `line`이 하나 더 있어 화살표로 바뀝니다(`7246`). 요소마다 `seed`(1~1,000,000 사이의 무작위, `5110`)와 `versionNonce`가 있습니다. 손그림 엔진은 라이브러리가 아니라 직접 짠 것입니다. `mulberry32`(`1683`)는 씨앗에서 난수열을 만드는 32비트 함수이고, `ShapeCache.generate`가 `seed ^ versionNonce`로 난수를 만들어(`2194`) 윤곽 `strokePath`, 칠 `fillPath`, 빗금 `hachurePath`를 `Path2D`로 짭니다. 캐시 키에 위치·크기·씨앗·거칠기가 들어 있어(`2177-2191`) 요소가 바뀔 때만 다시 만듭니다. 그림이 SVG로 나가는 길(애니메이션 SVG 내보내기)을 위해 같은 `generate`가 `Path2D` 대신 경로 기록기(`SvgPathRecorder`)도 받을 수 있게 되었습니다(`2193`).

**할 일.** `verify.js`의 앞쪽 가짜 브라우저 부분(`138`째 줄 앞까지)을 잘라 `mocks.js`로 만들고, 장면을 들여다보는 `probe.js`를 만듭니다. 이 스크립트는 Step 6·7에서도 씁니다. 인자 `scene`·`flow`·`save`가 부분을 고릅니다. `mocks.js`는 앱 사본 폴더(`$APP`)에 생기며, 서버가 떠 있다면 그 폴더의 파일이라 주소로도 열립니다(Step 3).

```bash
head -n "$(( $(grep -n "^console.log('--- Excaliflow" "${APP:?}/verify.js" | cut -d: -f1) - 1 ))" "${APP:?}/verify.js" > "${APP:?}/mocks.js" &&
  echo 'module.exports = { sandbox, scriptCode };' >> "${APP:?}/mocks.js"
cat > "${LAB:?}/probe.js" <<'EOF'
// index.html의 <script>를 verify.js와 같은 가짜 브라우저 안에서 돌려 장면 모델을 들여다본다.
const vm = require("node:vm");
const { sandbox, scriptCode } = require(process.env.APP + "/mocks.js");
vm.createContext(sandbox);
vm.runInContext(scriptCode, sandbox);
sandbox.initStudioDOM();
const app = sandbox.window;

const want = (n) => process.argv[2] === n;
const box = (id) => app.createElement("rectangle", { id, x: 0, y: 0, width: 140, height: 60, text: id });
const wire = (id, from, to) => app.createElement("arrow", { id, startBinding: { elementId: from }, endBinding: { elementId: to } });
const graph = (nodeIds, hops) => {
  const nodes = nodeIds.map(box);
  const arrows = hops.map(([a, b], i) => wire("w" + i, a, b));
  const { nodeDepths, arrowDepths } = app.computeGraphDepths([...nodes, ...arrows]);
  console.log("  깊이 " + nodes.map((n) => n.id + "=" + nodeDepths.get(n.id)).join(" "));
  console.log("  " + arrows.map((a) => `${a.startBinding.elementId}>${a.endBinding.elementId}:d${arrowDepths.get(a.id)}`).join("  "));
};
if (want("flow")) {
console.log("== 1. 흐름 차례(BFS 깊이): 시작 템플릿이 없으니 그래프를 직접 만든다");
console.log("RAG식 (r_emb에서 r_llm으로 가는 지름길이 있다):");
graph(["r_q", "r_emb", "r_vec", "r_rerank", "r_llm"], [["r_q", "r_emb"], ["r_emb", "r_vec"], ["r_vec", "r_rerank"], ["r_rerank", "r_llm"], ["r_emb", "r_llm"]]);
console.log("순환만 있을 때:");
graph(["c_a", "c_b"], [["c_a", "c_b"], ["c_b", "c_a"]]);
console.log("시작점에서 닿지 않는 순환(s_a에서는 c_1·c_2로 갈 수 없다):");
graph(["s_a", "s_b", "c_1", "c_2"], [["s_a", "s_b"], ["c_1", "c_2"], ["c_2", "c_1"]]);
}
if (want("scene")) {
console.log("== 2. 손그림은 씨앗이 정한다");
const mk = (seed, roughness) => app.createElement("rectangle", { id: "t" + seed, x: 10, y: 10, width: 160, height: 80, seed, roughness });
const pts = (el) => JSON.stringify(app.ShapeCache.generate(el).strokePath.points);
console.log("같은 씨앗 두 번 -> 같은 점:", pts(mk(7, 0.85)) === pts(mk(7, 0.85)));
console.log("다른 씨앗      -> 같은 점:", pts(mk(7, 0.85)) === pts(mk(8, 0.85)));
for (const r of [0, 0.85, 1.75]) console.log(`roughness ${r}: 윤곽 점 ${app.ShapeCache.generate(mk(7, r)).strokePath.points.length}개`);
// 옮기거나 크기를 바꿀 때 앱이 부르는 invalidate는 versionNonce를 올린다. 저장했다 되살리면 1로 돌아온다.
const el = mk(7, 0.85);
const first = pts(el);
app.ShapeCache.invalidate(el);
console.log(`invalidate 뒤: versionNonce ${el.versionNonce}, 처음과 같은 윤곽: ${pts(el) === first}`);
app.state.elements = [el];
app.saveWorkspaceToStorage();
app.loadWorkspaceFromStorage();
const back = app.state.elements.find((e) => e.id === el.id);
console.log(`되살린 뒤: seed ${back.seed}, versionNonce ${back.versionNonce}, 저장 때와 같은 윤곽: ${pts(back) === pts(el)}, 처음과 같은 윤곽: ${pts(back) === first}`);

}
if (want("save")) {
console.log("== 3. 저장 꼴");
const ids = ["r_q", "r_emb", "r_vec", "r_rerank", "r_llm"];
const hops = [["r_q", "r_emb"], ["r_emb", "r_vec"], ["r_vec", "r_rerank"], ["r_rerank", "r_llm"], ["r_emb", "r_llm"]];
app.state.elements = [...ids.map(box), ...hops.map(([a, b], i) => wire("w" + i, a, b))];
app.saveWorkspaceToStorage();
const raw = sandbox.window.localStorage.getItem(app.WORKSPACE_STORAGE_KEY);
const saved = JSON.parse(raw);
console.log("키:", app.WORKSPACE_STORAGE_KEY, "| 바이트:", Buffer.byteLength(raw));
console.log("최상위 필드:", Object.keys(saved).join(","));
console.log("탭 필드:", Object.keys(saved.tabs[0]).join(","));
console.log("원소 하나의 필드:", Object.keys(saved.elements[0]).join(","));

console.log("== 4. 4초 영상의 앞과 뒤(packet phase = t*0.55*속도 mod 1)");
for (const s of [0.6, 1, 1.8]) {
  const end = (4 * 0.55 * s) % 1;
  console.log(`속도 ${s}x: 4초 뒤 phase ${end.toFixed(2)} (0이면 첫 프레임과 이어짐)`);
}
}
EOF
node "${LABW:?}/probe.js" scene
```

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** 출력은 다음과 같습니다.

```text
== 2. 손그림은 씨앗이 정한다
같은 씨앗 두 번 -> 같은 점: true
다른 씨앗      -> 같은 점: false
roughness 0: 윤곽 점 13개
roughness 0.85: 윤곽 점 34개
roughness 1.75: 윤곽 점 51개
invalidate 뒤: versionNonce 2, 처음과 같은 윤곽: false
되살린 뒤: seed 7, versionNonce 1, 저장 때와 같은 윤곽: false, 처음과 같은 윤곽: true
```

같은 씨앗과 같은 `versionNonce`는 같은 윤곽을 그립니다. 그래서 가만히 있는 도형은 프레임마다 떨리지 않습니다. 그런데 **움직인 도형은 다릅니다.** 끌어 옮기거나 크기·스타일을 바꿀 때마다 앱이 `ShapeCache.invalidate`를 부르고(`index.html:2287`이 정의, 부르는 곳은 `6081`, `6111`, `6250`, `8251` 등) 이것이 `versionNonce`를 올립니다. 그러면 윤곽이 새로 뽑힙니다(출력의 `invalidate 뒤`). 저장하면 `versionNonce`도 JSON에 들어가지만, 되살릴 때는 `sanitizeElementsArray`가 `createElement`를 거치고(`7256`, 부르는 곳 `7479`) `createElement`는 `versionNonce: 1`로 못박습니다(`5130`). 그래서 한 번이라도 옮긴 도형은 다시 열면 저장할 때와 **다른** 윤곽으로 그려지고(출력의 `되살린 뒤`: 저장 때와 같은 윤곽 false), 손대기 전의 윤곽으로 돌아갑니다. 이 확인은 소스와 가짜 DOM 시험 안에서 한 것이고 브라우저는 띄우지 않았습니다. 거칠기 설정(`Clean 0`, `Artist 0.85`, `Cartoon 1.75`, `verify.js` 4번이 이름을 씁니다)은 윤곽을 이루는 점의 수를 바꿉니다. 이 숫자는 가짜 `Path2D`가 기록한 점이고 화면에 보이는 모양이 아닙니다.

![장면 안의 관계](diagrams/extra-scene.svg)

### Step 6. 움직이는 화살표

**목적.** 알갱이가 어떤 순서로 어디까지 가는지, 소스의 산수와 직접 만든 작은 그래프 셋에 대고 확인합니다. 이 문서를 처음 쓸 때는 앱에 시작 템플릿 넷(AI Agent Swarm, How Browsers Work, RAG Pipeline, Microservices)이 들어 있어 그것을 불렀지만, 원본이 템플릿 메뉴와 `loadTemplate`을 없애고 빈 캔버스로 시작하게 바꿨습니다(`verify.js:147`이 둘의 부재를 단언합니다). 그래서 같은 모양의 그래프를 `createElement`로 직접 만듭니다.

**읽기(소스로 확인).** 흐름의 순서는 `computeGraphDepths`(`index.html:2785`)가 정합니다. 화살표의 시작·끝 결합(`startBinding`·`endBinding`)으로 방향 그래프를 만들고, 들어오는 화살표가 없는 노드를 깊이 0으로 두고 큐로 훑으며(`2799-2814`, `2821-2833`) 노드 깊이와 화살표 깊이(그 화살표가 나오는 노드의 깊이)를 구합니다. 순환만 있어 시작점이 없으면 첫 노드를 깊이 0으로 씁니다(`2816-2819`). 시작점에서 닿지 않는 노드는 깊이 0이 되고, 닿지 않는 화살표는 출발 노드의 깊이를 따릅니다(`2835-2843`). 그 깊이는 `drawArrowParticlesOnly`에서 시간차가 됩니다(`3187`). 화살표 길이를 150으로 나눠 반올림한 수(1~4)만큼 알갱이를 놓고(`3185`), 속도는 `flowSpeed × 0.55`이며(`3186`), 위상은 `시간 × 속도 − 깊이 × 0.38 + k/개수`의 소수 부분입니다(`3191`). 알갱이는 `comets`·`pulses`·`neon`·`dashed` 네 모양 가운데 하나로 그려지고(`drawFlowParticleAt`, `3227-3301`), 위상이 0.82를 넘으면 도착 노드가 빛납니다(`3194-3198`). 선택한 노드에서 HUD의 "Pulse" 단추(`index.html:1426`, 클릭 처리 `8605`)를 누르면 `triggerNodePulse`(`2848`)가 그 노드에서 나가는 화살표마다 알갱이 셋을 속도 1.35로 보냅니다(위 흐름과는 별개입니다).

**할 일.** 터미널 B에서 돌립니다.

```bash
node "${LABW:?}/probe.js" flow
```

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** 출력은 다음과 같습니다(`d`는 화살표 깊이). 이 출력은 최신 앱(`8d0e5935`)에 `probe.js flow`를 실제로 돌려 얻은 것이고, 손으로 따라가 미리 적은 값과 같았습니다. 처음 쓸 때의 출력은 템플릿 넷에 대한 것이었고, RAG 줄(`r_q=0 r_emb=1 r_vec=2 r_rerank=3 r_llm=2`와 `d0 d1 d2 d3 d1`)은 같은 값이 다시 나옵니다. 처음 쓸 때의 출력에는 화살표마다 알갱이 수(`알갱이1`, RAG의 `r_emb>r_llm`만 `알갱이2`)도 있었는데, 그 수는 도형을 놓은 위치로 정해지는 화살표 길이에서 나오므로 위치 없는 이 그래프로는 다시 내지 않습니다.

```text
== 1. 흐름 차례(BFS 깊이): 시작 템플릿이 없으니 그래프를 직접 만든다
RAG식 (r_emb에서 r_llm으로 가는 지름길이 있다):
  깊이 r_q=0 r_emb=1 r_vec=2 r_rerank=3 r_llm=2
  r_q>r_emb:d0  r_emb>r_vec:d1  r_vec>r_rerank:d2  r_rerank>r_llm:d3  r_emb>r_llm:d1
순환만 있을 때:
  깊이 c_a=0 c_b=1
  c_a>c_b:d0  c_b>c_a:d1
시작점에서 닿지 않는 순환(s_a에서는 c_1·c_2로 갈 수 없다):
  깊이 s_a=0 s_b=1 c_1=0 c_2=0
  s_a>s_b:d0  c_1>c_2:d0  c_2>c_1:d0
```

깊이는 "먼저 닿는 길"입니다. RAG식 그래프가 그 보기입니다. `r_llm`은 `r_emb`에서 바로 가는 길이 있어 깊이 2인데, `r_rerank>r_llm` 화살표는 깊이 3입니다(출발 노드의 깊이). 순환만 있는 그래프에서는 첫 노드가 시작점이 되고, 시작점에서 갈 수 없는 순환은 깊이가 모두 0으로 남습니다. 한 가지 짚을 것은 시간차의 크기입니다. 다음 깊이의 위상은 앞보다 0.38 늦을 뿐이어서(주기의 38%), 앞 화살표의 알갱이가 도착하는 순간 다음 화살표의 알갱이는 이미 62% 지점에 있습니다. 소스의 산수로는 "줄지어 번지는 물결"이지 "받아서 다시 쏘는 이어달리기"가 아닙니다. 이 문서는 화면을 보지 않았으므로 눈에 어떻게 보이는지는 말하지 않습니다.

### Step 7. 자동 저장과 내보내기

**목적.** 장면이 어떤 꼴로 저장되는지 보고, 내보내기를 소스로 읽습니다. 캔버스·`MediaRecorder`·클립보드는 브라우저에만 있어서 **이 단계의 내보내기는 읽기만 하고 실행하지 않았습니다.**

**읽기(소스로 확인).** 저장 키는 `excaliflow_workspace_v1`이고(`7268`), `serializeWorkspace`가 요소·배경·확대·흐름 설정·탭 전체를 JSON으로 만듭니다(`7370-7404`). 이 JSON의 `version`은 처음 쓸 때의 1에서 지금 2가 되었고(`7375`), 배경색 말고 격자 표시(`showGrid`)와 MCP 앱과 이을 때만 쓰는 `bridgeDiagramId`도 담습니다. 앱이 시작하면 저장된 것이 있을 때 되살리고, 없으면 템플릿 대신 빈 `Canvas 1` 탭을 만들어 저장합니다(`8695-8703`). 저장 시점은 둘로 나뉩니다. 탭을 만들고 바꾸고 닫는 일과 가져오기는 바로 저장하고(`7717`, `7769`, `7784`, `7824`, `7835`, `7853`, `7877`), 배경·확대·선택 같은 화면 갱신은 150ms 뒤로 예약하며(`7440-7466`), 창이 닫힐 때도 한 번 저장합니다(`8473`). 되살릴 때와 가져올 때는 값을 걸러냅니다. 허용된 요소 종류만 남기고(`6747`, `7239-7263`), 흐름 모양은 네 가지만 받고, 속도는 0.2~5로 자르고, 확대는 0.25~3으로 자르며, 탭 이름은 48자로 자릅니다(`7468-7503`). 되돌리기는 60단계입니다(`5158`).

내보내기는 현재 장면을 지금 시각의 위상으로 다른 캔버스에 그립니다(`6792-6810`). PNG는 그림 둘레에 48px 여백을 두고 2배로 그려 `excaliflow-2x.png`로 받게 하거나(`6750`, `6838-6846`) 클립보드에 올립니다(`7169-7181`). 영상은 같은 크기의 캔버스를 `captureStream(60)`으로 `MediaRecorder`에 물려, `setInterval`로 1/60초마다 240프레임(4초)을 그리고 `excaliflow-flow.webm`(VP9가 되면 VP9, 8Mbps)으로 받게 합니다(`7183-7237`). 처음 쓸 때는 없던 내보내기가 하나 더 있습니다. 애니메이션 SVG(`excaliflow-animated.svg`)는 도형과 화살표 경로를 문자열로 만들고, 알갱이는 스크립트 없이 SMIL `animateMotion`으로 움직입니다(`6939-7167`, `7077`). 이 문서는 그 문자열을 만들어 보지도 않았고 브라우저에서 열어 보지도 않았습니다(시험 11번이 문자열의 모양만 가짜 DOM 안에서 확인합니다). JSON은 `diagram.excaliflow`입니다(`7838-7844`).

**할 일.** 터미널 B에서 돌립니다.

```bash
node "${LABW:?}/probe.js" save
```

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** 출력은 다음과 같습니다. 이 출력은 최신 앱(`8d0e5935`)에 `probe.js save`를 실제로 돌려 얻은 것입니다(필드 이름은 `serializeWorkspace`(`7370-7404`)와 `createElement`(`5108-5144`)의 필드 순서와 같습니다. 4번은 산수입니다). 처음 쓸 때와 달라진 것은 탭 필드의 `showGrid`와 바이트 수입니다. 바이트 수는 노드의 `seed`가 실행마다 무작위라 몇 바이트씩 달라집니다. 같은 명령을 다섯 번 돌려 7,847~7,851이 나왔습니다(아래는 그 가운데 한 번).

```text
== 3. 저장 꼴
키: excaliflow_workspace_v1 | 바이트: 7849
최상위 필드: type,version,source,activeTabId,elements,appState,tabs
탭 필드: id,name,elements,scrollX,scrollY,zoom,canvasBg,showGrid,flowEnabled,flowMode,flowSpeed
원소 하나의 필드: id,type,x,y,width,height,strokeColor,fillStyle,fontFamily,fontSize,roughness,strokeWidth,strokeStyle,curveType,curveOffset,text,seed,versionNonce,flowEnabled,startBinding,endBinding,points
== 4. 4초 영상의 앞과 뒤(packet phase = t*0.55*속도 mod 1)
속도 0.6x: 4초 뒤 phase 0.32 (0이면 첫 프레임과 이어짐)
속도 1x: 4초 뒤 phase 0.20 (0이면 첫 프레임과 이어짐)
속도 1.8x: 4초 뒤 phase 0.96 (0이면 첫 프레임과 이어짐)
```

처음 쓸 때 RAG 템플릿 하나가 `localStorage`에 약 1만 바이트였습니다(출력은 9,997이었지만 노드의 `seed`가 실행마다 무작위라 자릿수에 따라 몇 바이트씩 달라지고, 다시 돌리면 9,993도 나왔습니다). 지금 위치 없는 다섯 노드 그래프(화살표 다섯)는 약 7,850바이트입니다(위 측정). `seed`와 `versionNonce`가 요소 안에 있어서 저장됩니다. 다만 Step 5에서 본 대로 되살릴 때 `versionNonce`는 1로 돌아갑니다. 같은 내용이 `elements`(현재 탭)와 `tabs[].elements`에 두 번 들어갑니다. 파일(`.excaliflow`)은 같은 JSON을 들여쓰기로 씁니다. 4번은 산수일 뿐 영상을 만들어 본 것이 아닙니다. 알갱이 위상은 시간에 비례하고, 속도 **단추**는 0.6·1·1.8배 셋뿐이어서(`1387-1389`) 어느 단추로도 4초 뒤 위상이 0으로 돌아오지 않습니다. 소스의 산수로는 기본 1배에서 영상의 끝이 시작보다 주기의 20%만큼 앞서 있어, 이어 붙여 되풀이하면 한 번 튀어야 합니다. 다만 JSON 가져오기와 되살리기는 0.2~5 사이의 아무 속도나 받으니(`7866-7870`, `7491-7493`) 이어지는 속도(4초에 위상이 정수인 5/11배 따위)를 파일로 넣는 길은 있습니다. 영상이 "루프"라고 불리는 곳은 코드의 토스트 문구(`7218`, `7221`)입니다(처음 쓸 때는 원본 README도 그렇게 불렀지만 지금의 README에는 그 말이 없습니다). 실제 영상이 어떻게 이어 보이는지는 브라우저에서 확인해야 합니다.

## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

서버와 오가는 것은 처음의 GET 한 번(`index.html`)이 사실상 전부입니다. 이후 편집, 알갱이, 저장, 내보내기는 모두 탭 안에서 끝납니다. 글꼴은 탭이 열릴 때 브라우저가 따로 부르고(Step 4), 저장된 장면이 있으면 빈 캔버스 대신 그것을 읽습니다. 화면이 `http`로 열렸으면 처음에 `/api/ai-status`를 한 번 묻고, AI 제안을 쓸 때만 `/api/suggest-next`가 더해집니다(Step 2·4). `requestAnimationFrame` 루프는 정적 층(도형과 화살표 몸통)과 상호작용 층(알갱이, 선택 핸들, 포트)을 각각 바뀌었을 때만 다시 그리고, 알갱이가 도는 동안은 매 프레임 돕니다(`8890-9058`). 처음 쓸 때는 두 층을 매 프레임 그렸습니다. 이 순서는 소스로 읽은 것이고, 이 문서는 브라우저에서 실행해 보지 않았습니다.

## 실행 체크리스트

- [ ] `LAB`을 저장소 밖 새 폴더로 정하고 Step 1 블록이 `env.sh`를 만들었다.
- [ ] `node verify.js`가 PASS 열두 줄과 마지막 문구로 끝났다.
- [ ] 서버를 가드 아래서 띄웠고 `netstat`에 `127.0.0.1:47520`만 보인다. 가드 기록(`lab-guard.log`)의 `listen` 줄도 `127.0.0.1`이다.
- [ ] `probe.sh`의 출력이 Step 3과 같다. 그리고 가짜 `.env`를 지웠다.
- [ ] Step 4의 `grep` 결과에서 글꼴 주소와 AI 제안 설정(Ollama 기본값, Gemini·OpenAI 주소)을 구분해 읽었다.
- [ ] `probe.js`의 `scene`·`flow`·`save`가 Step 5~7의 출력과 같다.
- [ ] 터미널 A의 서버가 끝났다(Step 3의 `%00` 요청으로 죽었거나, 그 전에 `Ctrl+C`로 껐다).

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| 서버가 `EADDRINUSE`로 멈춤 | `PORT`를 이미 다른 프로그램이 씀 | `export PORT=47521`처럼 바꾸고 `env.sh`를 다시 불러온다 |
| 요청 하나 뒤 서버가 사라지고 터미널 A에 `ERR_INVALID_ARG_VALUE` | 주소에 `%00`이 있으면 `fs.stat`이 동기로 예외를 던지는데 처리기에 `try`가 없음(`server.js:330`) | 서버를 다시 띄운다. 앱을 고친다면 `relPath.includes("\0")`일 때 400을 돌려준다 |
| `npm start`로 띄웠는데 같은 네트워크의 다른 기기에서 열림 | `HOST`가 `0.0.0.0` 같은 값으로 정해져 있음(`server.js:366`). 처음 쓸 때의 앱은 `listen`에 주소가 없어 항상 모든 인터페이스에서 받았음 | `HOST`를 지우거나 `127.0.0.1`로 둔다. 이 문서의 `serve.mjs`로 띄워도 된다 |
| 앱 폴더의 `.env` 같은 파일이 주소로 열림 | 정적 서버에 허용 목록이 없음 | 앱 폴더에 비밀 파일을 두지 않는다 |
| 화면의 글자 모양이 다르고 손글씨가 안 나옴 | 오프라인이거나 글꼴 서버에 못 닿음 | 대체 글꼴로 이어지게 되어 있어 앱은 돈다. 온라인에서 다시 연다 |
| 브라우저를 닫았다 열었더니 다른 주소에서는 그림이 없음 | `localStorage`는 주소(출처)마다 따로임(포트가 다르면 다른 출처) | 같은 주소로 연다. 옮길 때는 `.excaliflow` 파일로 내보낸다 |
| `curl`로 `/../package.json`을 보내도 403이 안 나오고 200 | curl이 `/../`를 먼저 접어서 `/package.json`을 요청함 | `--path-as-is`를 붙인다 |
| `node verify.js`가 `Cannot find …`로 실패 | 사본 폴더가 아닌 곳에서 돌림 | `cd "$APP"`에서 돌린다. `verify.js`는 자기 옆의 `index.html`을 읽는다 |

## 더 해보기

- `server.js`의 `fs.stat` 앞에 허용 확장자 검사를 넣어 `server.js`와 `.env`가 404가 되게 고치고, 사본에서 `probe.sh`로 확인해 보세요. `verify.js` 7번이 그대로 통과하는지도 봅니다.
- `.excaliflow` 파일의 `flowSpeed`를 `5/11`(약 0.4545)로 고쳐 가져오고(단추에는 없지만 가져오기는 0.2~5를 받습니다) Step 7의 4번 계산을 다시 해 보세요. 4초가 알갱이 주기의 정수배가 되는 속도에서만 영상이 이어집니다. 영상이 실제로 이어 보이는지는 브라우저에서 만들어 보며 확인합니다.
- 빈 장면이 아니라 Step 7의 `save` 장면(RAG식 그래프)을 `.excaliflow` 파일로 내보낸 뒤 `elements`와 `tabs[0].elements`의 중복을 직접 확인하고, 한쪽만 고쳐 가져오면 어느 쪽이 이기는지 `restoreWorkspaceData`(`7468`)와 `importExcalidrawJson`(`7847`)로 따라가 보세요.

## 다음 날 예고

[Day 169 · 📺 Take Back Your TV](../day169-take-back-your-tv/README.md) — 같은 "🛠️ Standalone Apps & Tools" 절에 나중에 들어온 앱으로, 볼륨 19의 두 번째 날입니다. 코드는 한 줄도 없고 `agent.md` 한 파일이 코딩 에이전트에게 ADB로 안드로이드 TV를 정리하는 순서를 시킵니다. 시리즈 마무리는 Day 172로 옮겼습니다.
