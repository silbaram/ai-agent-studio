---
name: studio-data
description: "Shared tooling for the game-design skills: one entry script (studio.py) and one Python package that validate concept records, items, permanent upgrades, enemies, combat calculations, in-run growth builds, stat budgets, enhancement and crafting, currency flow, level encounters, and playtest records, draft items and enemies from budget curves, simulate roguelike meta-progression, check numeric provenance tags in design docs, serve a read-only browser viewer that shows all of a project's design data with validation results, and install a read-only judge agent and data-check hooks for Claude Code. Use when viewing, checking, or simulating game design data, when setting up Claude Code hooks for a game project, or when another skill in this repository tells you to run a check."
license: MIT
---

# 게임 설계 데이터 공용 도구

다른 스킬([concept-exploration](../concept-exploration/SKILL.md), [progression-economy](../progression-economy/SKILL.md), [numeric-provenance](../numeric-provenance/SKILL.md), [combat-balance](../combat-balance/SKILL.md), [run-growth](../run-growth/SKILL.md), [stat-budget](../stat-budget/SKILL.md), [crafting-balance](../crafting-balance/SKILL.md), [economy-flow](../economy-flow/SKILL.md), [level-design](../level-design/SKILL.md), [playtest-verdict](../playtest-verdict/SKILL.md))은 절차만 담고, 실행하는 도구는 모두 이 스킬에 있다. 이 스킬을 다른 스킬과 같은 부모 폴더에 함께 설치한다.

설계 스킬들의 보고가 함께 따르는 모양(첫 줄의 지금 위치, 가설 카드, 정할 것)은 [references/telling-the-user.md](references/telling-the-user.md)에, 게임 수치 데이터의 공통 규칙(단일 원본, 공통 필드, 엔진 연결, 같은 사실의 원본)은 [references/data-rules.md](references/data-rules.md)에 있다.

## 실행

실행 파일은 `scripts/studio.py` 하나다. Python 3.9 이상, 추가 설치는 필요 없다. **게임 프로젝트 폴더에서** 설치 위치의 경로로 실행한다.

| 설치 | 실행 파일 경로 (게임 프로젝트 기준) |
|---|---|
| Claude Code | `.claude/skills/studio-data/scripts/studio.py` |
| Codex | `.agents/skills/studio-data/scripts/studio.py` |
| 이 저장소에서 직접 | `skills/studio-data/scripts/studio.py` |

- 어느 경우든 이 SKILL.md가 있는 폴더의 `scripts/studio.py`다. 다른 스킬 문서 기준으로는 `../studio-data/scripts/studio.py`.
- 모든 스킬 문서의 명령은 Claude Code 설치 기준(`.claude/skills/…`)으로 적는다. Codex는 `.agents/skills/…`로 바꾼다.
- Python 명령은 `python3`로 적는다. Windows PowerShell에서는 `py`를 쓴다. `python`만 있는 환경이면 `python`.
- 확인 범위: Claude Code와 Codex(codex-cli 0.171.0)를 WSL(Linux)에서 실제 세션으로 확인했다. Claude Code와 Codex 모두 스킬 이름 없이 게임을 만들고 싶다는 말만 듣고 컨셉 탐색을 골랐다. Codex는 명령을 `.agents/skills/…`로 바꿔 실행했다. 기본 읽기 전용 샌드박스에서도 파일을 쓰지 않는 명령(`check`, `provenance`, `hypothesis`)이 돈다. Windows의 Claude Code(2.1.330)는 실제 게임 세션에서 `py` 훅과 판정 에이전트가 도는 것을 봤다. 출력을 늘 UTF-8로 쓰게 고친 뒤는 아직 확인하지 않았다.

| 명령 | 하는 일 |
|---|---|
| `python3 .claude/skills/studio-data/scripts/studio.py view .` | 프로젝트의 설계 데이터를 브라우저에서 본다 (읽기 전용, 자동 갱신) |
| `python3 .claude/skills/studio-data/scripts/studio.py check .` | 컨셉·시스템 설계·아이템·영구 강화·적·전투 계산·판 안 성장·스탯 예산·강화·합성·재화 흐름·레벨 구성·플레이 기록을 한 번에 검사한다 |
| `python3 .claude/skills/studio-data/scripts/studio.py simulate data/meta.json` | 메타 성장을 시뮬레이션한다(추상 모델, 또는 `"model": "combat"`이면 전투 계산 데이터로) |
| `python3 .claude/skills/studio-data/scripts/studio.py calibrate data/meta_combat.json` | 플레이 기록의 단계 기록으로 가정값을 비교하고 생존 곡선 값을 제안한다. 파일을 고치지 않는다([calibration](../playtest-verdict/references/calibration.md)) |
| `python3 .claude/skills/studio-data/scripts/studio.py runlog runs.csv` | 판별 로그(CSV)를 세션의 단계 기록으로 모아 출력한다. 시험 조건별로 나누려면 `--group-by <열>`. 파일에 쓰지 않는다 |
| `python3 .claude/skills/studio-data/scripts/studio.py hypothesis <컨셉>.<가설>` | 가설 하나의 판정 자료(기준, 기준 이력, 판정, 근거 세션의 그 가설 관찰값·메모)만 모아 출력한다. 쓰임은 [playtest-verdict](../playtest-verdict/SKILL.md). 파일에 쓰지 않는다 |
| `python3 .claude/skills/studio-data/scripts/studio.py provenance design/` | 기획 문서(md)의 수치 출처 태그를 검사한다 |
| `python3 .claude/skills/studio-data/scripts/studio.py draft . --archetype <원형> --at <기준 값>` | 스탯 예산의 곡선과 원형으로 아이템·적 초안을 JSON으로 출력한다 (파일에 쓰지 않음) |
| `python3 .claude/skills/studio-data/scripts/studio.py scope` | OpenSpec 변경을 브리프와 시스템 설계에 대어 범위 이탈을 찾는다. 절차는 [scope-guard](../scope-guard/SKILL.md) |
| `python3 .claude/skills/studio-data/scripts/studio.py setup claude .` | 판정 에이전트와 훅을 게임 프로젝트에 설치한다 (Claude Code, [아래](#claude-code-연결)) |

옵션은 `studio.py <명령> --help`로 본다. 종료 코드는 0 통과, 1 오류(또는 `--strict` 경고, `--fail-on-assumed` 가정), 2 사용법 오류(경로 없음, 읽을 수 없는 파일, `check`할 데이터 없음, `provenance`할 md 없음, `calibrate`로 비교할 기록 없음, 설정 오류)다. `check --fail-on-assumed`는 출처가 가정이거나 비어 있거나, `simulate`가 거부할 형식이거나, 읽을 수 없는 시뮬레이터 설정도 실패시킨다.

- **미확인은 통과가 아니다.** `check`에서 함께 검사할 데이터가 없어 확인하지 못한 참조가 남으면 최종 줄이 `INCOMPLETE`다(종료 코드 0, `--strict`나 `--fail-on-assumed`를 붙이면 1). 계산 파일(전투 계산·판 안 성장·재화 흐름·레벨 구성)에 오류 없이 계산한 것이 하나도 없을 때(빈 배열, 모두 삭제)도, 강화·합성의 가치 비교를 스탯 예산이 없어 하지 못했을 때도 같다. `provenance`에 md 파일이 하나도 없으면 종료 코드 2다.
- **확인한 경고.** 의도를 확인한 경고는 그 항목의 `acknowledged`에 `{경고 코드: 이유}`로 적는다. 이유는 확인을 정한 사람의 말이다. 사용자가 그 값을 정했거나 경고 처리를 맡겼으면 확인으로 본다. 사용자가 정했으면 이유 끝에 `[결정: 사용자 날짜]`를 붙이고, 확인할지만 답했으면 까닭을 묻거나 초안을 보이고 확인받는다. 물을 때 덧붙인 설명을 사용자의 까닭으로 옮기지 않는다. 경고 수와 `--strict`에서 빠지고 "확인한 경고"로 이유와 함께 따로 보인다. 오류는 확인으로 끌 수 없다. 한 항목에 대상이 여럿인 경고(전투 단계의 적별 행)는 `{경고 코드: {대상 id: 이유}}`로 그 대상만 확인한다. 문자열 이유는 그 항목의 그 코드 경고를 모두 덮어 나중에 생기는 경고도 숨긴다. 값이 있는 경고(확인한 경고 줄에 값이 보이는 것: 구간의 부담, 예산 비율, 목표 이탈 값 등)는 이유 끝에 `(확인 값 N)`을 붙인다. 값이 그보다 나빠지거나 확인할 때와 다른 쪽으로 벗어나면 확인이 풀려 경고로 돌아온다. 한 대상에 지표가 여럿이면 `(확인 값 처치 타수 4)`처럼 지표 이름을 붙인다. 값 없이 확인하면 참고 줄이 붙일 글을 알려 준다.
- `studio.py --version`: 설치본의 판을 출력한다. 도구 코드와 뷰어의 내용으로 낸 값이라 두 설치본의 값이 같으면 같은 판이다.
- `check --table`: 컨셉 비교표, 전투 계산표(단계 × 적), 빌드 비교표, 예산 비교표, 강화·합성 표, 재화 흐름 표, 조우 표를 마크다운으로 출력한다. `--table combat,growth`처럼 종류(`concepts`, `systems`, `combat`, `growth`, `budget`, `crafting`, `economy`, `levels`)를 쉼표로 고르면 표는 그것만 내고 검사 보고는 모두 나온다. 고른 종류의 데이터가 없으면 그렇다고 알린다. 검사할 경로는 `--table` 앞에 적는다. `--ids a,b,c`는 컨셉 비교표에 고른 후보만 그 순서로 보인다.
- `simulate --policy` / `--compare-policies`: 설정 파일을 고치지 않고 구매 정책을 바꾸거나 나란히 비교한다([meta-model](../progression-economy/references/meta-model.md#추상-모델)).

## 밸런스 공통 원칙

밸런스 스킬(progression-economy, combat-balance, run-growth, stat-budget, crafting-balance, economy-flow, level-design)이 함께 따른다.

- **재미와 난이도는 판정하지 않는다.** 결과는 입력 값이 맞다는 가정 아래의 계산이다. "난이도 적절", "재미있음"을 판정하지 않고 구조적 문제(역전, 끊긴 사슬, 목표 이탈, 불연속, 너무 이른 완료, 긴 정체, 도달 불가)를 찾는 데 쓴다.
- **숫자를 손으로 맞추지 않는다.** 원하는 결과가 나오거나 경고가 사라지게 숫자를 조정하지 않는다. 바꿨다면 무엇을 왜 바꿨는지와 바꾸기 전·후 결과(표)를 함께 남긴다.
- **한 번에 하나만 바꾸고 다시 돌린다.** 같은 seed·시행 수로 비교한다. 여러 값을 한꺼번에 바꾸면 어느 변경이 효과를 냈는지 알 수 없다.
- **확인은 사용자가 한다.** 사용자가 확인하지 않은 경고를 혼자 `acknowledged`로 돌리지 않는다. 적는 꼴은 위의 '확인한 경고'.
- **프로젝트 폴더를 검사한다.** `check .`로 검사해야 파일 사이 참조를 확인한다. 위 '실행'대로 `INCOMPLETE`는 통과가 아니다. 무엇이 없으면 미확인인지는 각 형식 문서의 검사 내용에 있다.

## 프로젝트 배치

```
<게임 프로젝트>/
├─ design/
│  ├─ concepts.json   컨셉 후보와 선택한 컨셉의 브리프
│  └─ systems.json    시스템의 규칙과 의존, 브리프와의 연결
└─ data/
   ├─ items.json      아이템, 드랍 테이블
   ├─ upgrades.json   영구 강화
   ├─ enemies.json    적
   ├─ combat.json     전투 계산: 스탯 역할, 방어 공식, 목표 범위, 단계별 기준 장비
   ├─ growth.json     판 안 성장: 단계별 레벨, 레벨업 선택지, 빌드
   ├─ budget.json     스탯 예산: 원가, 곡선, 배수, 원형
   ├─ crafting.json   강화 단계와 합성(레시피·무작위 합성·분해)
   ├─ economy.json    재화 흐름: 재화, 단계별 수입, 구매 계획
   ├─ levels.json     레벨 구성: 위협도 예산, 페이싱 기준, 레벨별 조우
   ├─ playtests.json  플레이 기록과 가설 판정
   └─ meta.json       시뮬레이터 설정 (upgrades.json을 가리킴)
```

`view`와 `check`에 폴더를 주면 그 폴더와 바로 아래 `design/`, `data/`에서 데이터 파일을 찾는다. 종류는 JSON 최상위 키(`concepts` / `systems` / `items` / `upgrades` / `enemies` / `combat` / `growth` / `budget` / `crafting` / `economy` / `levels`나 `threat_budget` / `playtests`)로 판단한다. 키의 형식이 틀려도 그 종류로 보고 형식 오류를 보고한다(건너뛰지 않는다). 파일 이름이 `concepts.json`처럼 종류 이름인데 그 키가 없거나 깨져서 읽지 못하면 읽기 오류로 알린다. `levels.json`과 `systems.json`은 다르다. 게임이 자기 형식으로 쓰는 이름이라, 키가 없는 객체, 내용이 있는 최상위 배열, 두 키가 없고 주석이 있는 JSON은 건너뛰고 `check`, 뷰어, 그 파일을 고칠 때의 편집 훅이 알린다. 문법이 깨졌거나 내용이 없으면 읽기 오류다. 항목이 아직 없으면 `"concepts": []`처럼 빈 배열을 넣는다. 형식에 없는 키(모르는 키)는 시스템 설계·재화 흐름·레벨 구성·플레이 기록·시뮬레이터 설정에서는 오타일 수 있어 오류로 알리고, 아이템·영구 강화·적·전투 계산·판 안 성장·스탯 예산·강화·합성·컨셉에서는 검사하지 않고 그대로 둔다. 뒤쪽 종류에는 게임 고유 값(표시 글자, 행동 방식 등)을 함께 둬도 된다. `_`로 시작하는 키는 어느 종류에서나 메모다. 시뮬레이터 설정과 관계없는 JSON은 건너뛴다. 파일을 직접 줄 수도 있다. 파일 사이 참조(적의 드랍 테이블 → 아이템 등)는 함께 읽은 데이터로 확인한다. 종류마다 무엇을 함께 읽는지는 각 스킬의 형식 문서에 있다. 수치가 코드에만 있어 보이면 `check`가 참고 줄로 알린다([데이터 공통 규칙](references/data-rules.md#수치를-코드에서-데이터로-옮기기)).

예시 프로젝트: `assets/sample-project/` (실제 기획이 아니다).

## 뷰어

- **서버 모드(기본)**: `studio.py view <폴더>`. 화면이 1.5초마다 원본을 다시 읽고, 내용이 바뀌었을 때만 다시 검사한다. 한 파일의 형식 때문에 검사기가 처리하지 못해도 그 파일만 오류로 표시되고 나머지는 계속 보인다. 탭은 컨셉, 시스템 설계, 아이템, 영구 강화, 적, 전투 계산, 판 안 성장, 스탯 예산, 강화·합성, 재화 흐름, 레벨 구성, 플레이 기록이다. 탭마다 보이는 것은 각 스킬의 도구 표에 있다. 시스템 설계 탭은 만드는 순서로 시스템과 규칙을, 플레이 기록 탭은 가설별 판정과 세션을 보여 준다. 문서를 생성하지 않으므로 동기화할 것이 없다. 기본으로 127.0.0.1에서만 열린다. 터미널을 닫으면 뷰어도 꺼진다. 데이터 파일이 아직 없어도 열리며, 지켜보는 위치를 안내하고 파일이 생기면 자동으로 보여 준다.
- **파일 모드(보조)**: `assets/viewer.html`을 직접 열고 '불러오기'로 JSON을 고른다. 원본에 적힌 값만 보여 주며 검사·점수·확률 계산은 하지 않는다. 검사 규칙은 파이썬에만 있고 JavaScript로 복제하지 않는다.

## Claude Code 연결

```bash
python3 .claude/skills/studio-data/scripts/studio.py setup claude .
```

게임 프로젝트 폴더에서 한 번 실행한다. 스킬을 다시 설치(`npx skills add …`)한 뒤에도 다시 실행한다. 쓰는 파일은 게임 프로젝트 안의 둘뿐이다.

| 파일 | 내용 |
|---|---|
| `.claude/agents/studio-judge.md` | 읽기 전용 판정 에이전트. 원본은 `assets/claude/studio-judge.md` |
| `.claude/settings.json`의 `hooks` | 아래 훅들. 사용자의 다른 훅과 설정은 그대로 둔다 |

- **PostToolUse(Write·Edit)**: `design/`·`data/` 아래 파일을 고치면 데이터는 `check`, md는 `provenance`를 돌린다. 프로젝트 맨 위의 `continue.md`를 고치면 [노트 틀](references/continue-note.md)의 첫 줄 제목, 둘째 줄 틀 문장(`<스킬>` 자리는 60자까지), 크기 16000바이트를 본다. 오류는 에이전트에게 바로 보이고(종료 코드 2), 경고는 참고 정보로 붙는다. 편집을 되돌리지는 않는다. 한 세션(훅 입력의 `session_id`)의 두 번째 편집부터는 새 경고, 수치가 바뀐 경고, 풀린 경고만 적고 이미 보인 경고는 파일별 개수로 줄인다. 하위 에이전트는 따로 센다. 오류는 늘 모두 적는다. 지난 목록은 임시 폴더의 `studio-data-hook`(나만 읽는 권한)에 세션마다 남고 7일 지나면 지운다. 세션 id가 없거나 그 폴더에 쓰지 못하면 경고를 모두 적는다.
- **SessionStart(시작·압축·지움·이어 열기)**: 같은 실수가 두 번째면 [배운 것 한 줄](references/lessons.md)을 따르라고 한 줄 알린다. `design/`·`data/`가 있으면 `check`와 설계 문서 `provenance`의 확인하지 않은 오류·경고 수를 붙여 [남은 경고](references/telling-the-user.md#남은-경고)로 알리게 한다. 오류가 없고 지난번 알리게 한 수보다 늘지 않았으면 다시 알리라고 하지 않는다. 압축·지움·이어 열기 뒤에는 앞서 보인 경고가 맥락에서 빠졌을 수 있어 그 세션의 지난 목록을 지운다. 다음 편집에 경고를 모두 적는다.
- **PreToolUse**: 판정 에이전트(`studio-judge`)가 파일을 쓰거나(Write·Edit·MultiEdit·NotebookEdit) `studio.py check`·`provenance`·`hypothesis` 밖의 명령을 실행하면 막는다. `--out`(파일 쓰기)과 셸 연결(`;`, `&&`, `|`, `>`, `$` 등)도 막는다. 다른 에이전트에는 관여하지 않는다.
- **PreToolUse(범위)**: OpenSpec과 시스템 설계가 다 있는 프로젝트에서 `scope`에 오류가 있으면 게임을 만드는 파일의 편집, 메인 스펙 편집, `openspec archive`를 막는다. 범위를 넓히는 설계 편집은 사용자에게 묻는다. 자세한 내용은 [scope-guard](../scope-guard/SKILL.md).

다시 실행하면 이 도구가 넣은 훅만 바꾼다. `settings.json`이 JSON이 아니거나, `studio-judge.md`가 이미 있는데 setup이 만든 파일이 아니면 아무것도 바꾸지 않고 종료 코드 2로 끝난다. 훅이 쓸 파이썬은 `--python`으로 바꾼다(기본: Windows `py`, 그 밖 `python3`).

확인 범위: Claude Code 2.1.316, WSL(Linux)에서 실제 세션으로 확인했다. 판정 에이전트의 `check`는 통과하고 셸 리다이렉트 쓰기는 막혔으며, 메인 에이전트의 데이터 오류 편집은 오류로 되돌아왔고 메인 에이전트는 막히지 않았다. 편집 훅의 경고 줄이기는 실제 세션에서 `session_id`가 넘어오고 이어 열면 지워지는 것을 확인했다(하위 에이전트 편집과 대화 압축 뒤는 보지 못했다). SessionStart의 배운 것 시작 알림도 실제 세션에서 확인했다. Windows(Claude Code, 훅 명령 `py`)는 실제 프로젝트 세션에서 시작 알림과 판정 에이전트 쓰기 차단이 도는 것을 보았고, 정식 현장 시험은 하지 않았다. Claude Code가 그 값을 넘기지 않으면 경고를 모두 적는다. Codex에는 같은 장치가 없다.

범위 훅의 확인 범위는 [scope-guard의 한계](../scope-guard/SKILL.md#한계)에 있다.

## 코드 구조

모든 파이썬 코드는 `scripts/studio_data/` 패키지에 있다.

| 모듈 | 역할 |
|---|---|
| `common` | 읽기, 종류 판별, 공통 필드(id·상태·출처) 검사 |
| `datasets` | 파일 찾기(각 파일은 한 번만 읽음) → 종류별 검사, 파일 간 참조 확인, 검사기 예외를 파일 단위로 격리 |
| `concepts`, `systems`, `items`, `upgrades`, `enemies`, `combat`, `growth`, `budget`, `crafting`, `economy`, `levels`, `playtests` | 종류별 검사 규칙 (`growth`는 빌드 시뮬레이션과 비교, `combat`은 전투 계산과 스탯 원가 제안, `budget`은 예산 비교와 초안, `crafting`은 강화 기대 비용과 합성 가치, `economy`는 수입과 구매 시점도 한다) |
| `meta_sim` | 메타 성장 시뮬레이터 |
| `provenance` | md 수치 출처 태그 검사 |
| `viewer` | 뷰어 서버 (내용이 바뀔 때만 다시 검사) |
| `scope` | OpenSpec 변경의 범위 검사. OpenSpec의 폴더 구조를 아는 유일한 곳 |
| `claude` | Claude Code 연결: `setup`과 `hook` 처리기 |
| `cli` | `studio.py`의 하위 명령 |

새 데이터 종류를 추가할 때는 `common.DATASET_KINDS`, `datasets.VALIDATORS`, `assets/viewer.html`의 `KINDS`에 함께 등록한다.
