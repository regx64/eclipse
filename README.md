# Eclipse

일식이 거짓이었던 밤, 달이 붉어진 세계의 가장 밑바닥으로 딸을 찾아 내려가는 아버지의 이야기. 2D 메트로배니아, Godot 4.7.2.

## 해 보기

- 편집기: `game/project.godot`을 연다. 처음 한 번은 그림을 불러오느라 시간이 걸린다.
- 빌드: `tools/export.sh`. `build/`에 윈도우, 리눅스, 웹판이 나온다. 내보내기 틀 4.7.2가 있어야 한다.
- 웹판은 파일을 바로 열면 안 돌아간다. `build/web`에서 `python3 -m http.server 8000`을 켜고 `http://localhost:8000`으로 들어간다.

| 동작 | 키보드 | 패드 |
| --- | --- | --- |
| 걷기, 오르내리기 | 방향키 / WASD | 왼쪽 막대 |
| 뛰기 | 스페이스 / Z | A |
| 휘두르기, 찌르기 | X, C | X, Y |
| 회피(다리를 얻으면 돌진) | Shift | RB |
| 말 걸기, 읽기 | E / Enter | B |
| 지도, 멈춤 | Tab, Esc | Back, Start |

메뉴와 대화는 마우스로 눌러도 된다. 휴대폰에서는 가로로 돌리면 화면 단추가 나온다.

## 폴더

- `design/` 기획자의 지도, `검토할 것.md`(기획자가 고르거나 고칠 것)
- `game/src/` 게임 코드, `game/data/` 방·대사·글, `game/tests/` 자동 시험
- `game/audio/MUSIC_RIGHTS.md` 곡마다 적은 권리 기록
- `tools/` 방, 그림, 소리를 만드는 스크립트. 그림과 효과음은 모두 여기서 만들어졌다.

## 자동 시험

`tools/run_test.sh 이름 초 - "--fixed-fps 60" 옵션…`

| 이름 | 보는 것 |
| --- | --- |
| `moves` | 뛰는 높이와 거리가 방을 만들 때 가정한 값보다 큰지 |
| `rooms --part=0/4` | 151개 방의 모든 문으로 들어가 끼거나 튕기지 않는지 (`--asc`는 올라가는 길) |
| `story --order=…` | 처음부터 결말까지 이어지는지, 기획서의 대사가 빠짐없이 나오는지 |
| `save` | 저장, 죽음, 동전 되찾기 |
| `bot --boss=…` | 단순한 봇이 보스를 몇 초에 이기고 몇 번 맞는지 |
| `chase` | 추격전을 끝까지 달릴 수 있는지 |
| `begin` | 첫 화면에서 키보드로 시작해 실제로 움직여지는지 |
| `feel` | 조작감을 숫자로 잰다(출발·정지, 점프 높이, 공격과 회피 중 입력이 막히는 시간, 화면이 뒤처지는 거리) |
| `mash --how=0..5` | 오프닝을 여러 방식으로 마구 눌러 넘겨도 바로 움직여지는지 |
| `mouse` | 마우스와 손가락만으로 메뉴, 대화, 화면 단추가 되는지 |
| `film`, `play`, `shot` | 장면과 화면 찍기 (세 번째 자리에 `shot`) |

방이 막히지 않는지는 `tools/build_world.py`가 방을 만들 때 능력별로 확인한다.

## 공개 웹판 (Vercel)

누구나 <https://eclipse-testers.vercel.app> 에서 할 수 있다.

Vercel 프로젝트 `eclipse-testers`가 `tools/vercel_build.sh`로 이 저장소를 받아 웹판을 만든다. 저장소에 올린다고 자동으로 바뀌지는 않으니, 고친 뒤에는 Vercel에서 다시 배포(Redeploy)한다.

다시 닫으려면 접근 보호(Vercel Authentication)를 **All Deployments**로 바꾼다.
