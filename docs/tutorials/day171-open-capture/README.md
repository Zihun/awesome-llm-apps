# Day 171 · 🎬 Open Capture

> 볼륨 21 🔌 코딩 에이전트 플러그인 · 난이도 ★★☆ · 예상 소요 160분(플러그인은 의존성 없이 작지만, 가드를 만들고 줄을 빼 가며 시험하고, 합성 녹화를 직접 만들어 각본 검증 다섯 가지를 깨뜨려 보고, 가리기 실험과 출력 세 형식과 MCP 대화까지 돌리고, 소스 12,400줄 가운데 일곱 군데를 따라 읽는 데 시간이 듭니다) · API 비용 0원(LLM도 외부 API도 부르지 않습니다) · 원본 앱: `plugins/open-capture`

## 오늘 만들 것

원본 README의 "🔌 Coding Agent Plugins" 절에 실린 플러그인 Open Capture를 따라 봅니다. 이 날은 2026-12-08과 12-12의 upstream 동기화로 계획에 더해졌습니다. 코딩 에이전트(Claude Code, Codex, Cursor, Antigravity)에게 "화면을 녹화하고, 확대하고, 가리고, PR에 올릴 영상이나 Before/After 그림을 만드는" 손발을 달아 주는 플러그인입니다. npm 의존성이 하나도 없고(`package.json`에 `dependencies`가 없습니다), 시스템에 깔린 `ffmpeg`와 `ffprobe`를 부릅니다. 구성은 `src/` 아래 `.mjs` 약 12,400줄, 스킬 문서 여섯 개, 등록 파일 일곱 개, 시험 파일 여덟 개입니다.

먼저 밝힐 것이 있습니다. 이 플러그인의 본업은 **사용자의 진짜 화면을 찍는 일**입니다. 그래서 이 문서는 화면, 창, 데스크톱, 브라우저를 한 번도 녹화하지 않았고, 브라우저를 띄우지 않았고, `gh`·`glab`으로 GitHub·GitLab에 닿지 않았고, 플러그인을 진짜 에이전트(`~/.claude` 등)에 설치하지 않았고, 진짜 `claude`·`codex` CLI를 띄우지 않았습니다. 대신 ffmpeg의 가짜 영상 생성기(`lavfi`)로 8초짜리 합성 녹화 하나를 만들고, 그 위에서 플러그인의 나머지 전부(각본 검증, 합성, 가리기, 세 형식 출력, 주석, Before/After 붙이기, PR 판정, 설정, MCP 서버)를 돌렸습니다. 녹화 쪽은 소스로만 읽었다고 그때마다 적습니다. 알게 된 것은 여덟입니다.

1. `capture_doctor`가 `ready: yes`를 내는 데 필요한 것은 ffmpeg와 인코더 몇 개입니다. 이 PC에서는 `libvpx-vp9`·`libx264`·`libopus`·`aac`·`gif`와 필터 넷이 모두 있었습니다(Step 1).
2. Claude Code는 `.claude-plugin/plugin.json`에 스킬도 MCP 서버도 적혀 있지 않아도, 플러그인 루트의 `skills/`와 `.mcp.json`을 약속된 자리로 읽습니다. 에이전트마다 등록 파일이 따로 있어 같은 서버가 세 가지 명령으로 등록됩니다. 설치해서 확인하지는 않았고 Claude Code 문서로 읽었습니다(Step 2).
3. MCP 서버는 도구 15개를 내놓고 **정해진 인자 밖의 것은 거부**합니다. 실패는 JSON-RPC 오류가 아니라 `result`의 `isError: true`로 옵니다(Step 3).
4. 각본(Screenplay)은 두 겹으로 검증됩니다. 스키마가 모르는 키를 거부하고, 시간 지도가 자막 겹침·표지 시각·범위 밖 사각형을 거부합니다. 일부러 깨뜨린 다섯 가지가 모두 줄 단위로 설명되며 거부됐습니다(Step 4).
5. 가리기는 **두 번** 합니다. 확대하기 전과 모든 그림을 얹은 뒤입니다. 같은 장면에서 하나씩만 켜 봤더니 둘 중 하나만 켜면 비밀이 새거나 가장자리가 섞였고, 둘을 함께 켜야 0과 0이 나왔습니다(Step 5).
6. 한글 자막은 찍히지 않습니다. 내장 글꼴 표에 없는 글자는 모두 네모 `□`로 그려집니다(Step 5).
7. 영상은 표지 한 장이 앞에 붙어 프레임이 하나 늘고, GIF는 같은 내용의 webm보다 5배 컸습니다(Step 6).
8. 자동 모드 `always`가 PR 판정을 `auto_draft`로 올리는 것은 UI 파일이 잡혔거나 확신이 0.75 이상일 때뿐입니다. 키워드만 걸린 PR은 `always`에서도 `offer`에 머뭅니다(Step 7).

![완성 아키텍처](diagrams/overview.svg)

위 그림은 묶음 사이의 관계를 보입니다. 합성기 안의 순서는 [`extra-compose`](diagrams/extra-compose.svg)(Step 5)에, 요청 한 건의 순서는 아래 "요청 한 건이 흐르는 과정"에 그렸습니다. 이 문서가 **돌린 것**과 **소스로만 읽은 것**은 다음과 같습니다.

| 구분 | 내용 |
|---|---|
| 돌린 것 | `doctor`, `inspect`, `validate`, `render`(webm·mp4·gif), `frame`, `annotate`, `stitch`(그림·영상), `assess-pr`, `prefs`, stdio MCP 서버(도구 호출 여섯 가지), 합성기 함수 직접 호출, `tests/cli-mcp.test.mjs`(녹화 시험 제외) |
| 소스로만 읽은 것 | `record`·`screenshot`·`capture_list_sources`(화면 캡처), 창 목록(Windows는 PowerShell을 부릅니다), `cdp-recorder.mjs`(브라우저 화면 녹화), `capture-share`(gh·glab 업로드), 에이전트에 플러그인 설치, `npm link` |
| 일부러 돌리지 않은 시험 | `media-engine.test.mjs`와 `security-hardening.test.mjs`는 `listCaptureSources`를 부릅니다. Windows에서는 진짜 창 제목을 PowerShell로 읽는 길이라 돌리지 않았습니다 |

이 문서는 **bash 전용**(Windows는 Git Bash)입니다. PowerShell 판은 싣지 않았습니다. 이 날은 **포트를 하나도 열지 않습니다.** MCP 서버가 표준 입출력(stdio)으로 말하기 때문입니다.

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| Node.js 22 이상 | CLI, MCP 서버, 합성기, 가드. `package.json`의 `engines`가 22 이상입니다(`plugins/open-capture/package.json:40-42`). 이 문서는 24.12.0으로 확인했습니다 | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 참고 |
| ffmpeg · ffprobe | 합성 녹화를 만들고, 영상을 읽고, 세 형식으로 씁니다. `PATH`에 있어야 합니다. 이 문서는 `2025-12-22-git-c50e5c7778-full_build-www.gyan.dev` 빌드로 확인했습니다 | Windows `winget install Gyan.FFmpeg`, macOS `brew install ffmpeg`, Linux는 배포판 패키지 |
| bash(Git Bash) | 아래 명령 전부. **Windows는 Git Bash 기준**입니다(`cygpath`를 씁니다. macOS·Linux에서는 `LABW`를 `LAB`과 같은 경로로 두면 되는데 이 문서는 그렇게 돌려 보지 않았습니다) | Windows는 Git for Windows |
| git, 이 저장소의 클론 | 플러그인 폴더를 읽고 사본을 만듭니다 | `git clone https://github.com/Shubhamsaboo/awesome-llm-apps` |
| npm | **필요 없습니다.** 설치할 것이 없고, 시험도 `node --test`로 바로 돕니다 | 없음 |
| 웹 브라우저 · 진짜 화면 | **쓰지 않습니다.** 열면 화면이 찍힐 길이 생깁니다 | 없음 |
| `claude`·`codex` 같은 에이전트 CLI | 플러그인을 진짜로 쓸 때만. **이 문서는 설치도 실행도 하지 않았습니다** | 없음 |
| API 키 | **필요 없습니다.** | 없음 |

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 명령줄 | `doctor`·`record`·`render`·`assess-pr` 등 열네 명령으로 갈라 준다 | `plugins/open-capture/src/cli/index.mjs:242-548` |
| MCP 서버 | stdio JSON-RPC. 도구 열다섯 개의 정의와 인자 검사 | `plugins/open-capture/src/mcp/server.mjs:21-391` |
| 도구 실행 | 도구 이름으로 갈라 필요한 모듈을 그때 불러온다 | `plugins/open-capture/src/mcp/server.mjs:708-963` |
| 메시지 처리 | `initialize`·`tools/list`·`tools/call`, 모르는 method는 -32601 | `plugins/open-capture/src/mcp/server.mjs:968-1095` |
| 설정 | 자동 캡처 모드(ask·always·never)를 `preferences.json`에 원자적으로 쓴다 | `plugins/open-capture/src/mcp/prefs.mjs:20-119` |
| PR 판정 | 파일 경로·키워드·부정문·기존 미디어로 영상·그림 필요를 가른다 | `plugins/open-capture/src/mcp/pr-heuristics.mjs:285-452` |
| 각본 스키마 | Screenplay v1. 모르는 키는 모든 층에서 거부 | `plugins/open-capture/src/schema/screenplay.mjs:755-1184` |
| 시간 지도 | 원본 시각과 이야기 시각을 잇고 겹침·범위를 검사 | `plugins/open-capture/src/schema/timeline.mjs:89-468` |
| 영상 엔진 | 각본을 읽고 프레임마다 합성해 인코더로 보낸다 | `plugins/open-capture/src/media/render.mjs:141-317` |
| ffmpeg 쪽 | 도구 점검, 영상 읽기, 세 형식 인코더, GIF 두 번 패스 | `plugins/open-capture/src/media/ffmpeg.mjs:101-223`, `716-840`, `993-1040` |
| 녹화 | macOS·Linux·Windows 화면 캡처(소스로만 읽음) | `plugins/open-capture/src/media/recorder.mjs:553-618`, `787-1205` |
| 합성기 | 가리기 두 번, 카메라, 하이라이트·커서·배지·캡션 | `plugins/open-capture/src/compositor/overlay.mjs:907-966`, `1005-1187` |
| 카메라 | 임계 감쇠 스프링으로 키프레임 사이를 따라간다 | `plugins/open-capture/src/compositor/motion.mjs:46-145` |
| 주석·붙이기 | PNG에 하이라이트·캡션·가리기, Before/After 머리띠 | `plugins/open-capture/src/compositor/annotate.mjs:75-99`, `175-336` |
| 브라우저 녹화 | Playwright 페이지를 받아 CDP 화면 프레임과 입력을 기록(소스로만 읽음) | `plugins/open-capture/src/helpers/cdp-recorder.mjs:547-871` |
| 등록 파일 일곱 | 에이전트마다 스킬 경로와 MCP 서버 명령을 적는다 | `plugins/open-capture/.mcp.json:1-11` 외 |
| 스킬 여섯 | 에이전트에게 주는 작업 순서 문서 | `plugins/open-capture/skills/capture-edit/SKILL.md:1-130` 외 |
| 이 문서의 가드·확인 스크립트 | 가드, 매니페스트 표, MCP 클라이언트, 가리기 실험 | 코드 없음(Step 1~7에서 직접 만듦) |

## 단계별 진행

### Step 1. 실습 폴더와 가드를 만들고 `doctor`를 돌린다

**목적.** 플러그인의 사본을 만들고, 이 문서의 모든 `node`가 바깥에 닿지 못하게 가드를 겁니다. 그 위에서 `doctor`가 ffmpeg와 인코더를 알아보는지 봅니다.

**할 일.** 저장소의 부모 폴더에서 시작합니다(블록이 `cd awesome-llm-apps`로 들어갑니다). `LAB`은 저장소 밖의 새 폴더로, **공백이 없는** 자기 절대 경로로 바꿉니다. 블록은 `LAB`이 비었거나 자리 표시 값 그대로이거나 절대 경로가 아니거나 공백이 있거나 `.claude`·`.agents` 같은 에이전트 설정 폴더(또는 `CLAUDE_CONFIG_DIR`) 아래이면 폴더를 하나도 만들지 않고 멈춥니다(대소문자는 가리지 않습니다). 멈출 때는 `LAB` 변수도 지웁니다. 그래서 뒤 블록의 `"${LAB:?}/…"` 줄이 그 자리에서 실패하고, 거부된 자리에는 폴더도 파일도 생기지 않습니다. 환경 파일은 HOME·USERPROFILE·APPDATA·CLAUDE_CONFIG_DIR·TEMP를 이 폴더로 돌리고, 이 플러그인의 설정 폴더 `OPEN_CAPTURE_CONFIG_DIR`도 폴더 안으로 둡니다. 그래야 `prefs`가 진짜 `~/.config`를 건드리지 않습니다. 프록시 변수를 지우고 `NO_PROXY`를 루프백으로 둡니다. 마지막 두 줄이 중요합니다. `NODE_OPTIONS`의 `--import`가 가드를 **이 셸이 띄우는 모든 node**에 먼저 걸고(가드 파일이 없으면 node가 뜨지 않습니다), `oc`가 플러그인 CLI의 줄임 명령입니다.

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d171-lab          # 저장소 밖의 새 폴더(자기 절대 경로로 바꾼다)
_ok=1; _n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
case "$LAB" in ""|/path/to/*) echo "LAB을 자기 경로로 바꾸세요"; _ok=0 ;; esac
case "$LAB" in /*|[A-Za-z]:[/\\]*) ;; *) echo "LAB은 절대 경로여야 합니다: $LAB"; _ok=0 ;; esac
case "$LAB" in *" "*) echo "LAB에 공백이 있으면 안 됩니다: $LAB"; _ok=0 ;; esac
case "$(_n "$LAB")/" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.gemini/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $LAB"; _ok=0 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  _c=$(_n "$CLAUDE_CONFIG_DIR")
  case "$(_n "$LAB")/" in "${_c%/}"/*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; _ok=0 ;; esac
fi
[ "$_ok" = 1 ] && mkdir -p "$LAB/home" "$LAB/tmp" "$LAB/work" && cat > "$LAB/env.sh" <<'EOF'
# Day 171 작업 셸의 환경. 이 문서의 모든 명령은 이 파일을 불러온 셸에서 돌린다.
: "${REPO:?REPO를 먼저 정하세요}" "${LAB:?LAB을 먼저 정하세요}"
_n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
_lab=$(cd "$LAB" 2>/dev/null && pwd -P) || { echo "LAB 폴더가 없습니다: $LAB"; return 1; }
_low="$(_n "$_lab")/"
case "$_low" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.gemini/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $_lab"; return 1 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && _cfg=$(cd "$CLAUDE_CONFIG_DIR" 2>/dev/null && pwd -P); then
  _cfg="$(_n "$_cfg")/"
  case "$_low" in "$_cfg"*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; return 1 ;; esac
fi
export HOME="$LAB/home" USERPROFILE="$LAB/home" XDG_CONFIG_HOME="$LAB/home/.config"
export APPDATA="$LAB/home/AppData" LOCALAPPDATA="$LAB/home/AppData/Local"
export CLAUDE_CONFIG_DIR="$LAB/home/.claude" OPEN_CAPTURE_CONFIG_DIR="$LAB/home/oc-config"
export TEMP="$LAB/tmp" TMP="$LAB/tmp" TMPDIR="$LAB/tmp"
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost,::1 no_proxy=127.0.0.1,localhost,::1
export LABW=$(cygpath -m "$_lab")               # node에 넘기는 Windows 꼴 경로
export APP="$LAB/work/open-capture" APPW="$LABW/work/open-capture"
# 이 셸이 띄우는 모든 node가 가드를 먼저 불러온다(guard.mjs가 없으면 node가 뜨지 않는다)
export NODE_OPTIONS="${NODE_OPTIONS:+$NODE_OPTIONS }--import=file:///$LABW/guard.mjs"
oc() { node "$APPW/src/cli/index.mjs" "$@"; }   # open-capture CLI
EOF
[ "$_ok" = 1 ] && source "$LAB/env.sh" && cd "$LAB/work"
[ "$_ok" = 1 ] || unset LAB             # 점검에서 걸렸으면 LAB을 지운다: 뒤 블록의 "${LAB:?}/…" 줄이 모두 그 자리에서 실패한다
```

가드 `guard.mjs`는 두 가지를 막고, 막히는지 단언하고, 막은 것을 적습니다. 첫째, `Socket#connect`와 `fetch`가 루프백(`127.0.0.1`·`localhost`·`::1`) 밖으로 나가는 것을 막습니다. 둘째, 자식 프로세스를 막습니다. `powershell`·`gh`·`glab`·`curl`·`npm`·`claude`·`codex`·브라우저 같은 프로그램은 이름으로 거부하고, `ffmpeg`·`ffprobe`는 `gdigrab`·`x11grab`·`avfoundation` 같은 캡처 장치나 `desktop`·`title=` 입력, `http://` 같은 네트워크 주소가 인자에 있으면 거부합니다. 그리고 파일이 뜨자마자 예약 주소 `192.0.2.1`로 `net.connect`와 `fetch`를, 화면 캡처 입력과 `gh`를 일부러 시도해서 **넷 다 막히지 않으면 node가 그 자리에서 죽게** 합니다. ffmpeg 줄은 `-version`을 함께 줘서, 가드가 빠져도 ffmpeg가 입력을 열기 전에 끝납니다(ffmpeg의 일반 동작이며 이 문서가 가드 없이 시험해 보지는 않았습니다). 마지막으로, 막은 시도를 `lab-guard.log`에 적습니다. 연결과 자식 프로세스를 실제로 막는 것은 이 가드이고, 환경 파일은 홈·임시·설정 폴더와 프록시 변수만 돌립니다. 환경 파일만 불러서는 바깥이 막히지 않습니다. 이 가드는 이 문서가 만든 것으로 원본 플러그인에는 없습니다.

```bash
cat > "${LAB:?}/guard.mjs" <<'EOF'
// 독자용 가드. NODE_OPTIONS의 --import로 이 실습의 모든 node 프로세스에 먼저 걸린다.
import net from "node:net";
import cp from "node:child_process";
import path from "node:path";
import { promisify } from "node:util";
import { syncBuiltinESMExports } from "node:module";
import { appendFileSync } from "node:fs";

const LOOP = new Set(["127.0.0.1", "localhost", "::1"]);
const note = (s) => appendFileSync(process.env.LABW + "/lab-guard.log", s + "\n");
const block = (what) => Object.assign(new Error("lab guard blocked " + what), { code: "ELABGUARD" });

// 1) 루프백 밖 연결. net.connect·http·fetch는 모두 Socket#connect를 지나고, 인자는 배열 하나로 온다.
const hostOf = (args) => {
  const a = Array.isArray(args[0]) ? args[0] : args;
  const o = a[0];
  if (o && typeof o === "object") return o.path ? "localhost" : o.host ?? "localhost";
  if (typeof o === "string" && !/^\d+$/.test(o)) return "localhost";
  return typeof a[1] === "string" ? a[1] : "localhost";
};
const realConnect = net.Socket.prototype.connect;
net.Socket.prototype.connect = function (...args) {
  const host = hostOf(args);
  if (!LOOP.has(host)) { note("connect " + host + " blocked"); throw block("connect " + host); }
  return realConnect.apply(this, args);
};
const realFetch = globalThis.fetch;
globalThis.fetch = (input, init) => {
  const u = new URL(typeof input === "string" || input instanceof URL ? input : input.url);
  if (!LOOP.has(u.hostname) && u.hostname !== "[::1]") { note("fetch " + u.hostname + " blocked"); return Promise.reject(block("fetch " + u.hostname)); }
  return realFetch(input, init);
};

// 2) 자식 프로세스. 창·화면·네트워크·에이전트를 만지는 프로그램과, ffmpeg의 화면·장치·네트워크 입력을 막는다.
const DENY = new Set(["powershell", "pwsh", "gh", "glab", "curl", "wget", "ssh", "scp", "adb", "npm", "npx", "claude", "codex", "agy", "cursor", "gemini", "chrome", "msedge", "firefox", "chromium"]);
const FF_DEVICE = /(gdigrab|ddagrab|dshow|vfwcap|avfoundation|x11grab|kmsgrab|v4l2|[a-z]+:\/\/|(?:https?|rtmps?|rtsp|tcp|udp|srt|ftp):)/i;
const why = (file, args) => {
  const name = path.basename(String(file)).toLowerCase().replace(/\.(exe|cmd|bat)$/, "");
  if (DENY.has(name)) return "program " + name;
  if (/^ff(mpeg|probe)$/.test(name) && (args.some((a) => /^(desktop|title=.*|video=.*|audio=.*)$/i.test(a)) || FF_DEVICE.test(args.join(" ")))) return name + " device/network input";
  return null;
};
const guardCall = (name, split) => {
  const real = cp[name];
  const check = (a) => { const w = why(...split(a)); if (w) { note("spawn blocked: " + w); throw block(w); } };
  const fn = function (...a) { check(a); return real.apply(this, a); };
  if (name === "execFile" || name === "exec") {    // promisify(execFile)은 {stdout, stderr}를 돌려주는 모양이 따로 있다
    const viaCallback = (...a) => new Promise((ok, no) => real(...a, (e, stdout, stderr) => (e ? no(Object.assign(e, { stdout, stderr })) : ok({ stdout, stderr }))));
    const original = real[promisify.custom] ?? viaCallback;
    fn[promisify.custom] = (...a) => { try { check(a); } catch (e) { return Promise.reject(e); } return original(...a); };
  }
  cp[name] = fn;
};
for (const n of ["spawn", "spawnSync", "execFile", "execFileSync"]) guardCall(n, (a) => [a[0], Array.isArray(a[1]) ? a[1].map(String) : []]);
for (const n of ["exec", "execSync"]) guardCall(n, (a) => { const w = String(a[0]).split(/\s+/); return [w[0], w.slice(1)]; });
syncBuiltinESMExports();

// 예약 주소와 화면 캡처 입력을 먼저 시도해 본다. 하나라도 막히지 않으면 여기서 멈춘다.
// (ffmpeg의 -version은 입력을 열기 전에 끝나므로, 가드가 빠져도 화면은 열리지 않는다.)
const mustBlock = async (what, fn) => {
  try { await fn(); } catch (e) { if ((e.code ?? e.cause?.code) === "ELABGUARD") return; throw e; }
  throw new Error("가드가 막지 않았습니다 (" + what + ")");
};
await mustBlock("net.connect", () => net.connect({ host: "192.0.2.1", port: 9 }));
await mustBlock("fetch", () => fetch("http://192.0.2.1/"));
await mustBlock("ffmpeg gdigrab", () => cp.spawnSync("ffmpeg", ["-version", "-f", "gdigrab", "-i", "desktop"]));
await mustBlock("gh", () => cp.spawnSync("gh", ["--version"]));
EOF
[ -e "${LAB:?}/work/open-capture" ] || cp -r "${REPO:?}/plugins/open-capture" "${LAB:?}/work/open-capture"
ls -A "${LAB:?}/work/open-capture"
oc doctor
oc doctor --json | grep -E '"(ok|ready|libvpx-vp9|libopus|libx264|aac|gif|drawtext|hstack|palettegen|tpad)":'
cat "${LAB:?}/lab-guard.log"
```

![Step 1까지의 구성](diagrams/step1.svg)

**확인.** 사본에 `ls -A`가 한 줄에 하나씩 `.claude-plugin`·`.codex-plugin`·`.cursor-plugin`·`.gitignore`·`.mcp.json`·`assets`·`LICENSE`·`mcp_config.json`·`package.json`·`plugin.json`·`README.md`·`skills`·`src`·`tests`를 보여 주고, `doctor`는 다음과 같이 끝납니다. 빌드 이름과 Node 버전은 자기 PC 값입니다.

```text
open-capture v0.1.0 (win32/x64, Node v24.12.0)
ffmpeg: 2025-12-22-git-c50e5c7778-full_build-www.gyan.dev
ffprobe: 2025-12-22-git-c50e5c7778-full_build-www.gyan.dev
ready: yes
  "ok": true,
    "libvpx-vp9": true,
    "libopus": true,
    "libx264": true,
    "aac": true,
    "gif": true
    "drawtext": true,
    "hstack": true,
    "palettegen": true,
    "tpad": true
  "ready": true
```

`lab-guard.log`에는 `connect 192.0.2.1 blocked`, `fetch 192.0.2.1 blocked`, `spawn blocked: ffmpeg device/network input`, `spawn blocked: program gh` 네 줄이 **node가 뜰 때마다** 한 벌씩 쌓입니다. 여기까지 node가 둘(`doctor` 두 번) 돌았으니 여덟 줄입니다. 이 네 종류가 가드 자신의 점검이고, 플러그인이 막힌 것은 아닙니다. 작성자의 첫 실습 폴더에서는 이 로그가 246줄(예순 개가 넘는 node 프로세스)까지 쌓였는데, 이 네 종류 말고는 한 줄도 없었습니다. 다만 이 로그는 "가드가 본 시도"일 뿐 모든 시도의 증명은 아닙니다.

가드의 줄을 빼 보면 어떻게 되는지도 작성자가 따로 재 봤습니다. 이 시험은 독자 명령이 아니고, 작성자의 상자에는 바깥 가드가 한 겹 더 있었다는 점을 먼저 밝힙니다. 연결을 막는 줄만 빼자 node가 `가드가 막지 않았습니다 (net.connect)`로 죽었고, 자식 프로세스를 막는 줄을 빼자 상자의 가드가 먼저 막아 node가 죽었으며(독자에게는 위 `mustBlock`이 같은 일을 합니다), `guard.mjs` 파일을 치우자 node는 `ERR_MODULE_NOT_FOUND`로 시작하지 않았습니다. 어느 쪽이든 앱이 도는 데까지 가지 않습니다.

**가드를 쓰는 이유가 하나 더 있습니다.** 플러그인은 `execFile`을 `promisify`로 감싸 씁니다(`plugins/open-capture/src/media/ffmpeg.mjs:11`). 작성자의 실습 상자에 있던 가드가 처음에 `execFile`을 그냥 덮어써서 이 모양이 사라졌고(그 가드는 뒤에 고쳐졌습니다), `doctor`가 `ready: no`와 모든 인코더 `false`를 냈습니다. ffmpeg가 있는데도 그렇게 나옵니다. 위 가드가 `promisify.custom`을 되살려 두는 것이 그 때문입니다. 나중에 가드를 직접 고치다 `ready: no`가 나오면 이 줄을 먼저 보세요.

### Step 2. 등록 파일 일곱 개와 스킬 여섯 개를 읽는다

**목적.** 같은 플러그인이 에이전트마다 어떻게 등록되는지, 스킬이 각각 무엇을 맡는지 봅니다.

**읽기(소스로 확인).** 플러그인 루트에는 등록 파일이 일곱 개 있습니다. Claude Code용 `.claude-plugin/plugin.json`, Codex용 `.codex-plugin/plugin.json`, Cursor용 `.cursor-plugin/plugin.json`, 공용 `plugin.json`, MCP 서버만 적은 `.mcp.json`과 `mcp_config.json`, 그리고 `package.json`입니다. Claude Code 쪽을 먼저 보면 이상한 점이 있습니다. `.claude-plugin/plugin.json`은 이름·버전·설명·키워드만 있고 스킬도 MCP 서버도 적혀 있지 않습니다. Claude Code 문서(plugins-reference, 이 문서를 쓸 때 웹에서 읽었습니다)에 따르면 매니페스트는 선택 사항이고, `skills/`는 기본으로 훑고, 플러그인 루트의 `.mcp.json`을 먼저 읽어 매니페스트의 `mcpServers`와 합칩니다. 그래서 위 파일이 비어 보여도 두 가지가 약속된 자리로 들어옵니다. 이 서버의 `.mcp.json`은 다음과 같습니다.

`plugins/open-capture/.mcp.json:1-11`

```json
{
  "mcpServers": {
    "open-capture": {
      "command": "node",
      "args": [
        "${CLAUDE_PLUGIN_ROOT}/src/cli/index.mjs",
        "mcp"
      ]
    }
  }
}
```

`${CLAUDE_PLUGIN_ROOT}`는 Claude Code 문서가 "플러그인이 설치된 곳의 절대 경로"라고 하는 변수입니다. 이 문서는 플러그인을 설치하지 않았으니, 이 변수가 실제로 채워지는 모습은 보지 못했습니다.

**할 일.** 일곱 파일이 무엇을 등록하는지, 스킬 폴더에 무엇이 있는지 한 표로 찍는 스크립트를 만듭니다. 파일을 읽기만 합니다.

```bash
cat > "${LAB:?}/manifests.mjs" <<'EOF'
// 매니페스트 일곱 개가 무엇을 등록하는지, 스킬 여섯의 이름과 줄 수를 한 표로 찍는다. 파일을 읽기만 한다.
import { readFileSync, readdirSync, existsSync } from "node:fs";
const root = process.env.APPW;
const files = [".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json", "plugin.json", ".mcp.json", "mcp_config.json", "package.json"];
for (const f of files) {
  const j = JSON.parse(readFileSync(`${root}/${f}`, "utf8"));
  const servers = j.mcpServers ? Object.entries(j.mcpServers).map(([k, s]) => `${k}: ${s.command} ${s.args.join(" ")}`).join("; ") : "-";
  console.log(`${f.padEnd(28)} skills=${String(j.skills ?? "-").padEnd(10)} mcpServers=${servers}`);
}
console.log("bin:", JSON.stringify(JSON.parse(readFileSync(`${root}/package.json`, "utf8")).bin));
console.log("--- skills/");
for (const d of readdirSync(`${root}/skills`).sort()) {
  const text = readFileSync(`${root}/skills/${d}/SKILL.md`, "utf8");
  const name = text.match(/^name:\s*(.+)$/m)?.[1];
  const refs = existsSync(`${root}/skills/${d}/references`) ? readdirSync(`${root}/skills/${d}/references`).join(",") : "-";
  console.log(`${d.padEnd(20)} name=${name.padEnd(20)} ${String(text.split("\n").length - (text.endsWith("\n") ? 1 : 0)).padStart(3)}줄  references=${refs}`);
}
EOF
node "${LABW:?}/manifests.mjs"
```

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 다음과 같이 나옵니다.

```text
.claude-plugin/plugin.json   skills=-          mcpServers=-
.codex-plugin/plugin.json    skills=./skills/  mcpServers=open-capture: open-capture mcp
.cursor-plugin/plugin.json   skills=./skills/  mcpServers=open-capture: node ./src/cli/index.mjs mcp
plugin.json                  skills=-          mcpServers=-
.mcp.json                    skills=-          mcpServers=open-capture: node ${CLAUDE_PLUGIN_ROOT}/src/cli/index.mjs mcp
mcp_config.json              skills=-          mcpServers=open-capture: node ${PLUGIN_ROOT}/src/cli/index.mjs mcp
package.json                 skills=-          mcpServers=-
bin: {"open-capture":"./src/cli/index.mjs"}
--- skills/
capture-edit         name=capture-edit         130줄  references=screenplay-contract.md
capture-plan         name=capture-plan          82줄  references=-
capture-pr-offer     name=capture-pr-offer      84줄  references=-
capture-screenshot   name=capture-screenshot   122줄  references=-
capture-share        name=capture-share         76줄  references=github.md,gitlab.md
capture-video        name=capture-video        103줄  references=action-timing.md
```

같은 서버가 세 가지로 불립니다. Claude Code와 Cursor, `mcp_config.json`을 읽는 쪽은 `node …/src/cli/index.mjs mcp`로 파일을 직접 가리킵니다. Codex는 `open-capture mcp`로 **이름**을 부르는데, 이 이름은 `package.json`의 `bin`이 있어야 풀립니다. 원본 README는 이를 위해 `npm link` 같은 설치 단계를 안내합니다. 이 문서는 돌리지 않았습니다.

스킬 여섯은 에이전트에게 주는 작업 순서 문서이고, 사람이 아니라 에이전트가 읽습니다. 원본 문서를 읽고 맡은 일을 이렇게 정리했습니다.

| 스킬 | 맡은 일 |
|---|---|
| `capture-plan` | 무엇을 찍을지 정한다. 형식 고르기, 세 장면 샷 리스트, **찍기 전 개인정보·정리 점검**, 의미 색 고르기, 녹화 전 확인 |
| `capture-video` | 영상으로 찍는다. 브라우저면 CDP 기록기로, 데스크톱 앱이면 네이티브 캡처로 |
| `capture-edit` | 각본을 쓰고, 검증하고, 렌더하고, 미리보기 프레임으로 확인한다. 계약은 `references/screenplay-contract.md` |
| `capture-screenshot` | 그림 한 장이나 Before/After. 찍기, 주석, 붙이기 |
| `capture-pr-offer` | PR이 보이는 변경인지 `assess-pr`로 가르고, 저장된 설정과 짝지어 제안·자동 초안·건너뜀을 정한다 |
| `capture-share` | 승인된 결과를 GitHub·GitLab에 올린다. 문서 맨 앞에 **필수 승인 관문**이 있어, 사용자가 로컬 초안을 보고 명시적으로 승인하기 전에는 업로드·브랜치·푸시·PR 본문 수정을 하지 말라고 못 박는다 |

이 문서는 스킬을 에이전트에 연결해 돌려 보지 않았습니다. 위 표는 스킬 본문을 읽은 것이고, 에이전트가 실제로 그대로 따르는지는 모릅니다.

### Step 3. MCP 서버에 직접 말을 건다

**목적.** 에이전트가 하듯이 서버를 자식 프로세스로 띄우고, JSON-RPC를 직접 보내 도구 목록과 오류의 모양을 봅니다.

**읽기(소스로 확인).** 서버는 표준 입력으로 JSON-RPC 2.0을 받습니다. 한 줄에 한 메시지인 방식과 `Content-Length` 머리말 방식을 모두 알아듣고, 한 메시지는 16 MiB까지입니다. 프로토콜 버전은 세 가지(`2024-11-05`, `2025-03-26`, `2025-06-18`)를 받고, 모르는 버전을 요청하면 `2024-11-05`로 답합니다(`plugins/open-capture/src/mcp/server.mjs:16`, `999`). 도구 인자는 정의된 속성 집합과 맞춰 봅니다.

`plugins/open-capture/src/mcp/server.mjs:379-391`

```js
const TOOL_ALLOWED_ARGS = Object.fromEntries(
  TOOL_DEFINITIONS.map((t) => [t.name, new Set(Object.keys(t.inputSchema?.properties ?? {}))])
);

function assertNoExtraProperties(toolName, args) {
  const allowed = TOOL_ALLOWED_ARGS[toolName];
  if (!allowed) return;
  for (const key of Object.keys(args)) {
    if (!allowed.has(key)) {
      throw new Error(`Unknown parameter "${key}" for tool "${toolName}".`);
    }
  }
}
```

화면에 닿는 도구는 **부를 때까지 모듈을 불러오지 않습니다.**

`plugins/open-capture/src/mcp/server.mjs:746-752`

```js
    case "capture_list_sources": {
      const rawReq = args.request_permission;
      validateOptionalBoolean(rawReq, "request_permission");
      const { listCaptureSources } = await import("../media/recorder.mjs");
      const requestPermission = Boolean(rawReq ?? false);
      return await listCaptureSources({ requestPermission });
    }
```

`capture_screenshot`·`capture_record`도 같은 꼴입니다. 그래서 서버를 띄워 `tools/list`만 받는 동안은 녹화 함수가 하나도 실행되지 않습니다(`doctor`·`render` 쪽 모듈이 `recorder.mjs`를 정적으로 불러오는 경우는 있지만 함수가 실행되지는 않습니다). 이 문서는 이 도구 셋을 **부르지 않았습니다.**

**할 일.** 서버를 띄우고 말을 거는 클라이언트를 만듭니다. 호출하는 도구는 화면과 무관한 것(`capture_assess_pr`, 자동 캡처 설정 읽기·쓰기)과 일부러 실패하게 만든 호출 넷(도구 셋은 `isError`, method 하나는 -32601)입니다. 설정은 `OPEN_CAPTURE_CONFIG_DIR` 덕에 실습 폴더 안에 씁니다.

```bash
cat > "${LAB:?}/mcp.mjs" <<'EOF'
// open-capture의 stdio MCP 서버를 자식 프로세스로 띄워, JSON-RPC를 한 줄씩 보내고 응답을 짧게 찍는다.
import { spawn } from "node:child_process";
const server = spawn(process.execPath, [process.env.APPW + "/src/cli/index.mjs", "mcp"], { stdio: ["pipe", "pipe", "inherit"] });
const waiting = new Map();
let buf = "";
server.stdout.on("data", (d) => {
  buf += d;
  for (let i; (i = buf.indexOf("\n")) >= 0; ) {
    const msg = JSON.parse(buf.slice(0, i));
    buf = buf.slice(i + 1);
    waiting.get(msg.id)?.(msg);
  }
});
let nextId = 0;
const send = (method, params) => new Promise((resolve) => {
  const id = ++nextId;
  waiting.set(id, resolve);
  server.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
});
const tool = async (name, args) => {
  const r = (await send("tools/call", { name, arguments: args })).result;
  return { isError: r.isError === true, ...JSON.parse(r.content[0].text) };
};

const init = (await send("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "lab", version: "0" } })).result;
console.log("initialize:", init.protocolVersion, JSON.stringify(init.serverInfo), JSON.stringify(init.capabilities));
server.stdin.write(JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }) + "\n"); // id가 없으면 응답도 없다

const tools = (await send("tools/list", {})).result.tools;
console.log(`tools/list: ${tools.length}개`);
for (const t of tools) console.log(`  ${t.name.padEnd(28)} 필수=[${(t.inputSchema.required ?? []).join(",")}] 인자=[${Object.keys(t.inputSchema.properties).join(",")}]`);

const pr = await tool("capture_assess_pr", { title: "Animate the command palette dialog", changed_files: ["src/Palette.tsx", "src/Palette.test.tsx"] });
console.log("assess_pr:", pr.eligibility, pr.suggested_format, pr.recommended_action, JSON.stringify(pr.matched_files));
console.log("get:", (await tool("capture_get_auto_capture", {})).auto_capture);
const set = await tool("capture_set_auto_capture", { mode: "ask" });
console.log("set:", set.auto_capture, set.config_path.replaceAll("\\", "/").split("/").slice(-3).join("/"));
console.log("get:", (await tool("capture_get_auto_capture", {})).auto_capture);

console.log("--- 실패하는 호출들");
console.log("낯선 인자 :", JSON.stringify(await tool("capture_doctor", { foo: 1 })));
console.log("낯선 도구 :", JSON.stringify(await tool("capture_nope", {})));
console.log("잘못된 mode:", JSON.stringify(await tool("capture_set_auto_capture", { mode: "sometimes" })));
console.log("낯선 method:", JSON.stringify((await send("resources/list", {})).error));
server.stdin.end();
server.on("exit", (code) => console.log("서버 종료 코드:", code));
EOF
node "${LABW:?}/mcp.mjs"
```

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 다음과 같이 나옵니다.

```text
initialize: 2025-06-18 {"name":"open-capture","version":"0.1.0"} {"tools":{"listChanged":false}}
tools/list: 15개
  capture_doctor               필수=[] 인자=[]
  capture_schema               필수=[] 인자=[target]
  capture_list_sources         필수=[] 인자=[request_permission]
  capture_screenshot           필수=[output] 인자=[output,screen,window,cursor]
  capture_annotate             필수=[input,output] 인자=[input,output,annotations,annotations_path]
  capture_record               필수=[output,duration_ms] 인자=[output,screen,window,fps,duration_ms,cursor,system_audio]
  capture_encode_cdp           필수=[manifest_path,output] 인자=[manifest_path,output,fps]
  capture_inspect_video        필수=[path] 인자=[path]
  capture_validate_screenplay  필수=[] 인자=[screenplay_path,screenplay]
  capture_render_demo          필수=[output] 인자=[screenplay_path,screenplay,output,format]
  capture_render_frame         필수=[at_ms,output] 인자=[screenplay_path,screenplay,at_ms,output]
  capture_stitch_comparison    필수=[before,after,output] 인자=[before,after,output,before_label,after_label]
  capture_assess_pr            필수=[] 인자=[title,body,changed_files,diff_text]
  capture_get_auto_capture     필수=[] 인자=[]
  capture_set_auto_capture     필수=[mode] 인자=[mode]
assess_pr: visual video offer ["src/Palette.tsx"]
get: null
set: ask home/oc-config/preferences.json
get: ask
--- 실패하는 호출들
낯선 인자 : {"isError":true,"error":"Unknown parameter \"foo\" for tool \"capture_doctor\".","tool":"capture_doctor"}
낯선 도구 : {"isError":true,"error":"Unknown tool: \"capture_nope\"","tool":"capture_nope"}
잘못된 mode: {"isError":true,"error":"Invalid auto_capture mode \"sometimes\". Expected one of: ask, always, never, or null to reset.","tool":"capture_set_auto_capture"}
낯선 method: {"code":-32601,"message":"Method not found: resources/list"}
서버 종료 코드: 0
```

세 가지를 읽습니다. 첫째, 도구 열다섯 개 가운데 **녹화와 캡처 셋**(`capture_list_sources`·`capture_screenshot`·`capture_record`)이 화면에 닿고, 나머지 열둘은 파일·ffmpeg·설정 파일만 씁니다. 둘째, `assess_pr`의 `matched_files`에 시험 파일 `Palette.test.tsx`가 없습니다. 시험·스토리·생성물 경로는 UI 파일로 세지 않기 때문입니다(Step 7). 셋째, 실패한 도구 호출은 `isError: true`가 **`result` 안에** 들어 있고, 낯선 method만 JSON-RPC `error`(-32601)로 옵니다. 에이전트는 이 둘을 다르게 다뤄야 합니다. 서버는 `initialize` 직후 `notifications/initialized`를 받아도 응답하지 않고(id가 없습니다), 표준 입력이 닫히면 종료 코드 0으로 끝납니다.

### Step 4. 합성 녹화를 만들고 각본을 검증한다

**목적.** 화면을 찍지 않고도 편집 쪽 전부를 돌릴 수 있는 입력을 만들고, 각본이 어떤 규칙으로 검증되는지 깨뜨려 봅니다.

**읽기(소스로 확인).** 편집의 입력은 **각본**(Screenplay v1) 한 장입니다. 녹화 파일과 그 위의 사건(`events`: 이동·클릭·타이핑·단축키 등 일곱 종류), 자를 구간과 속도(`clips`), 표지 시각, 카메라 키프레임, 캡션, 하이라이트, 가리기를 JSON으로 적습니다. 스키마는 모든 층에서 `additionalProperties: false`이고 `checkAllowedKeys`로 모르는 키를 거부합니다(`plugins/open-capture/src/schema/screenplay.mjs:755-1184`). 스키마를 통과하면 시간 지도를 만듭니다. 이야기(story)의 길이는 구간 길이를 속도로 나눈 합이고, 프레임 수는 이야기 프레임에 표지 한 장을 더한 것입니다. 표지 시각은 이야기 길이보다 작아야 하고, 단축키 사건이 잘리지 않은 구간에 있으면 `platform`이 있어야 하고, 사각형은 녹화 안에 있어야 하고, 캡션 구간끼리 겹치면 안 됩니다(`plugins/open-capture/src/schema/timeline.mjs:89-468`).

**할 일.** ffmpeg의 `testsrc2` 생성기로 640×360, 30fps, 8초짜리 합성 녹화를 만듭니다. 화면도 장치도 열지 않습니다. 그리고 `inspect`로 읽어 봅니다.

```bash
mkdir -p "${LAB:?}/work/take"
cat > "${LAB:?}/mkclip.mjs" <<'EOF'
// 합성 녹화 하나를 만든다. ffmpeg의 가짜 영상 생성기(lavfi testsrc2)만 쓰므로 화면이나 장치를 열지 않는다.
import { spawnSync } from "node:child_process";
const out = process.argv[2];
const args = ["-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=8",
  "-c:v", "libvpx-vp9", "-crf", "36", "-b:v", "0", "-cpu-used", "8", "-pix_fmt", "yuv420p", out];
const r = spawnSync("ffmpeg", args, { encoding: "utf8" });
if (r.status !== 0) { console.error(r.stderr || r.error); process.exit(1); }
console.log("만듦:", out);
EOF
node "${LABW:?}/mkclip.mjs" "${LABW:?}/work/take/recording.webm"
oc inspect "${LABW:?}/work/take/recording.webm"
oc inspect "${LABW:?}/work/take/recording.webm" --json | grep -E '"(width|height|duration_ms|fps|codec|pixel_format|audio_streams)"'
```

출력의 경로 부분은 자기 `LAB` 값이 찍히고, 아래는 `…`로 줄였습니다.

```text
만듦: …/work/take/recording.webm
…\work\take\recording.webm: 640x360 @ 30fps, 8000ms, codec=vp9, pix_fmt=yuv420p, audio_streams=0, 713108 bytes
  "width": 640,
  "height": 360,
  "duration_ms": 8000,
  "fps": 30,
  "codec": "vp9",
  "pixel_format": "yuv420p",
  "audio_streams": 0,
```

바이트 수는 인코더 버전에 따라 다를 수 있습니다. 이제 각본을 씁니다. 사건 여섯(그 가운데 클릭 하나는 일부러 잘릴 자리에 둡니다), 구간 셋(가운데는 5배속), 카메라 키프레임 셋, 캡션 둘, 하이라이트 하나, 가리기 하나입니다. 같이 만드는 `story.mjs`는 `validate --json`의 결과에서 시간 지도를 읽어 한 눈에 찍습니다.

```bash
cat > "${LAB:?}/work/take/screenplay.json" <<'EOF'
{
  "version": 1,
  "recording": {
    "path": "recording.webm",
    "platform": "windows",
    "dimensions": { "width": 640, "height": 360 },
    "events": [
      { "type": "move", "source_ms": 200, "position": { "x": 90, "y": 80 } },
      { "type": "click", "source_ms": 1000, "position": { "x": 330, "y": 120 } },
      { "type": "typing", "source_ms": 1400, "display": { "mode": "protected" } },
      { "type": "shortcut", "source_ms": 1800, "key": "K", "modifiers": ["CTRL"] },
      { "type": "click", "source_ms": 4000, "position": { "x": 500, "y": 300 } },
      { "type": "click", "source_ms": 7800, "position": { "x": 100, "y": 300 } }
    ]
  },
  "edit": {
    "clips": [
      { "start_ms": 0, "end_ms": 2500, "speed": 1 },
      { "start_ms": 2500, "end_ms": 6000, "speed": 5 },
      { "start_ms": 6000, "end_ms": 7500, "speed": 1 }
    ],
    "cover": { "at_ms": 4000 },
    "camera": [
      { "at_ms": 0, "center": { "x": 320, "y": 180 }, "zoom": 1 },
      { "at_ms": 600, "center": { "x": 330, "y": 130 }, "zoom": 2 },
      { "at_ms": 2600, "center": { "x": 320, "y": 180 }, "zoom": 1 }
    ],
    "captions": [
      { "start_ms": 300, "end_ms": 2300, "text": "Open the filter and type a query." },
      { "start_ms": 2600, "end_ms": 4500, "text": "Results update after the wait." }
    ],
    "highlights": [
      { "start_ms": 900, "end_ms": 2100, "rect": { "x": 300, "y": 100, "width": 140, "height": 50 } }
    ],
    "redactions": [
      { "start_ms": 0, "end_ms": 4700, "rect": { "x": 330, "y": 100, "width": 100, "height": 40 } }
    ],
    "style": { "accent": "#4a8fff" }
  },
  "render": { "width": 320, "fps": 10 }
}
EOF
cat > "${LAB:?}/story.mjs" <<'EOF'
// `oc validate --json`의 결과 파일을 읽어 시간 지도를 한눈에 찍는다.
import { readFileSync } from "node:fs";
const r = JSON.parse(readFileSync(process.argv[2], "utf8"));
if (!r.valid) { console.log("valid: false", JSON.stringify(r.errors)); process.exit(1); }
const t = r.timeline;
console.log(`story ${t.story_duration_ms}ms, 프레임 ${t.story_frames}+표지 1 = ${t.total_frames}, 출력 ${t.output_dimensions.width}x${t.output_dimensions.height} @ ${t.fps}fps, 표지 at ${t.cover_at_ms}ms`);
for (const s of t.segments) console.log(`  clip ${s.clipIndex}: source ${s.sourceStartMs}-${s.sourceEndMs} x${s.speed} -> story ${s.storyStartMs}-${s.storyEndMs}`);
for (const e of t.mapped_events) console.log(`  ${e.type.padEnd(8)} source ${String(e.source_ms).padStart(4)} -> story ${e.omitted ? "(잘려 나감)" : e.story_ms}`);
EOF
TAKE="${LABW:?}/work/take"
oc validate "$TAKE/screenplay.json"
oc validate "$TAKE/screenplay.json" --json > "${LAB:?}/validate.json"
node "${LABW:?}/story.mjs" "${LABW:?}/validate.json"
```

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 다음과 같이 나옵니다.

```text
Valid screenplay: story=4700ms, frames=48, events=6
story 4700ms, 프레임 47+표지 1 = 48, 출력 320x180 @ 10fps, 표지 at 4000ms
  clip 0: source 0-2500 x1 -> story 0-2500
  clip 1: source 2500-6000 x5 -> story 2500-3200
  clip 2: source 6000-7500 x1 -> story 3200-4700
  move     source  200 -> story 200
  click    source 1000 -> story 1000
  typing   source 1400 -> story 1400
  shortcut source 1800 -> story 1800
  click    source 4000 -> story 2800
  click    source 7800 -> story (잘려 나감)
```

이야기 길이는 2500 + 3500÷5 + 1500 = 4700ms이고, 10fps라 47프레임에 표지 한 장을 더해 48입니다. 5배속 구간(원본 2500~6000)의 클릭은 원본 4000ms가 이야기 2800ms로 들어오고, 원본 7500ms 뒤에 있는 클릭은 구간 밖이라 잘려 나갑니다. 이제 이 각본을 한 군데씩 깨뜨려 거부되는 모양을 봅니다.

```bash
cat > "${LAB:?}/variants.mjs" <<'EOF'
// 올바른 screenplay.json에서 한 군데씩만 망가뜨린 사본 다섯 개를 만든다.
import { readFileSync, writeFileSync } from "node:fs";
const dir = process.env.LABW + "/work/take";
const base = JSON.parse(readFileSync(dir + "/screenplay.json", "utf8"));
const make = (name, edit) => {
  const p = structuredClone(base);
  edit(p);
  writeFileSync(`${dir}/bad-${name}.json`, JSON.stringify(p, null, 2));
};
make("capture", (p) => { p.capture = { source_manifest: "manifest.json" }; });   // 사이드카 전체를 붙여 넣어 capture 객체가 딸려 온 경우
make("platform", (p) => { p.recording.platform = null; });                // 단축키가 잘리지 않은 구간에 있는데 platform이 없는 경우
make("overlap", (p) => { p.edit.captions[1].start_ms = 2200; p.edit.cover.at_ms = 4700; });
make("bounds", (p) => { p.edit.redactions[0].rect.x = 600; });            // 640 너비 밖으로 나가는 가리기
make("fraction", (p) => { p.edit.camera[1].at_ms = 600.5; });
EOF
node "${LABW:?}/variants.mjs"
for n in capture platform overlap bounds fraction; do
  echo "== bad-$n"
  oc validate "${LABW:?}/work/take/bad-$n.json"
done
```

```text
== bad-capture
Invalid screenplay (schema):
  - /capture: Unknown property "capture".
== bad-platform
Invalid screenplay (timeline):
  - /recording/platform: Platform ('macos', 'windows', or 'linux') is required when displaying shortcut events.
== bad-overlap
Invalid screenplay (timeline):
  - /edit/cover/at_ms: Cover at_ms (4700) must be less than story duration (4700).
  - /edit/captions/1/start_ms: Caption interval [2200, 4500) overlaps with caption 0 [300, 2300); caption intervals must not overlap.
== bad-bounds
Invalid screenplay (timeline):
  - /edit/redactions/0/rect: Overlay rect (600, 100, 100x40) exceeds recording bounds (640x360).
== bad-fraction
Invalid screenplay (schema):
  - /edit/camera/1/at_ms: Must be an integer >= 0.
```

괄호의 `schema`와 `timeline`이 두 겹 검증의 어느 쪽에서 걸렸는지입니다. `capture`와 `fraction`은 스키마에서, 나머지 셋은 시간 지도에서 걸립니다. 에이전트가 각본을 고치려면 이 `/edit/captions/1/start_ms` 같은 경로가 어디를 고칠지 알려 주는 단서입니다. 이 사본의 `capture` 객체는 CDP 녹화를 `encode-capture`로 인코딩할 때 옆에 쓰이는 메타데이터에서 딸려 온 모양을 흉내 낸 것입니다(`plugins/open-capture/src/media/render.mjs:890-901`).

### Step 5. 프레임을 뽑고, 두 번 가리기를 잰다

**목적.** 각본이 한 프레임으로 어떻게 그려지는지 보고, 가리기를 왜 두 번 하는지 숫자로 확인합니다.

**읽기(소스로 확인).** 한 프레임은 `composeFrame` 하나로 그려지고 그 안에서 단계가 순서대로 일어납니다. 1단계는 **확대하기 전의 원본 위에 마스크를 칩니다**(1차 가리기).

`plugins/open-capture/src/compositor/overlay.mjs:1029-1040`

```js
  // Stage 1: Privacy Pass 1 — redact recording pixels BEFORE bicubic resampling
  let workSrc = srcRgba;
  const hasActiveRedactions = redactions.some((r) =>
    isOverlayActive(r, storyMs, effectiveStoryDurationMs)
  );
  if (hasActiveRedactions) {
    workSrc = new Uint8Array(srcRgba);
    applyRedactionsRGBA(workSrc, srcW, srcH, redactions, storyMs, null, {
      preResample: true,
      storyDurationMs: effectiveStoryDurationMs,
    });
  }
```

2단계가 카메라 위치를 계산하고 3차 보간(Catmull-Rom 쌍삼차)으로 확대하고, 3~7단계가 하이라이트·커서·클릭 물결·입력 배지·빨리감기 배지·캡션을 얹습니다. 마지막 8단계가 **다시 한 번 마스크를 칩니다**.

`plugins/open-capture/src/compositor/overlay.mjs:1179-1184`

```js
  // Stage 8: Privacy Pass 2 — re-apply redactions in viewport space AFTER all overlays
  if (hasActiveRedactions) {
    applyRedactionsRGBA(rgba, dstW, dstH, redactions, storyMs, transform, {
      storyDurationMs: effectiveStoryDurationMs,
    });
  }
```

마스크 색은 `#111318`, 곧 RGBA `[17, 19, 24, 255]`입니다(`plugins/open-capture/src/compositor/overlay.mjs:14-15`). 주석만 보면 이유가 두 가지로 읽힙니다. 확대(보간)가 마스크 자리 밖 이웃 픽셀에 비밀을 번지게 할 수 있어서 **먼저** 칠하고, 하이라이트 같은 그림이 마스크 위에 겹쳐 비밀을 되살릴 수 있어서 **나중에** 또 칩니다. 이 말이 맞는지 직접 재 봅니다.

![합성기 안의 순서](diagrams/extra-compose.svg)

**할 일.** 비밀 자리(가리기 사각형) 안만 다르고 나머지는 같은 두 원본 A와 B를 만들어, 합성 방식 셋으로 각각 그린 뒤 출력이 얼마나 다른지, 마스크 안에 마스크 아닌 픽셀이 남는지를 셉니다. 합성기 함수를 파일 경로로 불러 쓰는 스크립트입니다.

```bash
cat > "${LAB:?}/redact-check.mjs" <<'EOF'
// 두 번 가리기를 한 장면에서 잰다. 플러그인의 합성기(composeFrame)와 부품 함수를 파일로 불러 쓴다.
// 비밀 자리(rect 안)만 다른 두 원본 A·B를 같은 편집으로 합성해, 출력이 얼마나 달라지는지 센다.
import { pathToFileURL } from "node:url";
const load = (f) => import(pathToFileURL(process.env.APPW + "/src/" + f).href);
const { composeFrame, applyRedactionsRGBA, resampleBicubicRGBA, REDACTION_RGBA } = await load("compositor/overlay.mjs");
const { evaluateCamera } = await load("compositor/motion.mjs");

const W = 640, H = 360, storyMs = 1500, storyDurationMs = 4700;
const rect = { x: 330, y: 100, width: 100, height: 40 };
const edit = {
  clips: [{ start_ms: 0, end_ms: 4700, speed: 1 }],
  camera: [
    { at_ms: 0, center: { x: 320, y: 180 }, zoom: 1 },
    { at_ms: 600, center: { x: 330, y: 130 }, zoom: 2 },
  ],
  highlights: [{ start_ms: 0, end_ms: 4700, rect: { x: 340, y: 105, width: 80, height: 30 } }],   // 가리기 안쪽에 들어가는 하이라이트
  redactions: [{ start_ms: 0, end_ms: 4700, rect }],
};
const screenplay = { recording: { events: [] }, edit };

const noise = (seed, rgba, inside) => {            // inside가 있으면 그 사각형 안만 다시 채운다
  let s = seed;
  const next = () => ((s = (s * 1664525 + 1013904223) >>> 0) >>> 24);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (inside && !(x >= inside.x && x < inside.x + inside.width && y >= inside.y && y < inside.y + inside.height)) continue;
    const i = (y * W + x) * 4;
    rgba[i] = next(); rgba[i + 1] = next(); rgba[i + 2] = next(); rgba[i + 3] = 255;
  }
  return rgba;
};
const srcA = noise(1, new Uint8Array(W * H * 4));
const srcB = noise(2, new Uint8Array(srcA), rect);     // A와 같고, 가릴 자리 안만 다른 비밀

const view = evaluateCamera(edit.camera, storyMs, {}, null, { width: W, height: H });
const transform = { left: view.left, top: view.top, scaleX: W / view.width, scaleY: H / view.height };
console.log(`카메라 zoom ${view.zoom.toFixed(3)}, 배율 ${transform.scaleX.toFixed(3)}`);
const x0 = Math.ceil((rect.x - view.left) * transform.scaleX), x1 = Math.floor((rect.x + rect.width - view.left) * transform.scaleX);
const y0 = Math.ceil((rect.y - view.top) * transform.scaleY), y1 = Math.floor((rect.y + rect.height - view.top) * transform.scaleY);
console.log(`출력에서 가리기 사각형(안쪽): x ${x0}-${x1}, y ${y0}-${y1} (${(x1 - x0) * (y1 - y0)}픽셀)`);

const diff = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2]) n++; return n; };
const notMask = (out) => {
  let n = 0;
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const i = (y * W + x) * 4;
    if (out[i] !== REDACTION_RGBA[0] || out[i + 1] !== REDACTION_RGBA[1] || out[i + 2] !== REDACTION_RGBA[2]) n++;
  }
  return n;
};
const opts = { storyDurationMs };
const pass2Only = (src) => { const o = resampleBicubicRGBA(src, W, H, view, W, H); applyRedactionsRGBA(o, W, H, edit.redactions, storyMs, transform, opts); return o; };
const pass1Only = (src) => { const w = new Uint8Array(src); applyRedactionsRGBA(w, W, H, edit.redactions, storyMs, null, { ...opts, preResample: true }); return resampleBicubicRGBA(w, W, H, view, W, H); };
const full = (src) => composeFrame({ srcRgba: src, srcW: W, srcH: H, dstW: W, dstH: H, storyMs, storyDurationMs, screenplay });

console.log("\n방식                A와 B 출력이 다른 픽셀   가리기 안쪽의 마스크 아닌 픽셀");
for (const [name, f] of [["2번째만(리샘플 뒤)", pass2Only], ["1번째만(리샘플 전)", pass1Only], ["둘 다(composeFrame)", full]]) {
  const a = f(srcA), b = f(srcB);
  console.log(`${name.padEnd(20)} ${String(diff(a, b)).padStart(10)} ${String(notMask(a)).padStart(22)}`);
}
// 하이라이트가 가리기 안쪽에 들어가 있다. 가리기를 끈 합성에서는 그 안쪽 픽셀을 하이라이트가 실제로 바꾼다.
const noRedact = composeFrame({ srcRgba: srcA, srcW: W, srcH: H, dstW: W, dstH: H, storyMs, storyDurationMs, screenplay: { recording: { events: [] }, edit: { ...edit, redactions: [] } } });
const plain = resampleBicubicRGBA(srcA, W, H, view, W, H);
let drawn = 0;
for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const i = (y * W + x) * 4; if (noRedact[i] !== plain[i] || noRedact[i + 1] !== plain[i + 1] || noRedact[i + 2] !== plain[i + 2]) drawn++; }
console.log(`\n가리기를 끄면 하이라이트가 가리기 자리 안쪽에 그리는 픽셀: ${drawn}, 가리기를 켜면 그 자리의 마스크 아닌 픽셀: ${notMask(full(srcA))}`);
EOF
node "${LABW:?}/redact-check.mjs"
```

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** 다음과 같이 나옵니다.

```text
카메라 zoom 1.992, 배율 1.992
출력에서 가리기 사각형(안쪽): x 321-519, y 120-199 (15642픽셀)

방식                A와 B 출력이 다른 픽셀   가리기 안쪽의 마스크 아닌 픽셀
2번째만(리샘플 뒤)                  75                      0
1번째만(리샘플 전)                   0                   1282
둘 다(composeFrame)             0                      0

가리기를 끄면 하이라이트가 가리기 자리 안쪽에 그리는 픽셀: 12474, 가리기를 켜면 그 자리의 마스크 아닌 픽셀: 0
```

읽는 법은 이렇습니다. **2번째만**(확대한 뒤에 마스크만 침) 쓰면 비밀이 다른 A와 B의 출력이 75픽셀 달라집니다. 확대 커널이 비밀 픽셀의 색을 마스크 밖 이웃으로 번지게 했고, 그 번짐은 마스크를 쳐도 남기 때문입니다. 마스크 안은 전부 마스크 색이라 두 번째 열은 0입니다. **1번째만**(원본에 먼저 침) 쓰면 A와 B가 같아져 비밀은 새지 않지만, 확대 때 마스크 색과 주변 색이 가장자리에서 섞여 **마스크 안쪽에 마스크 아닌 픽셀이 1282개** 생깁니다. 둘을 함께 하는 `composeFrame`만 두 숫자가 모두 0입니다. 마지막 줄은 두 번째 이유입니다. 하이라이트가 마스크 자리 안쪽에 실제로 12474픽셀을 그리지만, 마스크를 켜면 그 자리가 모두 마스크 색으로 돌아옵니다. 이 실험은 합성기 함수를 합성 잡음 위에서 한 번 돌린 결과이고, 소스 주석의 이유가 이 장면에서 숫자로 나타난다는 것까지 보였습니다. 모든 영상과 모든 카메라 위치에서 그렇다는 증명은 아닙니다.

이제 프레임 몇 장을 뽑아 봅니다. 한글 캡션 하나도 함께 시험합니다. 캡션 글꼴이 `src/compositor/font.mjs`의 자체 글자 표에 있는 글자만 그리고, 표에 없는 글자는 네모로 그리는 구조이기 때문입니다(`plugins/open-capture/src/compositor/font.mjs:356`).

```bash
TAKE="${LABW:?}/work/take"
for f in webm mp4 gif; do
  oc render "$TAKE/screenplay.json" -o "$TAKE/demo.$f" --json | grep -E '"(format|width|height|fps|duration_ms|frame_count|codec|pixel_format|bytes)"' | tr -d '\n '; echo
done
for f in webm mp4 gif; do oc inspect "$TAKE/demo.$f" | sed 's#^.*[/\\]demo#demo#'; done
oc frame "$TAKE/screenplay.json" --at-ms 0 -o "$TAKE/before.png"
oc frame "$TAKE/screenplay.json" --at-ms 1500 -o "$TAKE/after.png"
oc frame "$TAKE/screenplay.json" --at-ms 4700 -o "$TAKE/last.png"
oc frame "$TAKE/screenplay.json" --at-ms 4701 -o "$TAKE/toolate.png"
```

이 블록은 세 형식 영상까지 한꺼번에 만들어서 다음 Step에서 설명합니다. 여기서는 프레임 출력만 봅니다.

```text
Rendered preview frame at 0ms to …\work\take\before.png (320x180)
Rendered preview frame at 1500ms to …\work\take\after.png (320x180)
Rendered preview frame at 4700ms to …\work\take\last.png (320x180)
Error: Requested preview timestamp 4701ms exceeds story duration (4700ms).
```

`after.png`(1500ms)를 열면 확대된 화면 위에 파란 하이라이트 테두리, 그 안을 덮은 불투명한 진한 마스크, 오른쪽 위의 "Protected input" 배지, 커서, 아래의 캡션 알약이 보입니다. 작성자가 이 그림을 직접 열어 보았습니다. 이야기 길이를 넘는 4701ms는 거부됩니다. 이어서 한글 캡션 시험입니다.

```bash
TAKE="${LABW:?}/work/take"
sed 's/Open the filter and type a query\./필터를 열고 검색어를 입력한다./' "${LAB:?}/work/take/screenplay.json" > "${LAB:?}/work/take/ko.json"
oc frame "$TAKE/ko.json" --at-ms 1500 -o "$TAKE/ko.png"
```

`ko.png`를 열면 캡션 알약에 한글 대신 **네모 칸**이 나란히 찍힙니다. 작성자가 직접 열어 확인했습니다. 에이전트에게 한글 캡션을 시키면 이렇게 됩니다. 캡션은 영문(또는 표에 있는 글자)으로 써야 합니다.

### Step 6. webm·mp4·gif로 쓰고, 그림에 주석을 달고, Before/After를 붙인다

**목적.** 같은 각본이 세 형식으로 어떻게 달라지는지, 주석과 붙이기가 가리기를 어떻게 다루는지 봅니다.

**읽기(소스로 확인).** 인코더는 형식마다 다른 인자를 만듭니다. WebM은 VP9 `crf 24`, `-b:v 0`, `-cpu-used 4`, `yuv420p`입니다.

`plugins/open-capture/src/media/ffmpeg.mjs:821-835`

```js
    // Default: VP9 WebM
    args.push(
      "-c:v",
      "libvpx-vp9",
      "-crf",
      "24",
      "-b:v",
      "0",
      "-row-mt",
      "1",
      "-cpu-used",
      "4",
      "-pix_fmt",
      "yuv420p"
    );
```

MP4는 H.264 `crf 20`에 `+faststart`(`plugins/open-capture/src/media/ffmpeg.mjs:805-815`), GIF는 먼저 H.264 중간 파일로 쓴 뒤 `palettegen`과 `paletteuse` 두 번 패스로 색을 정합니다(`plugins/open-capture/src/media/ffmpeg.mjs:993-1040`). 오디오가 있는 각본은 webm에서 `libopus`, mp4에서 `aac`로 붙고 GIF에는 붙지 않습니다(`plugins/open-capture/src/media/ffmpeg.mjs:767-840`). 주석 쪽(`annotatePngBuffer`)은 하이라이트, 캡션, **마지막에 가리기** 순으로 그리며 사각형이 이미지 밖이면 예외를 던집니다(`plugins/open-capture/src/compositor/annotate.mjs:25-99`).

**할 일.** Step 5의 블록이 이미 세 영상(`demo.webm`·`demo.mp4`·`demo.gif`)을 만들었습니다. 그 출력을 먼저 봅니다. 이어서 `after.png` 위에 주석을 답니다. 두 번째 가리기 사각형은 캡션 자리에 일부러 겹칩니다. 범위 밖 사각형은 거부되는지 보고, 주석이 단 가리기 자리를 다시 읽어 마스크 색인지 셉니다. 마지막으로 Before/After를 그림끼리, 영상끼리 붙이고, 그림과 영상은 섞어 봅니다.

```bash
TAKE="${LABW:?}/work/take"
cat > "${LAB:?}/work/take/annotations.json" <<'EOF'
{
  "accent": "#58c98a",
  "caption": "Filter pill aligns with the search bar",
  "highlights": [{ "x": 20, "y": 20, "width": 100, "height": 40 }],
  "redactions": [
    { "x": 200, "y": 10, "width": 100, "height": 30 },
    { "x": 40, "y": 130, "width": 120, "height": 30 }
  ]
}
EOF
oc annotate "$TAKE/after.png" "$TAKE/annotations.json" -o "$TAKE/annotated.png"
cat > "${LAB:?}/work/take/annotations-bad.json" <<'EOF'
{ "redactions": [{ "x": 300, "y": 10, "width": 100, "height": 30 }] }
EOF
oc annotate "$TAKE/after.png" "$TAKE/annotations-bad.json" -o "$TAKE/never.png"
cat > "${LAB:?}/annot-check.mjs" <<'EOF'
// annotated.png를 다시 읽어, 가리기 사각형 안이 전부 마스크 색(17,19,24)인지 센다. 두 번째 사각형은 캡션 위에 걸쳐 있다.
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const { decodePng } = await import(pathToFileURL(process.env.APPW + "/src/compositor/png.mjs").href);
const dir = process.env.LABW + "/work/take/";
const out = decodePng(readFileSync(dir + "annotated.png"));
const before = decodePng(readFileSync(dir + "after.png"));
for (const r of JSON.parse(readFileSync(dir + "annotations.json", "utf8")).redactions) {
  let mask = 0, changed = 0;
  for (let y = r.y; y < r.y + r.height; y++) for (let x = r.x; x < r.x + r.width; x++) {
    const i = (y * out.width + x) * 4;
    if (out.rgba[i] === 17 && out.rgba[i + 1] === 19 && out.rgba[i + 2] === 24) mask++;
    if (out.rgba[i] !== before.rgba[i] || out.rgba[i + 1] !== before.rgba[i + 1] || out.rgba[i + 2] !== before.rgba[i + 2]) changed++;
  }
  console.log(`가리기 (${r.x},${r.y}) ${r.width}x${r.height}: 마스크 색 ${mask}/${r.width * r.height}, 원본과 달라진 픽셀 ${changed}`);
}
EOF
node "${LABW:?}/annot-check.mjs"
oc stitch "$TAKE/before.png" "$TAKE/annotated.png" --before-label Before --after-label After -o "$TAKE/comparison.png" --json | grep -E '"(mode|width|height)"' | tr -d '\n '; echo
oc stitch "$TAKE/demo.webm" "$TAKE/demo.mp4" -o "$TAKE/comparison.webm" --json | grep -E '"(mode|width|height|duration_ms)"' | tr -d '\n '; echo
oc inspect "$TAKE/comparison.webm" | sed 's#^.*[/\\]comparison#comparison#'
oc stitch "$TAKE/before.png" "$TAKE/demo.mp4" -o "$TAKE/mixed.png"
```

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** Step 5의 세 형식 출력은 이렇게 나왔습니다. 바이트 수는 인코더 버전에 따라 다를 수 있습니다.

```text
"format":"webm","width":320,"height":180,"fps":10,"duration_ms":4800,"bytes":116547,"codec":"vp9","pixel_format":"yuv420p","frame_count":48
"format":"mp4","width":320,"height":180,"fps":10,"duration_ms":4800,"bytes":118808,"codec":"h264","pixel_format":"yuv420p","frame_count":48
"format":"gif","width":320,"height":180,"fps":10,"duration_ms":4800,"bytes":605916,"codec":"gif","pixel_format":"bgra","frame_count":48
demo.webm: 320x180 @ 10fps, 4800ms, codec=vp9, pix_fmt=yuv420p, audio_streams=0, 116547 bytes
demo.mp4: 320x180 @ 10fps, 4800ms, codec=h264, pix_fmt=yuv420p, audio_streams=0, 118808 bytes
demo.gif: 320x180 @ 10fps, 4800ms, codec=gif, pix_fmt=bgra, audio_streams=0, 605916 bytes
```

길이가 4700이 아니라 4800ms인 것은 **표지 한 프레임이 앞에 붙어** 48프레임이기 때문입니다(Step 4의 시간 지도). 같은 내용이어도 GIF는 webm의 약 5.2배(605,916 대 116,547바이트)입니다. 그다음 이 블록의 출력입니다.

```text
Annotated …\work\take\annotated.png (320x180, 18491 bytes)
Error: Out-of-bounds redactions rectangle at /redactions/0: (300, 10, 100x30) exceeds decoded PNG dimensions 320x180.
가리기 (200,10) 100x30: 마스크 색 3000/3000, 원본과 달라진 픽셀 3000
가리기 (40,130) 120x30: 마스크 색 3600/3600, 원본과 달라진 픽셀 3600
"mode":"image","width":678,"height":237,
"mode":"video","width":644,"height":224,"duration_ms":4800,
comparison.webm: 644x224 @ 10fps, 4800ms, codec=vp9, pix_fmt=yuv420p, audio_streams=0, 243850 bytes
Error: Cannot mix PNG image and video inputs in stitch. Provide two PNGs (for a PNG output) or two videos (for a video output).
```

범위 밖 사각형(`x=300`에 폭 100이면 400으로 320을 넘습니다)은 조용히 잘리지 않고 **예외로 멈추고**, 출력 파일은 만들어지지 않습니다. 캡션 자리에 겹친 두 번째 가리기도 3600픽셀 전부 마스크 색이라 캡션 글자가 위에 남지 않습니다. 가리기가 마지막에 그려지기 때문입니다. Before/After 그림은 678×237이고 영상은 644×224입니다. 폭은 두 입력에 여백과 사이 간격을 더한 것이고 높이는 입력에 여백과 머리띠를 더한 것입니다. 이 문서는 붙여 만든 그림을 열어 보지는 않았습니다. 붙이기와 머리띠를 그리는 코드는 `plugins/open-capture/src/compositor/annotate.mjs:175-336`에 있고, 이 문서는 소스로만 읽었습니다.

### Step 7. PR 판정과 설정을 돌리고, 녹화 쪽은 소스로 읽는다

**목적.** 에이전트가 PR 앞에서 "영상을 제안할까"를 어떻게 정하는지 돌려 보고, 이 문서가 돌리지 않은 녹화 경로를 소스로 짚습니다. 마지막으로 이 플러그인의 시험을 일부 돌립니다.

**읽기(소스로 확인).** PR 판정 `assessPrVisualChange`는 모델을 부르지 않는 **규칙 분류기**입니다. 변경 파일 경로가 UI 파일 패턴(`.tsx`·`.css`·`.html`·Swift·Kotlin·Dart·XAML 등)이면서 시험·스토리·생성물 경로가 아니거나, 제목·본문에 UI 용어가 있으면 `visual`입니다. "(no UI changes)" 같은 부정문이 있으면 파일이 있어도 `non_visual`입니다. 확신은 단계로 정해집니다. 파일과 키워드가 모두 있으면 0.9(파일 둘 이상이면 0.95), 파일만 있으면 0.78(0.85), 키워드만이면 0.56(키워드 둘 이상이면 0.68)입니다(`plugins/open-capture/src/mcp/pr-heuristics.mjs:326-452`). 그 결과에 저장된 설정을 짝지어 최종 행동을 정합니다.

`plugins/open-capture/src/mcp/pr-heuristics.mjs:292-302`

```js
  if (autoCapture === "never" || eligibility !== "visual" || hasExistingMedia === true) {
    return "none";
  }
  if (autoCapture === "always") {
    const fileCount = Array.isArray(matchedFiles) ? matchedFiles.length : 0;
    if (fileCount > 0 || (typeof confidence === "number" && confidence >= 0.75)) {
      return "auto_draft";
    }
    return "offer";
  }
  return "offer";
```

설정 파일은 `OPEN_CAPTURE_CONFIG_DIR`이 있으면 거기, 없으면 `~/.config/open-capture/preferences.json`입니다(`plugins/open-capture/src/mcp/prefs.mjs:20-33`). 쓸 때는 폴더를 0700, 파일을 0600으로 두고 임시 파일에 쓴 뒤 바꿔 넣는 원자적 쓰기입니다(`plugins/open-capture/src/mcp/prefs.mjs:75-119`). 이 권한 비트가 Windows에서도 지켜지는지는 확인하지 않았습니다.

**할 일.** 여섯 가지 PR을 설정 없음(`null`)으로 판정하고, `always`와 `never`로 바꿔 다시 판정합니다. 설정은 실습 폴더 안에 씁니다.

```bash
a() { printf '%s: ' "$1"; shift; oc assess-pr "$@" --json | grep -E '"(auto_capture|eligibility|has_existing_media|suggested_format|confidence|recommended_action)"' | tr -d '\n '; echo; }
oc prefs set reset > /dev/null
echo "--- auto_capture 미설정(null)"
a "움직이는 UI"      --title "Animate the command palette dialog" --files src/Palette.tsx,src/Palette.test.tsx
a "정적 스타일"      --title "Tweak spacing on pricing cards" --file src/pricing.css
a "백엔드만"         --title "Fix retry in the billing worker" --file server/billing.py
a "UI 아니라고 적음" --title "Rename Button props (no UI changes)" --file src/Button.tsx
a "이미 그림이 있음" --title "Animate the command palette dialog" --body "![demo](https://example.com/demo.png)" --file src/Palette.tsx
a "키워드만(파일 없음)" --title "Improve dark mode contrast" --file docs/notes.md
echo "--- always"
oc prefs set always | head -1
a "움직이는 UI"      --title "Animate the command palette dialog" --files src/Palette.tsx
a "키워드만(파일 없음)" --title "Improve dark mode contrast" --file docs/notes.md
echo "--- never"
oc prefs set never | head -1
a "움직이는 UI"      --title "Animate the command palette dialog" --files src/Palette.tsx
oc prefs set reset | head -1
oc prefs get
ls -A "${LAB:?}/home/oc-config"
```

`--body`의 `example.com` 주소는 이미지 마크다운이 본문에 있는지 문자열로만 보는 것이고, 어디에도 접속하지 않습니다.

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** 설정 파일 경로 줄은 자기 `LAB` 값이 찍히고 아래는 `…`로 줄였습니다.

```text
--- auto_capture 미설정(null)
움직이는 UI: "eligibility":"visual","confidence":0.9,"has_existing_media":false,"suggested_format":"video","auto_capture":null,"recommended_action":"offer"
정적 스타일: "eligibility":"visual","confidence":0.78,"has_existing_media":false,"suggested_format":"screenshot","auto_capture":null,"recommended_action":"offer"
백엔드만: "eligibility":"non_visual","confidence":0.85,"has_existing_media":false,"suggested_format":"none","auto_capture":null,"recommended_action":"none"
UI 아니라고 적음: "eligibility":"non_visual","confidence":0.92,"has_existing_media":false,"suggested_format":"none","auto_capture":null,"recommended_action":"none"
이미 그림이 있음: "eligibility":"visual","confidence":0.9,"has_existing_media":true,"suggested_format":"video","auto_capture":null,"recommended_action":"none"
키워드만(파일 없음): "eligibility":"visual","confidence":0.56,"has_existing_media":false,"suggested_format":"screenshot","auto_capture":null,"recommended_action":"offer"
--- always
Updated auto_capture to always (Always capture a demo automatically for visual PRs)
움직이는 UI: "eligibility":"visual","confidence":0.9,"has_existing_media":false,"suggested_format":"video","auto_capture":"always","recommended_action":"auto_draft"
키워드만(파일 없음): "eligibility":"visual","confidence":0.56,"has_existing_media":false,"suggested_format":"screenshot","auto_capture":"always","recommended_action":"offer"
--- never
Updated auto_capture to never (Never automatically offer or capture PR demos)
움직이는 UI: "eligibility":"visual","confidence":0.9,"has_existing_media":false,"suggested_format":"video","auto_capture":"never","recommended_action":"none"
Updated auto_capture to null (Not set (defaults to asking on visual PRs))
auto_capture: null (Not set (defaults to asking on visual PRs))
config: …\home\oc-config\preferences.json
preferences.json
```

이미 그림이 있는 PR은 `visual`이고 확신도 같은데 행동만 `none`입니다. `always`에서도 키워드만 걸린 PR은 `auto_draft`가 아니라 `offer`입니다. 파일이 없고 확신이 0.56이라 위 소스의 두 조건을 모두 못 채우기 때문입니다. 이 판정은 정규식과 목록이라 `docs/notes.md`처럼 문서 파일에 쓰인 "dark mode"를 UI 변경으로 읽을 수 있습니다. 판정이 틀렸을 때 사용자가 `never`로 끌 수 있는 것이 설정입니다.

**읽기(소스로 확인): 이 문서가 돌리지 않은 녹화.** 녹화는 플랫폼마다 다릅니다. macOS는 `screencapture`와 avfoundation에 Swift 도우미(`/usr/bin/swiftc`)를 쓰고 화면 기록 권한이 필요합니다. Linux는 X11(`x11grab`)이고 `$DISPLAY`가 있어야 합니다. **Windows는 ffmpeg `gdigrab`입니다.** 그리고 창을 지정하지 않으면 입력이 `"desktop"`, 곧 **데스크톱 전체**입니다.

`plugins/open-capture/src/media/recorder.mjs:621-624`

```js
async function resolveWindowsWindowInput(windowId) {
  if (windowId === undefined || windowId === null) {
    return "desktop";
  }
```

Windows의 `record`는 `--screen`을 쓰지 않고, 시스템 오디오는 "automatically available하지 않다"는 경고와 함께 영상만 녹화합니다(`plugins/open-capture/src/media/recorder.mjs:970-975`). 창을 지정하거나 소스 목록을 부르면 `listWindowsSources`가 **PowerShell을 띄워 보이는 창의 제목을 읽습니다**(`plugins/open-capture/src/media/recorder.mjs:553-584`). 그래서 이 문서의 가드는 `powershell`을 이름으로 막고, 앞 절의 두 시험 파일을 돌리지 않았습니다. 브라우저 녹화(`cdp-recorder.mjs`)는 브라우저를 직접 띄우지 않고 **호출자가 넘긴 Playwright 페이지**를 받습니다.

`plugins/open-capture/src/helpers/cdp-recorder.mjs:547-550`

```js
export async function startCapture(page, dir, options = {}) {
  if (!page || typeof page.context !== "function") {
    throw new Error("startCapture requires a Playwright Page instance with a .context() method.");
  }
```

그 페이지에서 CDP `Page.startScreencast`로 PNG 프레임을 받고(`plugins/open-capture/src/helpers/cdp-recorder.mjs:675-681`), 사용자의 신뢰된 입력 이벤트만 기록합니다. 비밀번호·토큰 같은 이름이 든 입력 칸은 글자를 남기지 않는 "protected" 타이핑으로 처리하는 식별자 목록이 있습니다(`plugins/open-capture/src/helpers/cdp-recorder.mjs:197-199`). 이 문서는 이 경로를 돌려 보지 않았고, 이 식별자 목록은 소스에서 읽은 것입니다.

**할 일.** 마지막으로 플러그인 자신의 시험을 돌립니다. 시험 여덟 파일 가운데 `cli-mcp.test.mjs`(734줄)만, 녹화 시험 묶음은 뺍니다. 시험이 `src/`를 직접 불러 쓰므로 이 사본의 코드를 확인하는 것입니다.

```bash
node --test --test-skip-pattern="cdp-recorder" "${APPW:?}/tests/cli-mcp.test.mjs"
```

**확인.** 요약은 이렇게 끝납니다. 시험 이름은 `▶`·`✔`·`✖` 줄로 먼저 길게 나옵니다.

```text
ℹ tests 15
ℹ suites 4
ℹ pass 14
ℹ fail 1
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
```

실패한 하나는 "심볼릭 링크 경로로 CLI와 MCP 서버를 띄운다" 시험이고 원인은 `EPERM: operation not permitted, symlink`입니다. **이 PC의 Windows 계정에 심볼릭 링크를 만들 권한이 없어서**이고, 플러그인 코드의 문제로 보이지 않습니다. 개발자 모드를 켜거나 관리자 권한이면 다를 수 있으나 이 문서는 그렇게 해 보지 않았습니다. 나머지 열네 개는 통과했고, 그 안에 설정 시험 셋, PR 판정 시험 여덟, CLI 시험 하나, stdio MCP 시험 둘(Content-Length 방식 포함)이 있습니다.

## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

에이전트가 `capture_render_demo`를 부르는 장면입니다. 이 문서는 서버를 에이전트 대신 직접 불러 이 가운데 일부를 보았습니다(Step 3~6). 이어지는 설명은 소스(`plugins/open-capture/src/mcp/server.mjs:850-873`, `plugins/open-capture/src/media/render.mjs:141-317`)를 읽은 것입니다.

1. 에이전트가 `tools/call`로 도구 이름과 인자(각본 경로 또는 각본 객체, 출력 경로, 형식)를 보냅니다. 서버는 정해진 인자 밖의 것을 거부합니다.
2. 서버가 `renderScreenplay`를 부릅니다. 엔진은 각본을 읽고 스키마와 시간 지도로 검증합니다. 여기서 걸리면 Step 4의 오류가 `isError`로 에이전트에게 갑니다.
3. 엔진은 `ffprobe`로 원본의 길이와 크기를 읽고, 필요한 원본 프레임을 `ffmpeg`로 읽습니다.
4. 프레임마다 합성기가 두 번 가리기를 포함한 여덟 단계로 그리고, 엔진이 그 프레임을 파이프로 인코더(ffmpeg)에 보냅니다.
5. 끝나면 ffprobe로 출력을 다시 검사해 결과 JSON을 돌려줍니다.

## 실행 체크리스트

- [ ] `LAB`을 저장소 밖의 공백 없는 절대 경로로 정했고 Step 1 첫 블록이 멈추지 않았다
- [ ] `oc doctor`가 `ready: yes`를 냈고 `lab-guard.log`에 가드 자신의 네 종류 줄만 있다
- [ ] `manifests.mjs`가 등록 파일 일곱과 스킬 여섯을 찍었다
- [ ] MCP 클라이언트가 도구 15개를 받았고 실패 호출 넷이 왔다(도구 셋은 `isError`, method 하나는 -32601)
- [ ] `recording.webm`이 640x360 @ 30fps, 8000ms로 나왔다
- [ ] `validate`가 `story=4700ms, frames=48`을 냈고 망가뜨린 다섯 사본이 모두 거부됐다
- [ ] `redact-check.mjs`의 마지막 행이 `0, 0`이다(둘 다 켠 경우)
- [ ] webm·mp4·gif가 모두 4800ms, 48프레임으로 만들어졌다
- [ ] `assess-pr`의 `always`에서 움직이는 UI가 `auto_draft`가 됐고 키워드만 걸린 PR은 `offer`에 머물렀다
- [ ] `node --test`가 15개 중 14개를 통과했고 실패 하나가 `EPERM symlink`다(심볼릭 링크 권한이 있으면 15개)
- [ ] 화면·창·브라우저를 녹화하지 않았고 `gh`·`glab`·진짜 에이전트 CLI를 부르지 않았다

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| `doctor`가 `ready: no`이고 인코더가 모두 `false` | 가드가 `execFile`을 덮으며 `promisify.custom`을 지웠다(Step 1). ffmpeg가 정말 없을 때도 같은 모양 | 가드의 `promisify.custom` 줄을 되돌린다. ffmpeg가 `PATH`에 있는지 `ffmpeg -version`으로 먼저 본다 |
| `doctor`의 `libvpx-vp9`만 `false` | ffmpeg 빌드에 VP9 인코더가 없다. webm 출력의 기본 인코더라 렌더가 막힌다 | 전체 빌드(Gyan full·Homebrew 등)로 바꾼다 |
| node가 `가드가 막지 않았습니다 (…)`로 죽는다 | 가드의 막는 줄이 빠지거나 고장 났다 | `guard.mjs`를 처음 블록에서 다시 만든다. 가드를 고쳐 쓰는 중이면 의도한 일이다 |
| node가 `ERR_MODULE_NOT_FOUND`로 시작하지 않는다 | `NODE_OPTIONS`가 가리키는 `guard.mjs`가 없다 | Step 1의 가드 블록을 다시 돌린다. 이 셸에서 가드 없이 node를 돌리고 싶지 않으면 그대로 둔다 |
| `LAB에 공백이 있으면 안 됩니다` | `NODE_OPTIONS`의 `--import=file:///…` 주소가 공백에서 끊긴다 | 공백이 없는 경로로 바꾼다 |
| `validate`가 `Unknown property`로 거부한다 | 각본(Screenplay)에 스키마가 모르는 키가 있다. 모든 층이 `additionalProperties: false` | 오류 경로(`/capture` 등)의 키를 지운다 |
| `Platform … is required when displaying shortcut events` | 단축키 사건이 잘리지 않은 구간에 있는데 `recording.platform`이 없다 | `macos`·`windows`·`linux` 중 하나를 적는다 |
| `Cover at_ms … must be less than story duration` | 표지 시각이 이야기 길이 이상이다. 표지 시각은 이야기 시각이다(원본 시각이 아니다) | 이야기 길이보다 작게 고친다 |
| `Caption interval … overlaps` | 캡션 구간이 겹친다 | 끝과 시작을 맞물리게(겹치지 않게) 고친다 |
| `Overlay rect … exceeds recording bounds` | 하이라이트·가리기 사각형이 녹화 크기 밖이다 | 사각형을 녹화 해상도 안으로 옮긴다. 주석은 PNG 크기가 기준이다 |
| 한글 캡션이 네모 칸으로 나온다 | 내장 글꼴 표에 한글이 없다(`plugins/open-capture/src/compositor/font.mjs:356`) | 캡션을 영문으로 쓴다 |
| `Requested preview timestamp … exceeds story duration` | `frame --at-ms`가 이야기 길이를 넘었다 | 이야기 시간(`story_duration_ms`) 안으로 줄인다 |
| `Cannot mix PNG image and video inputs in stitch` | 그림과 영상을 섞었다 | 둘 다 PNG이거나 둘 다 영상으로 맞춘다 |
| `node --test`에서 `EPERM … symlink` | Windows 계정에 심볼릭 링크 권한이 없다 | 개발자 모드를 켜거나 이 시험은 실패로 둔다(이 문서도 그렇게 뒀다) |
| `--test-skip-pattern`을 알 수 없다 | Node가 22 미만이다 | Node 22 이상으로 올린다 |

## 더 해보기

- `plugins/open-capture/skills/capture-edit/references/screenplay-contract.md`를 읽고 이 문서의 각본에 `crop`, 음성 `audio` 트랙, `speed`를 더 얹어 보세요. 스키마가 거부하는 값은 `capture_schema` 도구가 알려 줍니다.
- `oc schema`의 출력과 `plugins/open-capture/src/schema/screenplay.mjs:37-449`의 `SCREENPLAY_SCHEMA`를 비교해, 사건 일곱 종류와 타이핑 표시 방식(`protected`·`count`·`text`)이 무엇을 남기는지 정리해 보세요.
- `plugins/open-capture/src/compositor/motion.mjs:46-145`의 카메라를 읽고 `camera_response_ms`(기본 520ms)를 바꿔 `oc frame` 몇 장으로 확대가 따라오는 모양을 비교해 보세요.
- 가리기를 한 번만 하는 합성기를 직접 고쳐 `redact-check.mjs`를 다시 돌려 보세요. 어느 쪽 숫자가 0에서 올라가는지 보입니다.
- `plugins/open-capture/tests/cli-mcp.test.mjs`의 MCP 시험(Content-Length 방식)을 읽고 이 문서의 클라이언트를 같은 방식으로 바꿔 보세요.
- 소스에서 `listWindowsSources`를 부르는 시험(`media-engine.test.mjs`, `security-hardening.test.mjs`)은 진짜 창 제목을 읽으니, 돌리려면 `listCaptureSources`를 가짜로 바꾼 사본에서 하세요. 이 문서는 돌리지 않았습니다.
- 녹화에 직접 도전한다면 빈 데스크톱이나 이 목적으로 띄운 창 하나만 지정하고, 에이전트에게 `capture-plan`의 개인정보 점검을 먼저 하게 하세요.

## 다음 날 예고

[Day 172 · 📦 Dependency Upgrade Advisor](../day172-dependency-upgrade-advisor/README.md) — 시리즈의 마지막 날입니다. 이번에는 에이전트가 MCP 서버를 쓰는 쪽입니다. Streamlit 앱이 Strands Agents로 의존성 목록을 읽고 Context7과 DeepWiki의 MCP 서버에 물어 업그레이드 보고서를 만드는 모양을 따라갑니다.
