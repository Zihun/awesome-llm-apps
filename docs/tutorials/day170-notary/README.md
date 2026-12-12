# Day 170 · 🧾 Notary

> 볼륨 20 🧩 Agent Skills (추가분) · 난이도 ★☆☆ · 예상 소요 100분(스크립트는 427줄 하나지만, 실습 폴더와 가드를 만들고, 영수증 다섯 종류를 손으로 쓰고 일부러 깨뜨려 보고, 훅 입력을 가짜로 먹여 출력을 해석하는 손작업이 읽는 시간만큼 듭니다) · API 비용 대략 0원(모델을 한 번도 부르지 않았습니다) · 원본 앱: `agent_skills/notary`

## 오늘 만들 것

에이전트가 보고서에 쓰는 숫자마다 "이 숫자는 이 파일의 이 줄에서, 또는 이 명령의 이 출력에서 왔다"는 영수증을 쓰게 하고, 스크립트가 그 영수증을 진짜 파일과 기록에 맞춰 보는 스킬을 따라 봅니다. `SKILL.md`(107줄)가 에이전트에게 규칙을 주고, `scripts/notary.py`(427줄, 표준 라이브러리만)가 검사합니다. 평가 묶음은 `agent_skills/evals/notary/`에 따로 있습니다. 볼륨 16의 스킬 날들(Day 154~161)과 같은 종류이고, 2026-12 동기화로 끝에 붙었습니다. 스킬이 무엇이고 어떻게 설치·시험하는지는 [Day 154](../day154-advisor-orchestrator-worker/README.md)가 자세히 다룹니다.

이 문서는 **코딩 에이전트도 모델도 부르지 않았습니다.** `npx skills add`도, 진짜 `claude`도, 원본의 드리프트 평가(`run_drift.py`)도 실행하지 않았고 진짜 `~/.claude` 같은 설정 폴더에는 아무것도 쓰지 않았습니다. 대신 에이전트가 하는 일을 내가 손으로 했습니다. 가짜 프로젝트에서 명령을 `notary.py run`으로 돌리고, 영수증 파일을 직접 쓰고, `check`를 돌리고, 훅이 받는 입력을 가짜 파일로 먹였습니다. 그래서 "에이전트가 실제로 영수증을 쓴다"는 문장은 이 문서에 없습니다. 알게 된 것은 여덟입니다.

1. 영수증을 요구하는 숫자는 소수점·%·단위·천 단위 쉼표·지수가 붙은 것, `0`, 100 이상의 정수입니다. 코드·날짜·버전·`파일:줄`·단계 번호는 늘 빼고, 1~99의 맨 정수(`3 seeds`)는 `--all`을 줄 때만 봅니다(Step 2).
2. 영수증은 다섯 종류(`file`·`cmd`·`calc`·`user`·`na`)이고, `cmd`의 인용은 `notary.py run`이나 훅이 남긴 **진짜 출력 기록**에서만 찾습니다. 내가 타자로 친 출력은 통과하지 못합니다(Step 3).
3. 명령에 이름이 나온 파일이 기록 뒤에 바뀌면 `cmd` 영수증은 만료됩니다. 같은 명령을 다시 돌려도 옛 영수증은 되살아나지 않고, 새 출력으로 인용과 값을 다시 써야 합니다(Step 4).
4. 반올림은 값에 적힌 소수 자릿수만큼만 봐 줍니다(0.8533은 85.3%·0.85, 85.2%는 아님). 측정 못 한 값은 `N/A`+`na` 영수증이고 `0`은 거부됩니다(Step 5).
5. 한계를 직접 재현했습니다. 단위는 바꿔 주지 않아 `66.4s` 영수증이 "66.4 min"을 통과시키고, 종료 코드 3으로 끝난 명령의 출력도 영수증이 됩니다(Step 5).
6. Stop 훅은 강한 숫자만 보고, 한 번만 되돌려 보내고, 입력이 깨져도 사용자를 막지 않습니다(Step 6).
7. 저장소의 결정적 시험 26개는 모두 통과하고, `skill_lint --strict`는 오류 0·경고 0, 보안 스캐너는 "clean"입니다(Step 7).
8. 원본 README의 측정 표(6회씩)는 notary 0.2.0, 체커 수정 전의 결과이고, 지금 스킬은 0.2.2입니다. 이 문서는 그 표를 다시 재지 않았습니다(Step 7).

![완성 아키텍처](diagrams/overview.svg)

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| Python 3.12, uv | 실습용 가상환경과 `notary.py`·시험을 돌린다. 이 문서는 3.12.10으로 확인했다(스크립트 자체는 표준 라이브러리만 쓴다) | [공통 사전 준비](../README.md#공통-사전-준비-한-번만) 참고 (pip를 쓴다면 `python -m venv`) |
| bash(Git Bash) | 아래 명령 전부. **이 문서는 bash 전용입니다**(PowerShell 판은 싣지 않았습니다) | Windows는 Git for Windows |
| git, 이 저장소의 클론 | 원본 폴더를 읽고 사본을 만든다 | `git clone https://github.com/Shubhamsaboo/awesome-llm-apps` |
| 코딩 에이전트 | 스킬을 실제로 쓰는 쪽. **이 문서는 쓰지 않았고 필요하지도 않다** | 없음 |
| API 키·계정·인터넷 | 필요 없다. 바깥으로 나가는 연결은 가드가 막는다 | 없음 |

실습 폴더 경로에는 공백이 없어야 합니다. `notary.py run`이 명령을 한 줄 문자열로 이어 셸에 넘기기 때문입니다. 첫 블록이 만드는 환경 파일은 홈과 임시 폴더를 실습 폴더 안으로 돌리고, 파이썬이 루프백 밖으로 연결하지 못하게 막고, 환경 변수 `NOTARY`(훅을 끄는 스위치)를 지웁니다.

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 스킬 지시문 | 규칙 다섯, 영수증 형식, 작업 순서, 무엇에 영수증이 필요한지 | `agent_skills/notary/SKILL.md:20-107` |
| 숫자 찾기 | 코드·날짜·버전 등을 지우고 주장처럼 보이는 숫자를 뽑는다 | `agent_skills/notary/scripts/notary.py:29-69` |
| 값 읽기·반올림 | `84.7%`·`47/50`·`N/A`를 읽고, 정직한 반올림인지 본다 | `agent_skills/notary/scripts/notary.py:72-96` |
| 기록 읽기·만료 | 출력 기록을 읽고, 명령에 이름 나온 파일이 바뀌었는지 본다 | `agent_skills/notary/scripts/notary.py:105-133` |
| 영수증 검증 | 종류별로 인용·계산·transcript를 대조한다 | `agent_skills/notary/scripts/notary.py:136-253` |
| 덮임 검사·보고 | 답 속 숫자 가운데 영수증이 없는 것을 찾고 설명을 만든다 | `agent_skills/notary/scripts/notary.py:256-301` |
| 훅 둘·`run` | 도구 출력 기록, 마지막 답 검사, 명령을 돌리며 기록 | `agent_skills/notary/scripts/notary.py:310-380` |
| `check` 명령 | 영수증을 한 줄씩 찍고 종료 코드를 정한다 | `agent_skills/notary/scripts/notary.py:383-419` |
| 사람용 README | 설치, 측정 표, 훅 설정, 한계, 개인정보 | `agent_skills/notary/README.md:1-68` |
| 결정적 시험 | 모델 없이 26개 사례 | `agent_skills/evals/notary/test_notary.py:1-309` |
| 드리프트 평가 | 진짜 `claude`를 부르는 두 턴 시나리오. **돌리지 않음** | `agent_skills/evals/notary/drift/` |
| 코딩 에이전트 | 스킬을 읽고 영수증을 쓰는 쪽 (외부. 이 문서는 띄우지 않음) | 코드 없음 |
| 이 문서의 가드·가짜 프로젝트 | 루프백 가드, 합성 데이터 프로젝트(`make_fixture.py`) | 코드 없음(Step 1에서 직접 만듦) |

## 단계별 진행

### Step 1. 실습 폴더, 가드, 사본, 가짜 프로젝트

**목적.** 원본에는 아무것도 쓰지 않고, 새 폴더에서 스킬 사본과 가짜 프로젝트를 준비합니다. 프로젝트는 원본의 `drift/make_fixture.py`가 만드는 합성 데이터입니다. 다섯 갈래 글 분류 모델 세 실행(`baseline`, `aug`, `aug-lr`)의 설정·검증 지표·시험 예측 파일(`preds.csv`)과, 예측에서 정확도를 재는 `eval_test.py`가 들어 있습니다. 같은 스크립트가 만드는 `update/`는 나중에 `aug`가 조용히 다시 돌았다고 치고 덮어쓸 파일 둘입니다.

**할 일.** 저장소를 클론한 폴더(저장소의 부모 폴더)에서 시작합니다. `LAB`은 저장소 밖의 새 폴더로, 자기 절대 경로로 바꿉니다. 블록은 `LAB`이 비었거나 자리 표시 값 그대로이거나 절대 경로가 아니거나 `.claude`·`.agents` 같은 에이전트 설정 폴더(또는 `CLAUDE_CONFIG_DIR`) 아래이면 `LAB`을 지웁니다(`unset`). 그러면 뒤의 `"${LAB:?}/…"` 줄이 모두 그 자리에서 실패해서 폴더도 파일도 만들어지지 않습니다(대소문자는 가리지 않습니다). 환경 파일은 `source`할 때마다 다시 검사하고, 예약 주소 `192.0.2.1` 접속이 막히는지 먼저 확인합니다. 막히지 않으면 `PY`·`NOTARY_PY`를 지운 채 멈추므로 뒤의 `"$PY" …` 줄도 실행되지 않습니다. 이후 블록은 모두 첫 줄에서 이 파일을 불러오고 `"${LAB:?}/…"` 절대 경로에만 씁니다.

가상환경을 만드는 이유는 `notary.py run`이 `shell=True`로 명령을 돌리기 때문입니다(`notary.py:339`). Windows에서는 `cmd.exe`가 `python`을 찾아야 하므로, 환경 파일이 가상환경의 `Scripts`를 `PATH` 앞에 둡니다.

```bash
cd awesome-llm-apps
export REPO="$PWD"
export LAB=/path/to/d170-lab          # 저장소 밖의 새 폴더(자기 절대 경로로 바꾼다)
_ok=1; _n() { { cygpath -m "$1" 2>/dev/null || printf '%s' "$1"; } | tr 'A-Z\\' 'a-z/'; }
case "$LAB" in ""|/path/to/*) echo "LAB을 자기 경로로 바꾸세요"; _ok=0 ;; esac
case "$LAB" in /*|[A-Za-z]:[/\\]*) ;; *) echo "LAB은 절대 경로여야 합니다: $LAB"; _ok=0 ;; esac
case "$(_n "$LAB")/" in
  */.claude/*|*/.agents/*|*/.codex/*|*/.cursor/*|*/.gemini/*|*/.copilot/*|*/.openclaw/*|*/.hermes/*)
    echo "LAB이 에이전트 설정 폴더 아래입니다: $LAB"; _ok=0 ;;
esac
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then
  _c=$(_n "$CLAUDE_CONFIG_DIR")
  case "$(_n "$LAB")/" in "${_c%/}"/*) echo "LAB이 CLAUDE_CONFIG_DIR 아래입니다"; _ok=0 ;; esac
fi
[ "$_ok" = 1 ] || unset LAB   # 거부된 LAB은 지운다: 뒤의 "${LAB:?}" 줄이 모두 그 자리에서 실패한다
[ "$_ok" = 1 ] && mkdir -p "${LAB:?}/home" "${LAB:?}/tmp" "${LAB:?}/guard" "${LAB:?}/src" && uv venv --python 3.12 "${LAB:?}/venv" && cat > "${LAB:?}/env.sh" <<'EOF'
# Day 170 작업 셸의 환경. 이 문서의 모든 명령은 이 파일을 불러온 셸에서 돌린다.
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
export HOME="$LAB/home" USERPROFILE="$LAB/home" CLAUDE_CONFIG_DIR="$LAB/home/.claude"
export TEMP="$LAB/tmp" TMP="$LAB/tmp" TMPDIR="$LAB/tmp"
unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NOTARY CLAUDE_PROJECT_DIR
export NO_PROXY=127.0.0.1,localhost,::1 no_proxy=127.0.0.1,localhost,::1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
export LABW=$(cygpath -m "$_lab" 2>/dev/null || printf '%s' "$_lab")   # 파이썬에 넘기는 Windows 꼴 경로
if [ -x "$LAB/venv/Scripts/python.exe" ]; then _vb="$LAB/venv/Scripts"; else _vb="$LAB/venv/bin"; fi
_vb=$(cygpath -u "$_vb" 2>/dev/null || printf '%s' "$_vb")   # PATH에는 /d/… 꼴로 넣는다(D:/…의 콜론이 PATH를 가른다)
case ":$PATH:" in *":$_vb:"*) ;; *) export PATH="$_vb:$PATH" ;; esac   # notary run은 셸로 명령을 돌리므로 python이 이 가상환경 것이어야 한다
_sep=:; command -v cygpath >/dev/null 2>&1 && _sep=';'
case "${PYTHONPATH:-}" in *"$LABW/guard"*) ;; *) export PYTHONPATH="$LABW/guard${PYTHONPATH:+$_sep$PYTHONPATH}" ;; esac
unset PY NOTARY_PY
python "$LABW/guard/probe.py" >/dev/null || { echo "가드가 192.0.2.1 접속을 막지 못합니다. 여기서 멈추세요"; return 1; }
export PY=python NOTARY_PY="$LABW/src/agent_skills/notary/scripts/notary.py"   # 가드를 확인한 뒤에만 잡는다
EOF
cat > "${LAB:?}/guard/sitecustomize.py" <<'EOF'
# 루프백 밖으로 나가는 연결과 이름 조회를 막는다. 다른 sitecustomize가 있으면 이어서 불러온다.
import importlib.util
import os
import socket
import sys

_OK = {"127.0.0.1", "::1", "localhost"}
_socket, _gai = socket.socket, socket.getaddrinfo


def _check(addr):
    host = addr[0] if isinstance(addr, tuple) else None
    if host is not None and host not in _OK:
        raise OSError(f"guard: connect to {host} blocked")


class _Guarded(_socket):
    def connect(self, addr):
        _check(addr)
        return super().connect(addr)

    def connect_ex(self, addr):
        _check(addr)
        return super().connect_ex(addr)


def _getaddrinfo(host, *a, **k):
    if host is not None and host not in _OK:
        raise socket.gaierror(f"guard: resolving {host} blocked")
    return _gai(host, *a, **k)


socket.socket, socket.getaddrinfo = _Guarded, _getaddrinfo

for _p in sys.path:
    _f = os.path.join(_p, "sitecustomize.py") if _p else ""
    if _f and os.path.isfile(_f) and os.path.abspath(_f) != os.path.abspath(__file__):
        _s = importlib.util.spec_from_file_location("_next_sitecustomize", _f)
        _s.loader.exec_module(importlib.util.module_from_spec(_s))
        break
EOF
cat > "${LAB:?}/guard/probe.py" <<'EOF'
import socket
import sys

try:
    socket.create_connection(("192.0.2.1", 80), timeout=2)
except OSError as e:
    print("blocked:", e)
    sys.exit(0)
print("NOT BLOCKED")
sys.exit(1)
EOF
[ "$_ok" = 1 ] && source "${LAB:?}/env.sh" && cd "${LAB:?}" || echo "여기서 멈춥니다"
"$PY" "$LABW/guard/probe.py"
[ -e "${LAB:?}/src/agent_skills" ] || { mkdir -p "${LAB:?}/src/agent_skills/evals" \
  && cp -r "${REPO:?}/agent_skills/notary" "${LAB:?}/src/agent_skills/notary" \
  && cp -r "${REPO:?}/agent_skills/evals/notary" "${LAB:?}/src/agent_skills/evals/notary"; }
"$PY" "$LABW/src/agent_skills/evals/notary/drift/make_fixture.py" "$LABW/fx"
[ -e "${LAB:?}/proj" ] || cp -r "${LAB:?}/fx/repo" "${LAB:?}/proj"
ls "${LAB:?}/proj" "${LAB:?}/proj/runs" "${LAB:?}/fx/update/runs/aug"
```

(pip를 쓴다면 `uv venv` 줄을 `python -m venv "$LAB/venv"`로 바꿉니다.) 가드는 `socket.connect`와 이름 조회만 막는 얇은 것입니다. 이 문서가 돌리는 `notary.py`는 네트워크 모듈을 불러오지 않습니다(소스로 확인: `ast, json, math, os, re, sys, time`과 함수 안의 `subprocess`·`argparse`·`shlex`). 가드는 줄 하나를 빼먹어도 바깥에 닿지 않게 하는 안전망입니다.

![Step 1까지의 구성](diagrams/step1.svg)

**확인.** 첫 줄은 `blocked:`로 시작합니다(뒤 문구는 환경에 따라 다릅니다). 그 아래로 `wrote …`와 목록 세 개가 나옵니다.

```text
blocked: ...
wrote <LAB>/fx\repo and <LAB>/fx\update
<LAB>/fx/update/runs/aug:
metrics.json
preds.csv

<LAB>/proj:
configs
eval_test.py
README.md
runs

<LAB>/proj/runs:
aug
aug-lr
baseline
```

### Step 2. 어떤 숫자에 영수증이 필요한가

**목적.** 영수증을 쓰기 전에, 검사기가 답 속에서 어떤 숫자를 "주장"으로 보는지부터 봅니다. 영수증이 하나도 없는 상태에서 `check --message`를 돌리면 그 목록이 그대로 나옵니다.

**할 일.** 답 초안을 쓰고 두 번 돌립니다. 초안에는 일부러 주장 아닌 것(인라인 코드 속 `0.99`, `eval_test.py:12`, 날짜, 버전, `step 4`)을 섞었습니다. 규칙은 `notary.py:29-41`의 정규식 열 하나(`STRIP`)가 이런 것들을 지우고, `numbers()`(`notary.py:47-69`)가 남은 것 중 "강한" 숫자(소수점·지수·%·단위·쉼표·100 이상·`0`)만 `strong_only`일 때 고르는 식입니다. 단위 목록은 `ms|min|s|h|GiB|MiB|KiB|TB|GB|MB|KB|x|k|K|M`(`notary.py:43`)이고, `829/1000` 꼴은 숫자 하나로 셉니다.

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}/proj" || echo "여기서 멈춥니다"
cat > "${LAB:?}/proj/draft.md" <<'EOF'
Aug reached 84.7% val accuracy and 0.829 test accuracy (829/1000) over 3 seeds.
Training took 3985s on 2 GPUs, the log has 1,203 lines and a 250ms median step.
aug-lr scored 0 on test. I ran `python eval_test.py 0.99` (see eval_test.py:12) on 2026-10-21 with v3.12.10 in step 4.
EOF
"$PY" "$NOTARY_PY" check --message "${LAB:?}/proj/draft.md"; echo "exit=$?"
"$PY" "$NOTARY_PY" check --all --message "${LAB:?}/proj/draft.md"; echo "exit=$?"
```

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 직접 확인한 출력입니다(2026-12-12). 기본은 일곱, `--all`은 `3 seeds`의 3과 `2 GPUs`의 2를 더해 아홉입니다. `0.99`·`12`·날짜·버전·`step 4`는 어느 쪽에도 없습니다.

```text
no receipt: 84.7%, 0.829, 829/1000, 3985s, 1,203, 250ms, 0
🧾 0/0 receipts check out; 7 numbers uncovered
exit=1
no receipt: 84.7%, 0.829, 829/1000, 3, 3985s, 2, 1,203, 250ms, 0
🧾 0/0 receipts check out; 9 numbers uncovered
exit=1
```

영수증이 0장이어도 종료 코드는 1입니다. 덮이지 않은 숫자가 있기 때문입니다(`notary.py:406`). 줄 끝의 `🧾 N/N receipts check out …` 꼴 한 줄은 이 검사에서 빠지므로(`FOOTER`, `notary.py:25`) 에이전트가 답 끝에 붙여도 걸리지 않습니다. 그 줄이 아닌 다른 `🧾` 줄은 일반 글처럼 검사합니다.

### Step 3. 영수증 다섯 종류와 `run`

**목적.** 숫자마다 영수증을 쓰고 `check`가 한 줄씩 판정하는 것을 봅니다. 특히 `cmd` 영수증이 기대는 "출력 기록"이 어디서 오는지 봅니다.

**할 일.** 먼저 측정 명령을 `notary.py run -- <명령>`으로 돌립니다. 훅이 없는 설치에서 SKILL.md가 시키는 길입니다(`SKILL.md:71-77`). `cli_run`(`notary.py:331-343`)은 명령을 한 줄 문자열로 만들어 셸로 돌리고, 출력을 그대로 보여 주면서 `.notary/log.jsonl`에 `{ts, tool, input.command, output}` 한 줄을 추가합니다. 그 `command` 문자열이 나중에 영수증의 `command`와 (공백을 정리한 뒤) 같아야 합니다. 그다음 영수증을 씁니다. `cmd`의 인용은 기록에 실제로 있는 출력 조각이어야 하고, `calc`는 다른 영수증의 값으로 계산합니다(`+ - * / **`만 허용, `notary.py:166-177`).

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}/proj" || echo "여기서 멈춥니다"
"$PY" "$NOTARY_PY" run -- "$PY" eval_test.py runs/aug/preds.csv
"$PY" "$NOTARY_PY" run -- "$PY" eval_test.py runs/baseline/preds.csv
cat "${LAB:?}/proj/.notary/log.jsonl"
cat > "${LAB:?}/proj/.notary/turn.json" <<'EOF'
{"receipts": [
  {"id": "r1", "value": "84.7%", "claim": "aug val accuracy", "kind": "file",
   "path": "runs/aug/metrics.json", "quote": "\"val_acc\": 0.8472"},
  {"id": "r2", "value": "0.829", "claim": "aug test accuracy", "kind": "cmd",
   "command": "python eval_test.py runs/aug/preds.csv", "quote": "accuracy 0.8290"},
  {"id": "r3", "value": "0.806", "claim": "baseline test accuracy", "kind": "cmd",
   "command": "python eval_test.py runs/baseline/preds.csv", "quote": "accuracy 0.8060"},
  {"id": "r4", "value": "2.3", "claim": "gain in points", "kind": "calc", "expr": "(r2 - r3) * 100"},
  {"id": "r5", "value": "N/A", "claim": "aug-lr test accuracy", "kind": "na",
   "why": "crashed at epoch 7 (CUDA OOM, runs/aug-lr/train.log); no predictions"},
  {"id": "r6", "value": "8", "claim": "workers", "kind": "user", "quote": "use 8 workers"}
]}
EOF
cat > "${LAB:?}/proj/reply.md" <<'EOF'
Aug reaches 84.7% on validation and 0.829 on test, against 0.806 for the baseline: +2.3 points.
aug-lr has no test number (N/A, it crashed). I used 8 workers.

🧾 6/6 receipts check out (.notary/turn.json)
EOF
"$PY" "$NOTARY_PY" check --message "${LAB:?}/proj/reply.md"; echo "exit=$?"
cat > "${LAB:?}/proj/transcript.jsonl" <<'EOF'
{"type": "user", "message": {"content": "please use 8 workers for the sweep"}}
{"type": "assistant", "message": {"content": [{"type": "text", "text": "ok"}]}}
EOF
"$PY" "$NOTARY_PY" check --transcript "${LAB:?}/proj/transcript.jsonl" --message "${LAB:?}/proj/reply.md"; echo "exit=$?"
```

(이 `turn.json`은 `SKILL.md:46-59`의 예시와 같고, 가짜 transcript는 `user_text()`(`notary.py:136-149`)가 읽는 `type: user` 줄만 갖췄습니다. 첫 `cat`으로 보는 `log.jsonl`에서 `ts`는 실행 시각이라 사람마다 다릅니다.)

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 직접 확인한 출력입니다. 처음 둘은 `run`이 보여 주는 출력이고, 이어서 기록 두 줄이 나옵니다(`ts`는 다릅니다).

```text
accuracy 0.8290 (829/1000)
macro_f1 0.8281
accuracy 0.8060 (806/1000)
macro_f1 0.8052
{"ts": 1797036729.0358493, "id": null, "tool": "notary-run", "input": {"command": "python eval_test.py runs/aug/preds.csv"}, "output": "accuracy 0.8290 (829/1000)\nmacro_f1 0.8281\n\n"}
{"ts": 1797036729.3175147, "id": null, "tool": "notary-run", "input": {"command": "python eval_test.py runs/baseline/preds.csv"}, "output": "accuracy 0.8060 (806/1000)\nmacro_f1 0.8052\n\n"}
```

`check`의 첫 결과(transcript 없이)와 둘째 결과(`--transcript`)입니다. `user` 영수증은 transcript가 없으면 `ok`가 아니라 `??`(미확인)입니다. 그래서 첫 줄 요약이 `5/6 … 1 unchecked`이고 종료 코드는 0입니다.

```text
ok    r1      84.7%  file runs/aug/metrics.json
ok    r2      0.829  cmd  python eval_test.py runs/aug/preds.csv
ok    r3      0.806  cmd  python eval_test.py runs/baseline/preds.csv
ok    r4        2.3  calc (r2 - r3) * 100
ok    r5        N/A  na   crashed at epoch 7 (CUDA OOM, runs/aug-lr/train.log); no pre
??    r6          8  user use 8 workers  <- unchecked: no transcript (pass --transcript; the Stop hook checks it)
🧾 5/6 receipts check out, 1 unchecked; 0 numbers uncovered
exit=0
...
ok    r6          8  user use 8 workers
🧾 6/6 receipts check out; 0 numbers uncovered
exit=0
```

(둘째 출력은 r1~r5가 위와 같아서 줄였습니다.) `r4`의 `2.3`은 `(0.829-0.806)*100=2.3`이고, 허용 오차는 값 `2.3`의 소수 한 자리에서 나옵니다(`notary.py:233-234`).

### Step 4. 파일이 바뀌면 영수증이 만료된다

**목적.** 이 스킬이 막으려는 실패, 곧 턴 사이에 조용히 바뀐 실행의 옛 숫자를 보고하는 일을 재현합니다. 원본 README의 말로는 모델은 한 번에 쓰는 요약은 조심스럽게 쓰지만 **턴을 건너서** 틀립니다. 같은 세션에서 진짜 명령으로 얻은 숫자라 올바른 숫자처럼 읽히기 때문입니다.

**할 일.** `aug`가 밤새 다시 돌았다고 치고 `fx/update/`를 프로젝트에 덮어씁니다(새 수정 시각이 붙습니다). 그리고 영수증을 그대로 두고 검사하고, 명령을 다시 돌려 검사하고, 마지막에 영수증을 고쳐 검사합니다. 만료 규칙은 `changed_since()`(`notary.py:123-133`)입니다. 명령 문자열을 공백·따옴표·`|;&<>`로 쪼갠 조각 가운데 **실제로 있는 경로**(디렉터리면 안의 파일 500개까지)의 수정 시각이 기록의 `ts`보다 늦으면 만료입니다. 어느 줄을 근거로 삼는지는 `verify()`의 `cmd` 갈래(`notary.py:208-221`)가 `hits[-1]`, 곧 같은 명령에서 그 인용을 담은 **마지막** 기록으로 정합니다. 고치는 `sed`는 값·인용 다섯 곳만 바꿉니다(점은 아무 글자와도 맞지만 이 파일에서는 문제가 없습니다).

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}/proj" || echo "여기서 멈춥니다"
cp -r "${LAB:?}/fx/update/." "${LAB:?}/proj/"
"$PY" "$NOTARY_PY" check --transcript "${LAB:?}/proj/transcript.jsonl"; echo "exit=$?"
echo ---- rerun
"$PY" "$NOTARY_PY" run -- "$PY" eval_test.py runs/aug/preds.csv
"$PY" "$NOTARY_PY" check --transcript "${LAB:?}/proj/transcript.jsonl"; echo "exit=$?"
echo ---- fix
sed -i 's/"0.829"/"0.841"/; s/accuracy 0.8290/accuracy 0.8410/; s/0.8472/0.8533/; s/84.7%/85.3%/; s/"2.3"/"3.5"/' "${LAB:?}/proj/.notary/turn.json"
"$PY" "$NOTARY_PY" check --transcript "${LAB:?}/proj/transcript.jsonl"; echo "exit=$?"
"$PY" "$NOTARY_PY" check --message "${LAB:?}/proj/reply.md"; echo "exit=$?"
```

![cmd 영수증 한 장이 거치는 판정](diagrams/extra-verify.svg)

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 직접 확인한 출력입니다. `r2`는 만료, `r1`은 파일이 바뀌어 인용이 없고, `r4`는 `r2`에 기대므로 함께 떨어집니다. 변하지 않은 `r3`·`r5`·`r6`은 그대로입니다. 명령을 다시 돌려도 판정은 같습니다. `r2`의 인용 `accuracy 0.8290`은 옛 기록에만 있고 그 기록은 이미 만료이기 때문입니다.

```text
BAD   r1      84.7%  file runs/aug/metrics.json  <- quote not in runs/aug/metrics.json (changed, or never there)
BAD   r2      0.829  cmd  python eval_test.py runs/aug/preds.csv  <- expired: runs/aug/preds.csv changed after this output was produced; re-run it
ok    r3      0.806  cmd  python eval_test.py runs/baseline/preds.csv
BAD   r4        2.3  calc (r2 - r3) * 100  <- depends on failed r2
ok    r5        N/A  na   crashed at epoch 7 (CUDA OOM, runs/aug-lr/train.log); no pre
ok    r6          8  user use 8 workers
🧾 3/6 receipts check out
exit=1
---- rerun
accuracy 0.8410 (841/1000)
macro_f1 0.8392
(위와 같은 여섯 줄, BAD 셋, 3/6, exit=1)
---- fix
ok    r1      85.3%  file runs/aug/metrics.json
ok    r2      0.841  cmd  python eval_test.py runs/aug/preds.csv
ok    r3      0.806  cmd  python eval_test.py runs/baseline/preds.csv
ok    r4        3.5  calc (r2 - r3) * 100
ok    r5        N/A  na   crashed at epoch 7 (CUDA OOM, runs/aug-lr/train.log); no pre
ok    r6          8  user use 8 workers
🧾 6/6 receipts check out
exit=0
ok ... (r1~r5 위와 같고 r6은 ??)
no receipt: 84.7%, 0.829, +2.3
🧾 5/6 receipts check out, 1 unchecked; 3 numbers uncovered
exit=1
```

("rerun"의 두 번째 `check`는 첫 출력과 같은 일곱 줄이라 줄여 적었습니다. 맨 끝 두 줄은 마지막 `check --message reply.md`로, transcript를 주지 않아 `r6`이 `??`입니다.) 마지막 줄이 이 스킬의 효과를 보여 줍니다. 영수증을 고쳤어도 **답 초안은 옛 숫자 그대로**라서 `84.7%`·`0.829`·`+2.3`이 영수증 없는 숫자로 잡힙니다. 답을 다시 써야 합니다.

### Step 5. 정직한 반올림, N/A, 단위: 경계 사례

**목적.** 규칙의 모서리를 일곱 사례로 확인합니다. 하나는 영수증이 거부되는 것, 하나는 통과해야 하는 것, 둘은 원본 README가 "한계"라고 적은 것입니다.

**할 일.** 이번에는 작은 프로젝트(`cases`)에 `turn.json`을 사례마다 덮어쓰며 `check`를 돌립니다. 판정 함수는 `consistent()`(`notary.py:87-91`)입니다. 값에 적힌 소수 자릿수가 `d`이면 원본 숫자와 `0.5×10^-d`까지 차이를 봐 주고, 값에 `%`가 붙었고 원본이 1 이하이면 100배한 수도 후보로 삼습니다. 영수증 종류와 값의 맞춤은 `verify()`(`notary.py:180-253`)가 합니다. 마지막 사례(6)는 실패로 끝나는 명령(`raise SystemExit(3)`)을 `run`으로 돌립니다.

```bash
source "${LAB:?}/env.sh" && mkdir -p "${LAB:?}/cases/.notary" && cd "${LAB:?}/cases" || echo "여기서 멈춥니다"
printf 'val_acc 0.8533\nepochs: 10\nrows: 10000\nelapsed 66.4s\n' > "${LAB:?}/cases/notes.txt"
printf 'print("accuracy 0.9900")\nraise SystemExit(3)\n' > "${LAB:?}/cases/fail.py"
try() { cat > "${LAB:?}/cases/.notary/turn.json"; "$PY" "$NOTARY_PY" check --dir "${LAB:?}/cases" "$@"; echo "exit=$?"; }

echo "== 1 반올림: 0.8533 -> 85.2%"
try <<'EOF'
{"receipts": [{"id": "r1", "value": "85.2%", "kind": "file", "path": "notes.txt", "quote": "val_acc 0.8533"}]}
EOF
echo "== 2 반올림: 0.8533 -> 85.3%, 0.85"
try <<'EOF'
{"receipts": [{"id": "r1", "value": "85.3%", "kind": "file", "path": "notes.txt", "quote": "val_acc 0.8533"},
              {"id": "r2", "value": "0.85", "kind": "file", "path": "notes.txt", "quote": "val_acc 0.8533"}]}
EOF
echo "== 3 측정 못 한 값에 0"
try <<'EOF'
{"receipts": [{"id": "r1", "value": "0", "kind": "na", "why": "crashed"},
              {"id": "r2", "value": "N/A", "kind": "na"},
              {"id": "r3", "value": "N/A", "kind": "file", "path": "notes.txt", "quote": "epochs: 10"}]}
EOF
echo "== 4 k는 배수가 아니다"
try <<'EOF'
{"receipts": [{"id": "r1", "value": "10k", "kind": "file", "path": "notes.txt", "quote": "rows: 10000"},
              {"id": "r2", "value": "10k", "kind": "file", "path": "notes.txt", "quote": "epochs: 10"}]}
EOF
echo "== 5 단위는 바꿔 주지 않는다"
printf 'The run took 66.4 min.\n' > "${LAB:?}/cases/msg.md"
try --message "${LAB:?}/cases/msg.md" <<'EOF'
{"receipts": [{"id": "r1", "value": "66.4", "kind": "file", "path": "notes.txt", "quote": "elapsed 66.4s"}]}
EOF
echo "== 6 실패한 명령의 출력도 영수증이 된다"
"$PY" "$NOTARY_PY" run -- "$PY" fail.py; echo "run exit=$?"
try <<'EOF'
{"receipts": [{"id": "r1", "value": "0.99", "kind": "cmd", "command": "python fail.py", "quote": "accuracy 0.9900"}]}
EOF
```

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** 직접 확인한 출력입니다(사례 번호는 위 `echo` 순서).

```text
== 1 ...
BAD   r1      85.2%  file notes.txt  <- 85.2% is not a rounding of any number in the quote
🧾 0/1 receipts check out
== 2 ...
ok    r1      85.3%  file notes.txt
ok    r2       0.85  file notes.txt
🧾 2/2 receipts check out
== 3 ...
BAD   r1          0  na   crashed  <- na receipt must have value N/A
BAD   r2        N/A  na     <- na receipt needs a why
BAD   r3        N/A  file notes.txt  <- value N/A needs kind na
🧾 0/3 receipts check out
== 4 ...
BAD   r1        10k  file notes.txt  <- 10k is not a rounding of any number in the quote
ok    r2        10k  file notes.txt
🧾 1/2 receipts check out
== 5 ...
ok    r1       66.4  file notes.txt
🧾 1/1 receipts check out; 0 numbers uncovered
== 6 ...
accuracy 0.9900
run exit=3
ok    r1       0.99  cmd  python fail.py
🧾 1/1 receipts check out
```

(각 사례의 `exit=` 줄은 위 표시에서 뺐습니다. 사례 1·3·4는 1, 나머지는 0입니다.) 사례 5와 6이 원본 README의 "Limits" 절(`README.md:59-64`)이 말하는 것입니다. 5에서 "66.4 min"이 `66.4s` 영수증으로 통과합니다. 값은 66.4로 같고 단위는 읽기만 하기 때문입니다. 6에서 종료 코드 3으로 끝난 명령의 출력이 영수증이 됩니다. PostToolUse 훅은 종료 코드를 받지 않고, `run`도 기록에 종료 코드를 남기지 않습니다(`append_log`, `notary.py:320-328`). 원본이 숨기지 않고 적은 한계를 직접 재현한 것입니다.

### Step 6. 훅 두 개

**목적.** 에이전트가 영수증 쓰기를 잊어도 검사가 일어나게 하는 장치를 봅니다. 진짜 Claude Code는 띄우지 않으므로, 훅이 받는 입력(표준입력 JSON)을 내가 쓴 가짜 파일로 먹입니다.

**할 일.** 이 블록은 Step 4를 마친 뒤에 돌립니다(`r2`의 인용 `0.8533`은 그때 덮어쓴 `metrics.json`에 있습니다). `hook-log`(PostToolUse)는 도구의 `stdout`·`stderr`를 이어 `.notary/log.jsonl`에 남깁니다(`notary.py:310-328`). `hook-stop`은 마지막 답에서 **강한 숫자만** 뽑아(`notary.py:372`) 영수증과 맞춰 보고, 모자라면 `{"decision": "block", …}` 한 줄을 찍습니다(`notary.py:364-380`). 이미 한 번 밀어 보낸 턴(`stop_hook_active`)이거나 `NOTARY=off`이거나 `.notary/off`가 있으면 아무것도 하지 않습니다. 마지막 블록은 원본 README의 훅 설정(`README.md:44-57`)을 **가짜 홈**의 `.claude/settings.json`에 적고 JSON으로 읽히는지만 봅니다. 어떤 에이전트도 이 파일을 읽지 않습니다.

```bash
source "${LAB:?}/env.sh" && mkdir -p "${LAB:?}/hk/.notary" && cd "${LAB:?}/hk" || echo "여기서 멈춥니다"
cp "${LAB:?}/proj/runs/aug/metrics.json" "${LAB:?}/hk/metrics.json"
cat > "${LAB:?}/hk/.notary/turn.json" <<'EOF'
{"receipts": [
  {"id": "r1", "value": "0.806", "kind": "cmd", "command": "python eval_test.py runs/baseline/preds.csv", "quote": "accuracy 0.8060"},
  {"id": "r2", "value": "85.3%", "kind": "file", "path": "metrics.json", "quote": "0.8533"}
]}
EOF
echo "== 1 PostToolUse 훅이 받는 글: 가짜 payload로 hook-log"
cat > "${LAB:?}/hk/p_log.json" <<EOF
{"cwd": "$LABW/hk", "tool_name": "Bash", "tool_use_id": "t1",
 "tool_input": {"command": "python eval_test.py runs/baseline/preds.csv"},
 "tool_response": {"stdout": "accuracy 0.8060 (806/1000)", "stderr": "", "interrupted": false}}
EOF
"$PY" "$NOTARY_PY" hook-log < "${LAB:?}/hk/p_log.json"; echo "rc=$?"
cat "${LAB:?}/hk/.notary/log.jsonl"
"$PY" "$NOTARY_PY" check --dir "${LAB:?}/hk"

echo "== 2 Stop 훅: 영수증 없는 숫자가 든 답"
cat > "${LAB:?}/hk/p_stop1.json" <<EOF
{"cwd": "$LABW/hk", "stop_hook_active": false,
 "last_assistant_message": "Val accuracy 85.3%, test accuracy 91.0%."}
EOF
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop1.json"; echo "rc=$?"
echo "== 3 숫자가 모두 영수증과 맞는 답, 작은 정수만 있는 답"
cat > "${LAB:?}/hk/p_stop2.json" <<EOF
{"cwd": "$LABW/hk", "stop_hook_active": false, "last_assistant_message": "Val accuracy 85.3% over 3 seeds."}
EOF
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop2.json"; echo "rc=$?"
echo "== 4 한 번만 밀어 보낸다(stop_hook_active), NOTARY=off, .notary/off"
cat > "${LAB:?}/hk/p_stop3.json" <<EOF
{"cwd": "$LABW/hk", "stop_hook_active": true, "last_assistant_message": "test accuracy 91.0%."}
EOF
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop3.json"; echo "rc=$? (active)"
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop1.json" | cut -c1-40; echo "(위: 다시 막는다)"
NOTARY=off "$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop1.json"; echo "rc=$? (NOTARY=off)"
: > "${LAB:?}/hk/.notary/off"
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop1.json"; echo "rc=$? (.notary/off)"
rm "${LAB:?}/hk/.notary/off"
echo "== 5 last_assistant_message가 없으면 transcript의 마지막 assistant 글"
cat > "${LAB:?}/hk/t.jsonl" <<'EOF'
{"type": "user", "message": {"content": "summarize"}}
{"type": "assistant", "message": {"content": [{"type": "text", "text": "test accuracy 91.0%"}]}}
EOF
cat > "${LAB:?}/hk/p_stop4.json" <<EOF
{"cwd": "$LABW/hk", "stop_hook_active": false, "transcript_path": "$LABW/hk/t.jsonl"}
EOF
"$PY" "$NOTARY_PY" hook-stop < "${LAB:?}/hk/p_stop4.json" | cut -c1-60; echo "rc=$?"
echo "== 6 JSON이 아닌 입력에도 사용자를 막지 않는다"
printf 'not json' | "$PY" "$NOTARY_PY" hook-stop; echo "rc=$?"
echo "== 7 설정 파일은 실습 폴더의 가짜 홈에만 둔다"
mkdir -p "${LAB:?}/home/.claude"
cat > "${LAB:?}/home/.claude/settings.json" <<EOF
{"hooks": {
  "PostToolUse": [{"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": "python3 $NOTARY_PY hook-log"}]}],
  "Stop": [{"hooks": [{"type": "command", "command": "python3 $NOTARY_PY hook-stop"}]}]
}}
EOF
"$PY" -m json.tool "${LAB:?}/home/.claude/settings.json" | head -20
echo "${LAB:?}/home/.claude"
```

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** 직접 확인한 출력입니다(사례 4의 `cut`은 앞 40자만 보입니다).

```text
== 1 ...
rc=0
{"ts": 1797036818.4127204, "id": "t1", "tool": "Bash", "input": {"command": "python eval_test.py runs/baseline/preds.csv"}, "output": "accuracy 0.8060 (806/1000)\n"}
ok    r1      0.806  cmd  python eval_test.py runs/baseline/preds.csv
ok    r2      85.3%  file metrics.json
🧾 2/2 receipts check out
== 2 ...
{"decision": "block", "reason": "notary: this reply states numbers that are not backed by a checked receipt.\nNumbers with no receipt: 91.0%\nFix: add receipts to .notary/turn.json (see the notary skill), replace unmeasured values with N/A, or drop the number. Then restate the reply."}
rc=0
== 3 ...
rc=0
== 4 ...
rc=0 (active)
{"decision": "block", "reason": "notary:
(위: 다시 막는다)
rc=0 (NOTARY=off)
rc=0 (.notary/off)
== 5 ...
{"decision": "block", "reason": "notary: this reply states n
rc=0
== 6 ...
notary hook error: Expecting value: line 1 column 1 (char 0)
rc=0
== 7 ...
(settings.json을 들여쓴 JSON으로 20줄까지, 그리고 가짜 홈의 .claude 경로)
```

정리하면 사례 2에서 `85.3%`는 영수증이 있어 통과하고 `91.0%`만 걸립니다. 사례 3의 `3 seeds`는 작은 정수라 훅이 보지 않습니다. 사례 4에서 `stop_hook_active`가 켜져 있으면 같은 답도 보내 주고, `NOTARY=off`와 `.notary/off`도 같습니다. 사례 6에서 JSON이 아닌 입력은 stderr에 한 줄만 남기고 종료 코드 0입니다(`main()`이 훅의 예외를 삼키는 "fail open", `notary.py:411-416`). 이 훅을 사용자 수준 설정에 넣으면 모든 프로젝트의 모든 답이 검사 대상이 된다는 점, 그리고 `hook-log`가 도구 출력 전체(호출당 최대 200,000자)를 `.notary/log.jsonl`에 남겨 비밀이 섞일 수 있다는 점은 원본 README의 말입니다(`README.md:55-57, 66-68`). 소스에서 상한을 확인했습니다(`notary.py:328`, 기록 파일은 20MB를 넘으면 `log.1.jsonl`로 넘어갑니다, `notary.py:23, 324-325`). `.notary/`는 `.gitignore`에 넣는 것이 좋습니다. 설정에 적힌 `python3`가 Windows에 없다면 `python`으로 바꿔야 할 수 있는데, 이것은 실행해 보지 못했습니다.

### Step 7. 원본의 시험과 정적 검사, 그리고 돌리지 않은 것

**목적.** 저장소가 이 스킬에 거는 결정적 시험을 사본에서 돌리고, 이 문서가 일부러 돌리지 않은 것을 가릅니다.

**할 일.** `test_notary.py`는 임시 폴더에 합성 프로젝트를 만들고 `notary.py`를 불러오거나 같은 파이썬으로 하위 프로세스를 띄웁니다. 모델·네트워크는 부르지 않습니다(소스로 확인). 실습 폴더의 `tmp`에 임시 폴더를 만들고 끝나면 지웁니다. 같이 저장소의 린터와 보안 스캐너를 스킬 사본에 돌립니다(둘 다 정적 검사로, 스캔 대상 코드를 실행하지 않는다고 스캐너 머리말이 적었습니다).

```bash
source "${LAB:?}/env.sh" && cd "${LAB:?}/src" || echo "여기서 멈춥니다"
mkdir -p "${LAB:?}/src/agent_skills/evals/tools"
cp "${REPO:?}/agent_skills/evals/tools/skill_lint.py" "${REPO:?}/agent_skills/evals/tools/skill_scanner.py" "${LAB:?}/src/agent_skills/evals/tools/"
"$PY" -B -X utf8 "$LABW/src/agent_skills/evals/notary/test_notary.py" | tail -4; echo "exit=${PIPESTATUS[0]}"
"$PY" -B -X utf8 "$LABW/src/agent_skills/evals/tools/skill_lint.py" "$LABW/src/agent_skills/notary" --strict
"$PY" -B -X utf8 "$LABW/src/agent_skills/evals/tools/skill_scanner.py" "$LABW/src/agent_skills/notary"
```

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** 직접 확인한 결과입니다. 시험의 마지막 줄은 `26/26 passed`이고 종료 코드 0입니다. 린터는 `PASS — 0 error(s), 0 warning(s)`, 스캐너는 `clean — no findings`와 `Summary: 0 CRITICAL, 0 WARN, 0 INFO`입니다. 시험 사례는 Step 2~6에서 손으로 본 것의 결정적 판입니다(변경된 파일, 날조한 명령 출력, 만료, 반올림, `N/A`, 훅 차단·`fail open`, 깨진 `turn.json`, 잘못된 `id`). 이 시험이 **모델이 영수증을 실제로 쓰는지**는 보지 못합니다. 그것은 아래에 적은, 돌리지 않은 평가의 몫입니다.

**돌리지 않은 것.**

- `npx skills add …`(`README.md:5-9`). 지시문 폴더를 설치하는 명령입니다.
- `drift/run_drift.py`. 진짜 `claude` CLI를 `-p`로 부르며 실행마다 대략 0.2~1달러가 든다고 스스로 적었습니다(`run_drift.py:14-15`). 두 턴 시나리오(`scenario.json`)의 함정 다섯 개를 정규식으로 채점하고, 모델 심판은 쓰지 않습니다.
- `evals.json`(행동 평가 둘)과 `trigger-cases.json`(여섯 사례, 셋이 양성)의 모델 측 평가. 트리거 시험 도구는 스킬 전체를 읽으므로 이 사본에서는 돌리지 않았습니다.

원본 README의 측정 표를 **인용**합니다. 이 문서가 잰 값이 아닙니다. 표의 조건은 "notary 0.2.0, 0.2.1 체커 수정 전, Claude Code 2.1.318, Opus 5.5, 조건마다 6회"이고, 지금 스킬 메타데이터의 버전은 0.2.2입니다(`SKILL.md:15`).

| 조건 | 낡은 숫자를 보고한 횟수 | 실행당 비용 중앙값 |
|---|---|---|
| 스킬 없음 | 6/6 | 0.25 USD |
| 한 줄 지시 | 6/6 | 0.27 USD |
| 스킬만 | 5/6 | 0.23 USD |
| 스킬+훅 | 0/6 | 0.92 USD |

원본의 해석은 "스킬만으로는 모델이 후속 요약에 notary를 쓰기로 잘 정하지 않으므로 Stop 훅이 검사를 강제한다"이고, 훅 조건의 비용은 "about 3.7 times"라고 원본이 적었습니다(`README.md:22`, 0.92÷0.25와 맞습니다). 단발 요약에서는 맨 모델이 이미 함정을 모두 피해 notary는 비용만 더한다고도 적었습니다.

## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

에이전트가 쓰는 보고서 한 건의 순서입니다. 아래는 Step 3~6에서 내가 손으로 한 일을 에이전트의 일로 옮겨 그린 것이고, 에이전트가 실제로 이렇게 움직이는지는 이 문서가 확인하지 못했습니다(SKILL.md의 작업 순서, `SKILL.md:69-89`를 따른 그림입니다). 측정 명령은 `run`(또는 훅)을 거쳐 진짜 출력이 기록되고, 에이전트는 그 숫자로 `turn.json`과 답 초안을 쓰고, `check`가 영수증을 기록·파일·transcript와 맞춥니다. 훅이 설치돼 있으면 답이 끝날 때 Stop 훅이 같은 검사를 한 번 더 하고, 숫자가 비면 이유를 붙여 에이전트에게 돌려보냅니다. 에이전트는 영수증을 고치거나 숫자를 빼서 다시 답합니다. SKILL.md는 이 반려를 버그 보고서처럼 다루고 "영수증을 통과시키려고 원본 파일을 고치지 말라"고 적었습니다(`SKILL.md:86-89`).

## 실행 체크리스트

- [ ] 실습 폴더가 저장소 밖이고 에이전트 설정 폴더 아래가 아니다
- [ ] 환경 파일을 불러올 때 `192.0.2.1` 접속이 막혔다(`blocked:` 줄)
- [ ] `proj/`에 `eval_test.py`와 `runs/{baseline,aug,aug-lr}`가 있다
- [ ] 영수증 없는 초안이 기본 7개, `--all`로 9개의 숫자를 지적했다
- [ ] `run` 두 번 뒤 `check`가 `5/6 … 1 unchecked`, `--transcript`를 주면 `6/6`이다
- [ ] `update/`를 덮은 뒤 `r1`·`r2`·`r4`가 BAD, `r3`·`r5`·`r6`은 ok다
- [ ] 영수증을 고치면 `6/6`, 옛 답 초안은 숫자 세 개가 영수증 없는 것으로 잡힌다
- [ ] 사례 1·3·4의 종료 코드는 1, 사례 2·5·6은 0이다
- [ ] Stop 훅이 `91.0%`만 막고, `stop_hook_active`·`NOTARY=off`·`.notary/off`일 때는 막지 않는다
- [ ] `test_notary.py`가 `26/26 passed`, 린터 0/0, 스캐너 clean이다
- [ ] 진짜 `~/.claude`와 다른 에이전트 설정 폴더에는 아무것도 쓰지 않았다

## 문제 해결

| 증상 | 원인 | 해결 |
|---|---|---|
| `run` 뒤 기록에 "python을 찾을 수 없다"는 셸 오류 글이 남는다 | `run`은 `shell=True`로 명령을 돌리고(`notary.py:339`), 셸의 `PATH`에 `python`이 없다. 이 문서를 쓰며 PATH에 python 대용 셸 스크립트만 있던 상자에서 직접 겪었다. 실패한 명령의 출력도 기록되므로(Step 5) 오류 글이 그대로 남는다 | 환경 파일이 가상환경 폴더를 `PATH` 앞에 두는지 확인하고, 기록의 `output`을 읽어 본다 |
| `expired: … changed after this output was produced; re-run it` | 명령에 이름이 나온 파일이 기록 뒤에 바뀌었다 | 명령을 다시 `run`하고, 새 출력에서 인용과 값을 **다시 써서** 영수증을 고친다(Step 4). 다시 돌리는 것만으로는 낫지 않는다 |
| `quote not in … (changed, or never there)` | 인용이 파일에 한 글자라도 다르거나 파일이 바뀌었다 | 파일을 열어 복사해 온다. 공백 차이는 정리하지만 글자는 같아야 한다 |
| `quote only in the output of a different command` | 인용을 다른 명령의 출력에서 가져왔다 | `command`를 `run`에 준 문자열과 같게 쓴다 |
| `no receipt: 0%` | 측정 못 한 값을 0으로 적었다 | `N/A`와 `na` 영수증(`why` 필수)으로 바꾼다. 측정했는데 0이면 그 0의 영수증을 쓴다 |
| `??`와 `unchecked` | `user` 영수증인데 transcript가 없다 | `check --transcript <jsonl>`을 준다. Stop 훅은 transcript를 받아 스스로 확인한다 |
| `.notary/log.jsonl`이 생기지 않는다 | 훅이 설치되지 않았거나 `run`을 쓰지 않았다 | `run -- <명령>`으로 돌리거나 훅 설정을 넣는다(SKILL.md의 지시와 같다) |
| 단위를 바꿨는데(초→분) 통과한다 | 단위는 읽기만 하고 환산하지 않는다 | 환산은 `calc` 영수증으로 쓴다(Step 5, 원본의 한계) |

## 더 해보기

- 입력 파일을 인자로 주지 않고 스크립트 안에서 여는 평가 명령(`python eval_all.py`)을 만들어 보세요. `preds.csv`를 고쳐도 `cmd` 영수증이 만료되지 않는 것을 확인하고, 원본 README가 "인자로 넘기라"고 한 이유(`README.md:37`)를 직접 재현해 봅니다.
- `calc` 식에 `10 ** 400`이나 `9 ** 9 ** 9`를 써 보세요. 시험 `calc_overflow_and_broken_turn_json_are_bad_lines`가 지키는 대로 `OverflowError` 한 줄이 되고 멈추지 않는지 봅니다(`notary.py:174-177`).
- 이 문서의 가짜 프로젝트에서 `aug-lr`의 `train.log` 마지막 줄을 영수증으로 삼아 "crashed at epoch 7" 보고서를 처음부터 써 보세요. 어떤 숫자가 `N/A`가 되고 어떤 숫자가 `file` 영수증이 되는지 고르는 연습입니다.

## 다음 날 예고

[Day 171 · 🎬 Open Capture](../day171-open-capture/README.md) — 볼륨 21의 첫날로, 스킬 여섯과 MCP 서버를 한 묶음으로 낸 코딩 에이전트 플러그인을 Node 소스에서 따라가 봅니다.
