# Turtlebot_control 🕹️

아케이드 자동차 게임 형식으로 터틀봇3 버거(TurtleBot3 Burger)를 원격 조종할 수 있는 ROS 2 Humble 기반의 키보드 제어 프로그램입니다.

---

## 💡 주요 기능 및 특징

1. **자동 중립 조향 (Auto Centering Steering)**
   - 기존의 터틀봇 텔레옵 노드는 속도가 계속 누적되지만, 이 컨트롤러는 좌/우 회전 키(`A`/`D` 또는 방향키)에서 손을 떼는 즉시 각속도가 `0`으로 돌아가 핸들이 정렬되는 효과를 냅니다.
2. **자동 선속도 감속 (Auto Deceleration)**
   - 전/후진 키(`W`/`S` 또는 방향키)를 떼면 바퀴 선속도가 즉시 `0`으로 감소하여 로봇이 정지합니다.
3. **비상 제동 (Emergency Brake)**
   - `스페이스바(Space)`를 누르면 모든 명령 속도를 즉각 `0`으로 만들고 안전 상태(`EMERGENCY STOP`)로 차단합니다. 다른 주행 키를 새로 입력하면 차단이 자동으로 풀립니다.
4. **대시보드 모니터링 GUI 제공**
   - `tkinter` 기반의 다크 테마 GUI 윈도우가 실행되어 실시간 선속도/각속도 바 게이지, 스페이스바 상태, 스티어링 방향 등을 모니터링할 수 있습니다.
5. **동시 입력 최적화 (Multi-Key Handling)**
   - `KeyPress`/`KeyRelease` 이벤트를 비동기 세트로 관리하여 전진과 좌우 회전을 동시에 조작하는 동안 키를 하나씩 떼어도 부드럽게 주행 명령이 유지됩니다.

---

## ⚙️ 사전 요구사항

본 제어 프로그램은 아래 환경에서 작동합니다:

- **원격 PC OS**: Ubuntu 22.04 LTS (WSL2 지원)
- **ROS 2**: ROS 2 Humble Hawksbill (Desktop 설치 권장)
- **Python 의존성**: `python3-tk` (GUI 랜더링용)
  - Ubuntu에서 설치: `sudo apt install -y python3-tk`

---

## 🚀 사용 방법

### 1단계. 로봇 구동 (라즈베리 파이 SBC 측)
먼저 실물 터틀봇 또는 시뮬레이션 환경이 켜져 있어야 합니다. 터틀봇 내부 SSH 터미널에서 다음 명령을 실행합니다:
```bash
ros2 launch turtlebot3_bringup robot.launch.py
```

### 2단계. 컨트롤러 실행 (원격 PC 측)
원격 PC 터미널에서 본 저장소를 클론한 뒤 파이썬 스크립트를 직접 실행합니다:
```bash
# ROS 2 환경 로드
source /opt/ros/humble/setup.bash

# 컨트롤러 구동
python3 teleop_car.py
```

> ⚠️ **중요**: 스크립트 실행 후 팝업되는 **"TurtleBot3 Arcade Controller" GUI 창을 마우스로 클릭하여 활성화(Focus)** 해둔 상태에서 키보드를 누르셔야 제어 명령이 발행됩니다.

---

## ⌨️ 단축키 안내

| 키 조작 | 동작 기능 |
| :--- | :--- |
| **W** / **Up Arrow** | 전진 (Linear Forward) |
| **S** / **Down Arrow** | 후진 (Linear Backward) |
| **A** / **Left Arrow** | 좌회전 (Steer Left) |
| **D** / **Right Arrow** | 우회전 (Steer Right) |
| **Spacebar** | **비상 제동 (Emergency Brake)** |
| **Q** / **Z** | 최대 선속도 한계치 (Linear Limit) 증가 / 감소 |
| **E** / **C** | 최대 각속도 한계치 (Angular Limit) 증가 / 감소 |

---

## 🛠️ 개발 정보
- **ROS 2 버전**: ROS 2 Humble
- **발행 토픽**: `/cmd_vel` (`geometry_msgs/msg/Twist`)
- **주기**: 10Hz (0.1초마다 퍼블리시)
