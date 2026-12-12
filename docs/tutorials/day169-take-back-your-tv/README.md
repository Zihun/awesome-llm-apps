# Day 169 · 📺 Take Back Your TV

> 볼륨 19 🛠️ 독립 앱·도구 · 난이도 ★☆☆ · 예상 소요 95분(돌릴 것은 없지만 읽을 것이 많습니다. 영어 지시 문서 146줄과 소개문 51줄을 절마다 읽고, `rg` 열 줄 안팎으로 줄 번호를 맞춰 보며, 에이전트에게 맡긴 것과 적히지 않은 것을 가려내는 데 시간이 듭니다.) · API 비용 0원(이 문서는 LLM도 TV도 건드리지 않았습니다. 진짜로 에이전트에게 시키면 그 에이전트의 사용량이 듭니다) · 원본 앱: `advanced_llm_apps/take-back-your-tv`

## 오늘 만들 것

만들 것이 없는 날입니다. 이 앱에는 코드가 한 줄도 없고, **코딩 에이전트에게 주는 지시 문서 한 장**(`agent.md`)과 사람이 읽는 `README.md`가 전부입니다. 독자가 에이전트(Claude Code, Codex, Gemini CLI, Cursor)에게 "이 파일을 읽고 내 TV에 해 줘"라고 하면, 에이전트가 ADB로 안드로이드 TV에 붙어 광고 앱을 끄고, 홈 화면을 사진 위주의 런처로 바꾸고, 얼굴을 피해 사진을 자르고, 끝에 디버깅을 다시 끕니다. 오늘은 그 문서를 한 절씩 따라가며 **에이전트에게 무엇을 어떤 순서와 안전장치로 시키는지**를 읽습니다. 볼륨 19의 둘째 날이고, 같은 "🛠️ Standalone Apps & Tools" 절에 나중에 들어온 앱입니다. 앞날은 [Day 168](../day168-excaliflow/README.md)입니다.

먼저 밝힐 것이 있습니다. **이 문서는 아무것도 실행하지 않았습니다.** ADB도, TV도, 코딩 에이전트도, 파이썬이나 노드도 쓰지 않았고, 한 일은 두 파일을 읽고 `rg`와 `wc`로 줄을 찾아본 것이 전부입니다. 그래서 이 지시 문서를 따랐을 때 TV에서 실제로 무슨 일이 생기는지는 모릅니다. 아래에서 "직접 확인"이라 쓴 것은 독자도 돌릴 수 있는 읽기 명령과 그 출력이고, "추정"이라 쓴 것은 파일에 적혀 있지 않은 것을 제가 채운 것입니다. 알게 된 것은 다섯입니다.

1. 지시 문서 안의 셸 명령은 다섯 개뿐입니다(`pm disable-user`, `pm enable`, `getprop`, `dumpsys package`, `adb connect`). 나머지는 모두 "무엇을 하라"만 적혀 있고 어떻게는 에이전트가 정합니다(Step 1).
2. "Nothing is uninstalled"는 끄기(`pm disable-user`)로 지키지만, 되돌리기로 구체적으로 적힌 것은 `pm enable`과 설정 메뉴 경로뿐입니다. 설정 백업을 복원하는 방법과 설치한 런처를 치우는 방법은 이 파일에 적혀 있지 않습니다. 복원은 권하는 런처 cleanyourtv에 딸린 ADB 도구가 있다고 소개할 뿐입니다(Step 2, 4, 5).
3. 네트워크 디버깅은 연결(2절)부터 잠그기(7절)까지 켜져 있습니다. 중간에 멈췄을 때 7절로 가라는 말은 파일에 없습니다(Step 3, 7).
4. 런처는 소스에서 빌드하라고 하는데, 두 파일 어디에도 빌드 도구나 `adb` 설치가 준비물로 적혀 있지 않습니다(Step 5).
5. "사진이 컴퓨터를 떠나지 않는다"는 약속은 에이전트가 고르는 도구에 기댑니다. 얼굴 찾기는 "운영체제 자체 도구"라고만 적혀 있고, 에이전트 자신이 사진을 보는 일은 다루지 않습니다(Step 6).

![완성 아키텍처](diagrams/overview.svg)

위 그림은 누가 누구와 이야기하는지를 보입니다. 사람은 에이전트에게 말하고 리모컨으로 TV를 만지며, 에이전트는 ADB로 TV에 붙고 컴퓨터의 파일과 도구를 씁니다. 리모컨 조작은 화살표를 긋지 않고 TV 상자의 글로 적었습니다. 요청 한 번의 순서는 아래 "요청 한 건이 흐르는 과정"에 그렸습니다.

## 사전 준비

| 서비스/도구 | 용도 | 발급·설치 |
|---|---|---|
| bash(Git Bash), `rg`(ripgrep), `wc` | 아래 읽기 명령 전부. **이 문서는 Windows의 Git Bash에서 `rg` 16.0.0으로 돌렸습니다.** `rg`가 없으면 설치하거나 `grep -n -E`로 바꿔 쓰되, 그렇게는 돌려 보지 않았습니다 | Git for Windows, ripgrep |
| git, 이 저장소의 클론 | 두 파일을 읽습니다 | `git clone https://github.com/Shubhamsaboo/awesome-llm-apps` |
| Android TV·Google TV, `adb`, 코딩 에이전트 | **필요 없습니다.** 이 문서는 어느 것도 쓰지 않았습니다. 진짜로 TV에 시키는 일은 이 문서 바깥의 일입니다 | 없음 |
| API 키 | **필요 없습니다.** | 없음 |

이 문서의 명령은 파일을 읽기만 하고 아무것도 쓰지 않으며 네트워크에 닿지 않습니다. 그래서 다른 날처럼 실습 폴더나 가드를 만들지 않습니다. 명령은 bash 전용입니다.

## 아키텍처 한눈에 보기

| 컴포넌트 | 역할 | 코드 위치 |
|---|---|---|
| 머리말 | 누구에게 맞고(안드로이드 TV·구글 TV) 누구에게 안 맞는지(삼성·LG·로쿠, 파이어 TV) | `advanced_llm_apps/take-back-your-tv/agent.md:1-18` |
| 안전 규칙 | 끄기만, 백업 먼저, 건드리지 않을 것, 사진은 컴퓨터에, 거절당하면 멈춤 | `advanced_llm_apps/take-back-your-tv/agent.md:20-33` |
| 1. 먼저 묻기 | 네 가지 질문 | `advanced_llm_apps/take-back-your-tv/agent.md:35-43` |
| 2. 연결 | 개발자 옵션, 디버깅, `adb connect` | `advanced_llm_apps/take-back-your-tv/agent.md:45-50` |
| 3. 정리 | 넷으로 나눈 배치, 배치마다 목록 파일, 재부팅 | `advanced_llm_apps/take-back-your-tv/agent.md:52-64` |
| 4. 홈 화면 교체 | 런처, 잠금 위험 둘, 배치표, 시안 | `advanced_llm_apps/take-back-your-tv/agent.md:66-96` |
| 5. 사진 준비 | 글자가 닿는 자리 재기, 얼굴 피해 자르기, 밝기순 | `advanced_llm_apps/take-back-your-tv/agent.md:98-114` |
| 6. 화면 보호기 | 가운데 78%만 보이는 것에 맞춘 프레임 | `advanced_llm_apps/take-back-your-tv/agent.md:116-128` |
| 7. 다시 잠그기 | 디버깅 끄기, 승인 취소, 재시작, 5555 확인, 메모 | `advanced_llm_apps/take-back-your-tv/agent.md:130-136` |
| 일하는 법 | 시안 먼저, TV에서 확인, 하나씩, 확인 못 한 것 말하기 | `advanced_llm_apps/take-back-your-tv/agent.md:138-146` |
| 사람용 소개 | 무엇을 얻는지, 준비물, 쓰는 법, 알아 둘 것 | `advanced_llm_apps/take-back-your-tv/README.md:1-51` |

## 단계별 진행

### Step 1. 폴더에 무엇이 있는지 센다

**목적.** 앱이 "코드 없는 지시 문서"라는 것을 숫자로 확인하고, 문서가 에이전트에게 주는 셸 명령이 몇 개인지 셉니다.

**할 일.** 저장소를 클론한 폴더(저장소의 부모 폴더)에서 시작합니다.

```bash
cd awesome-llm-apps
APP=advanced_llm_apps/take-back-your-tv
ls "$APP"
wc -l "$APP/agent.md" "$APP/README.md"
rg -c '\x60{3}' "$APP/agent.md" || echo "코드 펜스 0개"
rg -n '^## ' "$APP/agent.md"
rg -n -o 'pm disable-user --user 0 <package>|pm enable|getprop|dumpsys package <name>|adb connect <tv ip>:5555' "$APP/agent.md"
```

`\x60`은 백틱 글자이고, 마지막 줄은 셸 명령이 적힌 줄을 찾습니다. 패턴 속 `|`는 "또는"입니다.

![Step 1까지의 구성](diagrams/step1.svg)

**확인.** 출력은 다음과 같습니다(직접 확인).

```text
agent.md
README.md
 146 advanced_llm_apps/take-back-your-tv/agent.md
  51 advanced_llm_apps/take-back-your-tv/README.md
 197 total
코드 펜스 0개
20:## Ground rules
35:## 1. Ask first
45:## 2. Connect
52:## 3. Clean up
66:## 4. Replace the home screen
98:## 5. Prepare the photos
116:## 6. Screensaver
130:## 7. Lock it back up
138:## How to work
24:pm disable-user --user 0 <package>
24:pm enable
26:getprop
30:dumpsys package <name>
49:adb connect <tv ip>:5555
```

폴더에는 파일이 둘뿐이고, `agent.md`에는 코드 블록이 없습니다. 명령은 문장 속에 인라인으로 박혀 있고 모두 다섯입니다. 절은 안전 규칙, 번호 붙은 일곱 절, 일하는 법 순서입니다. 화면 캡처, 앱 설치, 파일 옮기기, 화면 보호기 설정에 쓸 `adb` 하위 명령은 어디에도 없습니다. 그것들은 에이전트가 정하며, 이 문서가 뒤에서 어떤 명령이 쓰일 것이라고 말하면 그것은 **추정**입니다. 실제 대화에서는 에이전트가 이 일곱 절의 순서로 움직이는지가 첫 확인거리입니다(이 문서는 에이전트를 돌리지 않았습니다).

### Step 2. 안전 규칙을 읽는다

**목적.** 일곱 절보다 먼저 나오는 "Ground rules"가 에이전트의 손을 어디까지 묶는지 봅니다. 문서에서 가장 무게가 실린 절입니다(`advanced_llm_apps/take-back-your-tv/agent.md:20-33`).

**읽기(소스로 확인).** 규칙은 여섯입니다.

- 끄기만 하고 지우지 않습니다. `pm disable-user --user 0 <package>`를 패키지 하나씩 쓰고, `pm enable`로 하는 일을 전부 되돌릴 수 있어야 합니다. 루트도 플래싱도 없습니다(`agent.md:24-25`).
- 첫 변경 전에 백업합니다. 패키지 전체 목록, 이미 꺼진 것, `getprop`, 설정이며, 끄는 것의 목록도 따로 둡니다(`agent.md:26-27`).
- TV를 TV답게 하는 것은 건드리지 않습니다. HDMI 입력과 튜너, 리모컨·블루투스 페어링, 화상 키보드, 플레이 스토어와 서비스, 설정, 시스템 UI, 안드로이드 핵심 패키지입니다. 무슨 일을 하는지 모르면 `dumpsys package <name>`을 보고 **물어봅니다**(`agent.md:28-30`).
- 공장·서비스 메뉴 앱은 보기만 해도 열지 않습니다(`agent.md:31`).
- 사진, 백업, 스크린샷은 컴퓨터에 둡니다. 올리지 않고 커밋하지 않습니다(`agent.md:32`).
- TV가 거절하면 멈추고 말합니다. 반복 시도하지 않습니다(`agent.md:33`).

**할 일.** 되돌리기에 대한 말이 두 파일에서 어떻게 다른지 찾습니다.

```bash
rg --sort path -n -i 'uninstall' "$APP/agent.md" "$APP/README.md"
```

![Step 2까지의 구성](diagrams/step2.svg)

**확인.** 출력은 다음과 같습니다(직접 확인). 파일을 둘 주면 `rg`는 찍는 순서가 실행마다 달라질 수 있어서 `--sort path`로 고정했습니다.

```text
advanced_llm_apps/take-back-your-tv/agent.md:24:- Disable, never uninstall: `pm disable-user --user 0 <package>`, one package at a time. `pm enable` must
advanced_llm_apps/take-back-your-tv/README.md:14:- Ad, telemetry and unused preinstalled apps switched off. Nothing is uninstalled.
```

`README.md`의 "Nothing is uninstalled"는 `agent.md`의 이 규칙에서 나옵니다. 그런데 되돌리기를 구체적으로 적은 곳은 `pm enable`과 7절의 설정 메뉴 경로(`agent.md:136`)뿐입니다. 설정을 백업하라고는 하지만(`agent.md:27`) 그 백업을 복원하는 방법은 이 파일에 없습니다. 런처의 바탕으로 권하는 cleanyourtv에 백업·끄기·복원용 ADB 도구가 딸려 있다는 소개(`agent.md:68-69`, Step 5)가 전부입니다. 홈 화면 런처는 나중에 **설치**되는데(Step 5), 그것을 치우는 방법도 없습니다. 그래서 "everything can be undone"(`advanced_llm_apps/take-back-your-tv/README.md:42`)은 끈 앱을 되살리는 것에 대해서는 문서로 뒷받침되고, 그 밖의 변경에 대해서는 문서가 말하지 않는다고 읽는 것이 정확합니다. 에이전트와의 대화에서는 첫 변경 전에 백업 파일이 컴퓨터에 생겼다고 말하는지, 그 위치를 알려 주는지가 확인거리입니다.

### Step 3. 먼저 묻고 연결한다

**목적.** 에이전트가 TV에 손대기 전에 무엇을 묻고, 어떻게 연결하며, 연결 중에 TV가 어떤 상태인지 봅니다.

**읽기(소스로 확인).** 연결 전에 한꺼번에 묻는 것은 넷입니다(`advanced_llm_apps/take-back-your-tv/agent.md:35-43`). 가장 자주 여는 앱 넷, 쓰는 기능(음성 비서, 크롬캐스트·에어플레이, 라이브 TV, 미리 깔린 스트리밍 앱 — 쓰는 것은 켜 둡니다), 인사말에 쓸 이름, 사진 폴더 위치입니다. 연결은 사람의 손이 필요합니다(`agent.md:45-50`). 사람이 개발자 옵션을 켜고(빌드 번호에서 OK를 일곱 번 누름) USB 또는 네트워크 디버깅을 켭니다. 에이전트는 네트워크에서 TV를 찾아 `adb connect <tv ip>:5555`를 하고, 사람이 TV 화면의 승인 창을 허용합니다. 에이전트는 모델, 안드로이드 버전, 화면 크기를 확인한 뒤에야 진행합니다. 에이전트가 TV의 주소를 어떻게 찾는지는 적혀 있지 않습니다.

**할 일.** 질문 넷과 승인 창이 파일에 있는지 줄로 확인합니다.

```bash
rg -n -o '^[0-9]+\. .{0,50}' "$APP/agent.md" | head -4
rg -n 'accept the prompt|Check the model' "$APP/agent.md"
```

![Step 3까지의 구성](diagrams/step3.svg)

**확인.** 두 명령의 출력은 이렇게 나옵니다. 첫 명령은 `rg`가 번호 줄을 파일 순서로 내므로 앞의 넷이 질문 넷입니다(직접 확인).

```text
39:1. Which four apps do you open most? They go on the h
40:2. Which of these do you use: voice assistant, Chrome
42:3. What name or names should the greeting show?
43:4. Where's the photo folder?
50:ask them to accept the prompt on the TV. Check the model, Android version and screen size before going on.
```

**알아 둘 것(일반 지식, 이 문서는 확인하지 않음).** 네트워크 ADB는 TV가 포트 5555에서 연결을 받는다는 뜻이고, 처음 붙는 컴퓨터는 TV 화면의 승인 창을 거칩니다. 지시서에서 이 상태가 유지되는 시간은 2절에서 7절까지, 원본 README가 말한 "about an hour"(`advanced_llm_apps/take-back-your-tv/README.md:21`) 안팎입니다. 같은 Wi-Fi의 다른 기기가 그 시간 동안 같은 포트로 말을 걸 수 있습니다. 승인이 막아 주지만, 승인 창에서 "항상 허용"류를 고르면 그 허용이 남습니다. 7절이 승인 취소를 시키는 이유가 이것으로 읽힙니다. 한 가지 틈도 있습니다. 규칙은 "TV가 거절하면 멈추고 말하라"(`agent.md:33`)이고, 멈춘 뒤 7절로 가서 디버깅을 끄라는 말은 어디에도 없습니다. 중간에 멈추면 디버깅이 켜진 채 남을 수 있으니, 에이전트에게 멈출 때도 7절을 하라고 덧붙여 말하는 편이 안전합니다(이것은 제 권고이고 파일에는 없습니다).

### Step 4. 작은 배치로 정리한다

**목적.** 무엇을, 어떤 순서로, 어떤 되돌릴 길과 함께 끄는지 봅니다.

**읽기(소스로 확인).** 네 배치이고 안전한 것부터입니다(`advanced_llm_apps/take-back-your-tv/agent.md:52-64`). ① 제조사의 광고·콘텐츠·추천 앱, ② 텔레메트리와 미리 깔린 앱, ③ 쓰지 않는다고 한 구글 앱, ④ 안 본다고 한 스트리밍 앱. 배치마다 스크린샷을 찍고, **배치마다 목록 파일 하나**를 둡니다. 그래야 한 배치만 되돌릴 수 있습니다. 펌웨어 업데이터는 사람이 원하지 않으면 켜 둡니다. 텔레메트리 패키지가 업데이터를 겸하는 것 같으면 알립니다. 끝에 한 번 재부팅해서 꺼진 것이 그대로인지 봅니다.

**할 일.** 이 절에 쓰인 되돌리기 말들을 찾습니다.

```bash
rg -n -i 'list file|Reboot|firmware' "$APP/agent.md"
```

![Step 4까지의 구성](diagrams/step4.svg)

**확인.** 출력은 `61:Keep one list file per batch so any batch can be undone alone. Leave the firmware updater on unless they`와 `64:Reboot once at the end and check that everything is still off.` 두 줄입니다(직접 확인; 목록 파일과 펌웨어 말이 같은 61행에 있습니다). 이 문서가 돌려 본 것은 이 줄 찾기까지이고, 에이전트가 TV에서 무엇을 끄는지는 돌려 보지 않았습니다. 진짜 대화에서는 배치가 끝날 때마다 "무엇을 껐고 목록 파일이 어디에 있는지"를 에이전트가 말하는지 봅니다. 문서에는 목록 파일을 **어디에** 둘지가 없으므로, 위치를 에이전트가 정합니다(추정). 사진과 백업이 컴퓨터에 남는다는 규칙(`agent.md:32`)이 이 파일들에도 걸리는지 물어 두면 좋습니다.

### Step 5. 홈 화면을 바꾼다

**목적.** 런처를 어디서 얻고, TV를 못 쓰게 만들 수 있는 두 함정이 어떻게 막히는지 봅니다.

**읽기(소스로 확인).** 오픈소스 런처를 소스에서 빌드하라고 합니다. [cleanyourtv](https://github.com/Gathin23/cleanyourtv)(MIT)가 좋은 바탕이고 백업·끄기·복원용 ADB 도구가 딸려 있다고 하며, 아무 데서나 받은 빌드된 APK는 깔지 않습니다(`advanced_llm_apps/take-back-your-tv/agent.md:66-70`). 이 문서는 cleanyourtv를 열어 보지 않았으니 그 말이 맞는지는 모릅니다. 잠금 위험은 둘입니다(`agent.md:72-78`). 하나는 순서로, 새 런처를 설치해 **홈이 된 것을 확인한 뒤에** 기존 것을 끕니다. 다른 하나는 구글 TV의 설정 마법사가 저장된 Wi-Fi를 쥐고 있을 수 있다는 것입니다. 그때 끄면 TV가 Wi-Fi에서 떨어지고 ADB를 잃습니다. 먼저 사람이 그 네트워크를 지우고 다시 붙게 하고, 범위 밖의 오래된 저장 네트워크도 봅니다. 여기서 드러나는 것이 있습니다. `pm enable`로 되돌린다는 약속은 ADB가 살아 있을 때의 이야기이고, ADB를 잃는 사고에서는 TV의 설정 메뉴로 되살리는 길(Step 7)만 남습니다.

배치(`agent.md:80-88`)는 시계(왼쪽 위, 약 74sp 가늘게, AM/PM 없음), 날짜(13sp), 버튼(오른쪽 위, 아이콘만), 인사(왼쪽 아래, 이름은 약 37sp 세리프 이탤릭), 앱(오른쪽 아래, 글자만 18sp, 초점 받은 것은 밝게 밑줄, 나머지는 약 55%)입니다. 사진 위에 어두운 막, 글로우, 앱 뒤의 띠를 두지 않으며(`agent.md:91-92`), 가장 긴 앱 이름은 진짜 화면에서 확인하고(`agent.md:93`), 만들기 전에 시안 서넛을 그들의 사진 위에 보여 주고 고르게 합니다(`agent.md:96`).

**할 일.** 준비물에 빌드 도구가 적혀 있는지 찾습니다.

```bash
rg -n -i 'sdk|gradle|platform-tools|java' "$APP/agent.md" "$APP/README.md" || echo "0건"
```

![Step 5까지의 구성](diagrams/step5.svg)

**확인.** 출력은 `0건`입니다(직접 확인). 두 파일 어디에도 안드로이드 SDK, Gradle, 자바, `adb` 설치가 준비물로 없습니다. 사람용 준비물(`advanced_llm_apps/take-back-your-tv/README.md:16-21`)은 TV, 같은 Wi-Fi의 컴퓨터, 셸 명령을 돌리는 에이전트, 사진 폴더, 한 시간이 전부입니다. 소스에서 빌드하라면서 빌드 환경을 말하지 않으니, 에이전트가 필요한 것을 컴퓨터에 설치하자고 제안할 가능성이 큽니다(추정). 그때 무엇을 어디서 받아 설치하는지는 독자가 눈여겨볼 곳입니다. 대화에서의 확인은 시안을 보여 주는지, 새 런처가 홈이 된 것을 확인했다고 말한 **다음에** 기존 런처를 끄는지입니다.

### Step 6. 사진을 고르고 화면 보호기를 만든다

**목적.** "글자가 얼굴 위에 오지 않게"가 어떤 순서로 지켜지는지, 그리고 "사진이 컴퓨터를 떠나지 않는다"가 무엇에 기대는지 봅니다.

**읽기(소스로 확인).** 사진 준비는 여섯 걸음입니다(`advanced_llm_apps/take-back-your-tv/agent.md:98-114`). 완성된 홈 화면을 캡처해 시계·인사·앱·버튼이 앉은 자리를 재고, 컴퓨터에서 운영체제 자체 도구로 얼굴을 찾고, 사진마다 그 자리 아래에 얼굴이 오지 않는 16:9 크롭을 고릅니다. 얼굴이 약 5% 넘게 가려지면 그 사진은 버립니다. 인물 사진은 홈에 잘 안 맞아 화면 보호기로 돌립니다. 그다음 배경을 사람보다 조금 더 어둡게 하고 글자 자리 귀퉁이에 부드러운 그라데이션을 넣고, 밝기순으로 정렬해 밤에는 어두운 것만 보이게 하며, 캡션은 장소와 달입니다. GPS로 장소를 추측하면 추측이라고 적고, 좌표는 온라인 서비스에 보내지 않습니다. 사진은 5분쯤마다 바뀝니다.

화면 보호기(`agent.md:116-128`)는 확대하며 흐르는 방식이라 화면 가운데 약 78%만 남는다는 사실에서 출발합니다. 그래서 TV 해상도로 프레임을 먼저 만듭니다. 풍경은 얼굴 둘레로 자르고, 인물은 자기 흐린 사본 위에 카드로 놓거나 둘을 나란히 두고, 얼굴은 가운데 안전 영역 안에 두고, 사진당 약 20초입니다. 보호기를 켜서 몇 장 지나가는 것을 보기 전에는 된다고 말하지 않습니다.

**할 일.** 숫자와 개인정보에 관한 줄을 찾습니다.

```bash
rg -n '5%|78%|20 seconds|five minutes|55%' "$APP/agent.md"
rg --sort path -n -i 'locally|upload|coordinates|operating system' "$APP/agent.md" "$APP/README.md"
```

![Step 6까지의 구성](diagrams/step6.svg)

**확인.** 출력은 다음과 같습니다(직접 확인).

```text
88:| Apps | Bottom right | The four app names as plain words (18sp). No tiles or icons. The focused one is bright with an underline, the others are at about 55% |
106:   about 5% of a face covered, skip that photo. Portraits rarely work on Home; save them for the
114:Rotate the photos every five minutes or so.
119:central 78%. Portraits and selfies sent in as they are lose the tops of heads.
126:- About 20 seconds per photo.
advanced_llm_apps/take-back-your-tv/agent.md:32:- Their photos, backups and screenshots stay on their computer. Don't upload them and don't commit them.
advanced_llm_apps/take-back-your-tv/agent.md:104:2. Find the faces in each photo on the computer, using the operating system's own tools.
advanced_llm_apps/take-back-your-tv/agent.md:112:   send coordinates to an online service.
advanced_llm_apps/take-back-your-tv/README.md:44:- Your photos stay on your computer. Faces are detected locally.
```

"사진이 컴퓨터를 떠나지 않는다"는 말은 두 가지로 읽어야 합니다. 첫째, 파일은 도구 이름을 대지 않고 "운영체제 자체 도구"라고만 하므로 얼굴 찾기가 정말 로컬인지는 에이전트가 고르는 도구에 달려 있습니다. 둘째, 문서가 다루지 않는 길이 있습니다(제 추정입니다). 에이전트가 시안을 만들거나 캡션을 쓰려고 사진을 직접 "보면", 그 이미지는 에이전트의 모델 제공자에게 가는 것이 보통입니다. TV 화면 캡처도 같습니다. 사진이 TV로 옮겨지는 것은 당연히 일어나는 일이고, 어떻게 옮기는지(어느 `adb` 명령인지)는 파일에 없습니다. 개인 사진이 걱정되면 에이전트에게 "사진 내용을 모델에게 보내지 않는 방식으로, 파일 속성과 로컬 도구로만"이라고 못 박아 두는 것이 안전하며, 이 요청이 지켜지는지는 에이전트의 설정과 도구에 달려 있습니다.

### Step 7. 다시 잠그고, 일하는 법을 읽는다

**목적.** 끝낼 때 TV를 시작 전 상태 가까이로 돌려놓는 절차와, 문서가 에이전트의 태도에 거는 마지막 요구를 읽습니다.

**읽기(소스로 확인).** 잠그기는 다섯 가지입니다(`advanced_llm_apps/take-back-your-tv/agent.md:130-136`). USB와 네트워크 디버깅을 끄고, 디버깅 승인을 취소하고, 사람이 TV를 재시작하고, 컴퓨터에서 포트 5555가 연결을 거절하는지 확인하고, 짧은 메모를 남깁니다. 메모에는 무엇을 껐는지, 앱 하나를 되살리는 법(Settings > Apps > See all apps > Show system apps > Enable), 전부 되돌리는 법이 들어갑니다. 누가 디버깅을 끄는지(에이전트가 하는지, 사람이 하는지)는 문장이 정하지 않습니다. 그림에서는 에이전트가 안내하는 것으로 그렸지만 이것은 추정입니다. "일하는 법"(`agent.md:138-146`)은 시안 먼저(취향은 그들의 것), 컴파일됐다는 것으로는 안 되고 TV에서 확인, 빨리 확인(사진 전체를 한 번에 보는 검사가 한 시간 돌려 보는 것보다 낫다), 한 번에 하나(밀어 넣고, 보고, 넘어간다), 스트리밍 중에는 스크린샷이 비어 있으니 보고 있는 사람에게 홈을 누르지 않기, 확인하지 않은 것을 말하기입니다. 마지막 줄이 이 문서의 정직함 기준과 같습니다.

**할 일.** 잠그기에 관한 줄을 찾습니다.

```bash
rg -n '5555|debugging|revoke|restart' "$APP/agent.md"
```

![Step 7까지의 구성](diagrams/step7.svg)

**확인.** 출력은 다음과 같습니다(직접 확인).

```text
48:times; it's labelled "Android TV OS build" on Google TV and "Build" on older sets) and then USB debugging
49:or Network debugging. Find the TV on the network, connect with `adb connect <tv ip>:5555`, and
132:- Turn off USB and Network debugging, and revoke the debugging authorizations.
133:- Have them restart the TV.
134:- From the computer, check that port 5555 refuses the connection.
```

48-49행에서 켠 것을 132-134행에서 끕니다. 열고 닫는 줄이 한 쌍으로 있는지 보는 것이 이 확인의 요점입니다. 원본 README는 이 앱이 **TCL Google TV(안드로이드 11) 한 대에서만** 만들고 시험됐다고 밝히고(`advanced_llm_apps/take-back-your-tv/README.md:45-46`), 메뉴와 패키지 이름은 제조사마다 다르니 `agent.md`를 먼저 읽고 방에 있으라고 합니다. 이 문서도 같은 입장입니다. 실제 TV에서 이 지시서가 어떻게 돌지는 보지 못했고, 모르는 만큼은 모른다고 적었습니다.

## 요청 한 건이 흐르는 과정

![요청 시퀀스](diagrams/sequence.svg)

독자의 한마디("agent.md를 읽고 내 TV에 해 줘")가 시작입니다. 에이전트는 지시서를 읽고 먼저 묻습니다. 독자는 답하고, 리모컨으로 TV의 디버깅을 켜고 승인 창을 허용합니다. 에이전트가 `adb connect`를 하고, 백업을 컴퓨터에 쓰고, 배치마다 끕니다. 홈 화면은 시안을 독자에게 보여 주고 고르게 한 뒤에 런처를 설치합니다. 사진을 자르고 TV에 반영해 화면 보호기를 확인합니다. 끝에서 에이전트는 디버깅을 끄게 안내하고 5555가 거절되는지 보고 메모를 남깁니다. 그림은 `agent.md`를 읽고 그린 것이며 실제 실행을 기록한 것이 아닙니다. 지시서가 방법을 적지 않은 줄(사진 반영, 화면 캡처)은 에이전트가 정하는 것이라 명령 이름을 쓰지 않았습니다.

## 실행 체크리스트

- [ ] 저장소를 클론했고 `rg`와 `wc`가 돈다.
- [ ] `agent.md`가 146줄이고 코드 펜스가 0개인 것을 확인했다.
- [ ] 문서 안의 셸 명령 다섯 개를 줄 번호로 찾았다.
- [ ] 안전 규칙 여섯과, 끄기만 한다는 규칙이 `pm enable`로만 뒷받침되는 것을 읽었다.
- [ ] 디버깅이 켜지는 줄(48-49)과 꺼지는 줄(132-134)을 한 쌍으로 확인했다.
- [ ] 준비물에 빌드 도구가 없다는 `0건`을 확인했다.
- [ ] (진짜로 쓸 때만) 에이전트에게 멈출 때도 7절을 하게 하고, 사진 내용을 모델에게 보내지 않게 못 박기로 했다.

## 문제 해결

이 문서의 명령은 읽기뿐이라 막힐 곳이 적습니다. 아래 표는 이 문서의 명령과, 지시서를 진짜로 쓸 때 문서에서 읽히는 위험을 함께 담았습니다.

| 증상 | 원인 | 해결 |
|---|---|---|
| `rg`가 아무것도 안 찍음 | 패턴이 맞지 않음. 특히 grep 식 `\|`는 `rg`에서 글자 `|`를 찾아 0건이 됨 | `rg`에서는 `|`가 "또는"이다. 백슬래시를 붙이지 않는다 |
| 코드 펜스 개수가 `0`이 아니라 아무것도 안 나옴 | `rg -c`는 0건이면 출력 없이 종료 코드 1로 끝남 | `|| echo`를 붙인 이 문서의 꼴을 쓴다 |
| 디렉터리를 검색했더니 경로가 `\`로 나옴 | Windows의 `rg`는 폴더 검색 때 `\`로 찍음 | 이 문서처럼 파일 경로를 직접 준다 |
| (진짜 사용) 에이전트가 중간에 멈췄는데 TV는 디버깅이 켜져 있음 | `agent.md`는 멈춘 뒤 7절로 가라고 하지 않음(`advanced_llm_apps/take-back-your-tv/agent.md:33`) | TV 설정에서 직접 끄고 승인을 취소한다. 5555가 거절되는지는 컴퓨터에서 본다 |
| (진짜 사용) 구글 TV가 Wi-Fi에서 떨어져 ADB가 끊김 | 설정 마법사를 끈 것이 저장된 네트워크에 영향(`agent.md:76-78`) | TV 설정 메뉴에서 앱을 다시 켜는 길로 간다. 원본의 예방책은 먼저 네트워크를 지우고 다시 붙는 것 |
| (진짜 사용) 끈 앱을 되살리고 싶은데 ADB가 없음 | `pm enable`은 ADB가 필요 | Settings > Apps > See all apps > Show system apps > Enable(`agent.md:136`) |
| (진짜 사용) 삼성·LG·로쿠·파이어 TV | 소프트웨어가 달라 이 지시서가 맞지 않음(`advanced_llm_apps/take-back-your-tv/agent.md:10-12`) | 쓰지 않는다 |

## 더 해보기

- `agent.md`의 일곱 절을 그대로 두고, 읽기 쉬운 체크리스트 한 장을 직접 만들어 보세요. 절마다 "끝났다고 말하려면 TV에서 무엇을 봐야 하는가"를 한 줄씩 적습니다. 파일에서 그 기준이 없는 절이 어디인지 보입니다.
- Step 3과 Step 4의 틈(멈출 때의 7절, 목록 파일의 위치, 설정 백업의 복원)을 메우는 짧은 "추가 규칙" 문단을 영어로 써 보세요. 원본 파일을 고치지 말고 에이전트에게 주는 두 번째 파일로 두고, 원본이 이미 말한 것과 겹치지 않게 합니다.
- 두 번째 읽기 연습으로, 사진 내용이 모델에 가지 않게 하려면 Step 6의 여섯 걸음 가운데 어느 걸음이 에이전트의 "보기"를 필요로 하는지 표시해 보세요(캡션, 시안, 크롭 확인, 화면 캡처). 어느 것이 순수 로컬 계산으로 되는지는 에이전트와 도구에 달렸으니, 에이전트에게 먼저 물어봅니다.

## 다음 날 예고

[Day 170 · 🧾 Notary](../day170-notary/README.md) — 볼륨 20으로 넘어가 코딩 에이전트용 스킬 하나를 다룹니다. 오늘과 달리 표준 라이브러리만 쓰는 파이썬 스크립트가 있는 스킬이라, 격리한 작은 작업 폴더에서 실제로 돌려 봅니다.
