# ROS2 기반 VLM 자율 순찰 로봇 시뮬레이션

ROS2 TurtleBot3 시뮬레이션 환경에서 SLAM, Navigation2, LiDAR/RGB 센서, YOLO 객체 탐지, BLIP 기반 VLM 질의응답을 연결해 자율 순찰 로봇 구조를 실험한 프로젝트입니다.

> 본 저장소는 교육/캡스톤 프로젝트 결과물을 포트폴리오용으로 정리한 버전입니다. 원본 백업의 `build`, `install`, `log`, 캐시 파일, 개인 환경 파일, 모델 weight는 제외했습니다.

## 프로젝트 개요

- 주제: 고인돌 유적지 자율 순찰 로봇 시뮬레이션
- 목표: 정해진 waypoint를 따라 순찰하고, 카메라/LiDAR/VLM 정보를 활용해 주변 환경을 인식하는 로봇 시스템 구성
- 환경: Ubuntu 22.04, ROS2 Humble, Gazebo Classic, RViz2
- 로봇: TurtleBot3 Waffle 기반 커스텀 URDF
- 주행/지도: SLAM Toolbox, Navigation2, waypoint 기반 순찰
- AI/Vision: YOLOv8, BLIP, BLIP-VQA, PyTorch, OpenCV

## 주요 결과

![프로젝트 개요](assets/report_pages/page_004.png)

![핵심 구현](assets/report_pages/page_009.png)

![시연 화면](assets/report_pages/page_014.png)

## 시스템 구성

![시스템 아키텍처](assets/report_pages/page_012.png)

코드 기준으로 확인되는 주요 구성은 다음과 같습니다.

- Gazebo에서 TurtleBot3 Waffle 기반 로봇과 센서 환경 구성
- SLAM Toolbox로 지도 생성
- Navigation2로 목표 지점 이동 및 재계획 수행
- 수동 탐색 단계에서 waypoint 저장
- 자동 순찰 단계에서 저장된 waypoint를 순서대로 이동
- RViz2에서 LiDAR PointCloud를 KITTI 스타일로 시각화
- YOLOv8로 카메라 영상 내 객체 탐지
- BLIP/BLIP-VQA로 이미지 설명 및 자연어 질의응답 수행

## 핵심 기능

### 1. 수동 탐색 및 waypoint 저장

`src/my_robot/scripts/manual_exploration.py`

- `/odom` 토픽에서 현재 로봇 위치 수신
- 사용자가 순찰 지점을 지정하면 현재 위치를 waypoint로 저장
- 저장 결과를 JSON 형식으로 관리

예시 데이터:

```json
{
  "waypoint1": {
    "x": 6.35991026975353,
    "y": 3.9647938309234956,
    "z": 0.00880709115295017
  },
  "waypoint2": {
    "x": 6.258110963528744,
    "y": -5.34609394721966,
    "z": 0.008807386658567895
  },
  "waypoint3": {
    "x": 2.6292774104180707,
    "y": -0.1116601855403602,
    "z": 0.008807993099048242
  }
}
```

### 2. 자동 순찰

`src/my_robot/scripts/auto_navigation.py`

- 저장된 `waypoints.json`을 읽어 Navigation2 goal 생성
- `BasicNavigator`를 사용해 waypoint를 순차적으로 이동
- 순찰 경로를 반복 수행할 수 있는 구조 구성

### 3. LiDAR / RViz 시각화

`src/my_robot/launch/kitti_visualization.launch.py`

- `/velodyne_points` PointCloud2 토픽을 RViz2에서 시각화
- `pointcloud_to_laserscan`으로 LiDAR 데이터를 2D scan 형태로 변환
- `config/kitti_style_rviz.rviz` 설정을 통해 KITTI 스타일의 점군 시각화 적용

![LiDAR 시각화](assets/report_pages/page_011.png)

### 4. YOLO 객체 탐지

`src/my_robot/scripts/yolo_detection_node.py`

`src/my_robot/scripts/simple_object_detector.py`

- 카메라 이미지 토픽 구독
- YOLOv8 모델로 객체 탐지
- 탐지 class, confidence, 중심 좌표 계산
- 탐지 결과를 ROS topic 또는 로그로 확인

### 5. BLIP/VLM 질의응답

`src/my_robot/scripts/blip_yolo_integrated.py`

`src/my_robot/scripts/blip_hybrid_node.py`

- 카메라 프레임을 BLIP/BLIP-VQA 입력으로 변환
- 이미지 caption 또는 자연어 질문에 대한 답변 생성
- YOLO 탐지 결과와 VLM 응답을 함께 시각화

## 담당 역할

- ROS2 기반 시뮬레이션 패키지 구성
- TurtleBot3 센서 URDF 및 Gazebo launch 구성
- SLAM/Nav2 기반 주행 환경 설정
- waypoint 저장 및 자동 순찰 로직 구현
- LiDAR/RViz 시각화 설정
- YOLO 기반 객체 탐지 노드 구현
- BLIP 기반 VLM 질의응답 노드와 객체 탐지 결과 연동

## 디렉터리 구조

```text
.
├── assets/
│   └── report_pages/        # README 및 포트폴리오용 보고서 이미지
├── data/
│   └── waypoints.json       # 순찰 waypoint 예시
├── maps/
│   ├── hyo_map_4.pgm        # SLAM map
│   └── hyo_map_4.yaml
└── src/
    └── my_robot/
        ├── config/          # SLAM, Nav2, RViz 설정
        ├── launch/          # Gazebo, RViz, Navigation launch
        ├── maps/            # 패키지 내부 map
        ├── my_robot/        # ROS2 Python package
        ├── scripts/         # 순찰, YOLO, BLIP/VLM 관련 노드
        ├── test/
        └── urdf/            # TurtleBot3 센서 URDF
```

## 실행 참고

ROS2 Humble 환경에서 colcon workspace 안에 `src/my_robot` 패키지를 배치한 뒤 실행합니다.

```bash
cd <ros2_workspace>
colcon build
source install/setup.bash
```

Gazebo 시뮬레이션 실행:

```bash
ros2 launch my_robot gazebo_with_robot.launch.py
```

Navigation2 실행:

```bash
ros2 launch my_robot navigation2.launch.py
```

KITTI 스타일 LiDAR 시각화:

```bash
ros2 launch my_robot kitti_visualization.launch.py
```

수동 waypoint 저장:

```bash
python3 src/my_robot/scripts/manual_exploration.py
```

자동 순찰:

```bash
python3 src/my_robot/scripts/auto_navigation.py
```

YOLO/BLIP 관련 스크립트는 PyTorch, Transformers, Ultralytics, OpenCV, cv_bridge 환경이 필요합니다.

## 모델 파일 안내

`yolov8n.pt`는 원본 저장소와 백업에는 존재하지만, 공개용 포트폴리오 저장소에서는 제외했습니다.

필요한 경우 Ultralytics YOLOv8 기본 모델을 별도로 내려받아 실행 경로에 배치해야 합니다.

```bash
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

## 버전 비교

비교한 저장소:

- `HYOSUN123/jbnu_ros2/src/my_robot`
- `jaehyeonlim99/my_robot_lim_last`

판단 결과, `jaehyeonlim99/my_robot_lim_last`가 가장 최신/완전한 버전입니다.

- `HYOSUN123/jbnu_ros2` 마지막 커밋: 2025-11-04
- `my_robot_lim_last` 마지막 커밋: 2025-12-12
- `my_robot_lim_last`에는 waypoint 순찰, KITTI 스타일 RViz 설정, 별도 지도/waypoint 데이터, 추가 탐지 스크립트가 포함되어 있습니다.

## 공개 범위

이 저장소에는 다음 항목을 포함하지 않았습니다.

- colcon `build`, `install`, `log`
- Gazebo/RViz 개인 캐시
- Linux 홈 디렉터리 백업 파일
- 대용량 또는 자동 다운로드 가능한 모델 weight
- 백업/이전 버전 설정 파일
- 팀원 개인정보가 포함될 수 있는 원본 발표 PDF
