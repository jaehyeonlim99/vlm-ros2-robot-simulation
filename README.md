# ROS2 기반 VLM 로봇 시뮬레이션

ROS2 TurtleBot3 시뮬레이션 환경에서 카메라, LiDAR, YOLO 객체 탐지, BLIP 기반 VLM 질의응답을 연결해 로봇이 주변 환경을 인식하고 이동 계획을 수행할 수 있는 구조를 실험한 프로젝트입니다.

> 본 저장소는 교육/캡스톤 프로젝트 결과물을 포트폴리오용으로 정리한 버전입니다. 원본 백업 폴더의 `build`, `install`, `log`, 캐시 파일, 개인 환경 파일, 모델 weight는 제외했습니다.

## 프로젝트 개요

- 주제: 로봇 시뮬레이션 지능 시스템 개발
- 핵심 목표: 시각/언어 모델과 영상 기반 객체 인식을 ROS2 로봇 시뮬레이션에 연결
- 개발 환경: ROS2 Humble, Gazebo, RViz2, TurtleBot3, Python
- AI/Vision: YOLOv8, BLIP, BLIP-VQA, PyTorch, OpenCV
- 주요 기능: 객체 탐지, VLM 질의응답, 카메라/LiDAR 토픽 처리, TurtleBot3 센서 URDF 구성, Nav2 기반 이동 설정

## 주요 결과

![프로젝트 개요](assets/report_pages/page_004.png)

보고서 기준으로 CLIP/BLIP/YOLO 등 비전 AI 모델과 ROS2 시뮬레이션을 결합해 객체 인식 및 경로 생성 가능성을 검증했습니다.

![핵심 구현](assets/report_pages/page_009.png)

![시연 화면](assets/report_pages/page_014.png)

## 시스템 구성

![시스템 아키텍처](assets/report_pages/page_012.png)

코드에서 확인되는 주요 구성은 다음과 같습니다.

- `src/my_robot/scripts/yolo_detection_node.py`
  - `/camera_left/image_raw` 토픽 구독
  - YOLOv8 객체 탐지 수행
  - 탐지 객체 class와 중심 좌표를 ROS topic으로 publish

- `src/my_robot/scripts/blip_yolo_integrated.py`
  - 카메라 프레임을 기반으로 YOLO 탐지와 BLIP caption/VQA를 함께 수행
  - 탐지 결과와 자연어 응답을 OpenCV 화면에 시각화

- `src/my_robot/scripts/blip_hybrid_node.py`
  - BLIP-VQA와 YOLOv8을 결합한 질의응답형 객체 인식 노드
  - 사용자 질문과 탐지 class를 단순 매칭하여 결과 확인

- `src/my_robot/my_robot/sensor_fusion_node.py`
  - Front/Back 카메라 이미지와 LiDAR PointCloud2 토픽 수신
  - 센서 토픽 연동 확인용 노드

- `src/my_robot/launch`
  - Gazebo, Robot State Publisher, Navigation 관련 launch 파일
  - TurtleBot3 URDF spawn 및 Nav2 구성 실행

- `src/my_robot/config/nav2_params.yaml`
  - Nav2 controller, planner, behavior, BT navigator 설정

- `src/my_robot/urdf/turtlebot3_with_sensors.urdf`
  - TurtleBot3 Waffle 기반 센서 구성
  - 2D LiDAR, depth camera, left/right camera 등 시뮬레이션 센서 정의

## 담당 역할

- ROS2 기반 로봇 시뮬레이션 패키지 구성
- TurtleBot3 센서 URDF 및 Gazebo launch 구성
- 카메라/LiDAR 토픽 수신 구조 확인
- YOLOv8 기반 객체 탐지 노드 구현
- BLIP 기반 VLM 질의응답 노드와 YOLO 탐지 결과 연동
- Nav2 설정 및 waypoint 기반 이동 시연 환경 구성

## 디렉터리 구조

```text
.
├── assets/
│   └── report_pages/        # README 및 포트폴리오용 보고서 이미지
└── src/
    └── my_robot/
        ├── config/          # SLAM/Nav2 설정
        ├── launch/          # Gazebo, RViz, Navigation launch
        ├── maps/            # SLAM map
        ├── my_robot/        # ROS2 Python package
        ├── scripts/         # YOLO/BLIP/VLM 관련 실행 노드
        ├── test/
        └── urdf/            # TurtleBot3 센서 URDF
```

## 실행 참고

이 프로젝트는 ROS2 Humble 환경을 전제로 합니다.

```bash
cd <ros2_workspace>
colcon build
source install/setup.bash
ros2 launch my_robot gazebo_with_robot.launch.py
```

Navigation 실행 예시는 다음과 같습니다.

```bash
ros2 launch my_robot navigation2.launch.py
```

YOLO/BLIP 관련 스크립트는 PyTorch, Transformers, Ultralytics, OpenCV, cv_bridge 환경이 필요합니다.

```bash
python3 src/my_robot/scripts/yolo_detection_node.py
python3 src/my_robot/scripts/blip_yolo_integrated.py
```

## 모델 파일 안내

`yolov8n.pt`는 원본 백업에는 존재하지만, 공개용 저장소에서는 제외했습니다.

필요한 경우 Ultralytics YOLOv8 기본 모델을 별도로 내려받아 실행 경로에 배치해야 합니다.

```bash
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

## 원격 저장소와 비교

비교 대상:

- `HYOSUN123/jbnu_ros2/src/my_robot`

확인 결과, 현재 로컬 `my_robot_lim` 폴더가 원격 저장소보다 더 최신/완전한 버전으로 판단됩니다.

- 원격 마지막 커밋: `f22c2ce` / 2025-11-04 / `Add ROS2 my_robot_hyo navigation package`
- 로컬에는 이후 커밋과 추가 파일이 존재
- 로컬에만 있는 주요 파일:
  - `CMakeLists.txt`
  - `launch/navigation2.launch.py`
  - `config/nav2_params.yaml`의 변경 버전
  - `urdf/turtlebot3_with_sensors.urdf`의 변경 버전

## 공개 범위

이 저장소에는 다음 항목을 포함하지 않았습니다.

- 원본 Linux 홈 디렉터리 백업 파일
- colcon `build`, `install`, `log`
- Gazebo/RViz 개인 캐시
- 대용량 또는 자동 다운로드 가능한 모델 weight
- 팀원 개인정보가 포함될 수 있는 원본 발표 PDF
