
# Unified Exam Management System

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-27338e?style=for-the-badge&logo=opencv&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-6706CE?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)

An AI-powered, offline-capable examination management and intelligent proctoring system designed to enhance examination integrity through computer vision, real-time student monitoring, behavioural analysis, and automated incident reporting.

## Project Overview

Traditional examination monitoring relies heavily on manual invigilation, making it challenging to simultaneously monitor multiple students and identify suspicious activities.

The Unified Exam Management System addresses these challenges by leveraging artificial intelligence, computer vision, and rule-based behavioural analysis to assist invigilators in monitoring physical examination environments.

The system processes classroom camera feeds, tracks students, identifies unauthorized devices, analyses suspicious behavioural patterns, and generates structured incident reports through a centralized web-based dashboard.

Its offline-capable architecture reduces dependency on continuous internet connectivity and external cloud services.

## Key Features

### Intelligent Exam Proctoring

- Real-time student detection using YOLOv8.
- Multi-object tracking with persistent tracking IDs.
- Head orientation and movement analysis using MediaPipe.
- Unauthorized mobile phone detection.
- Detection of prolonged absence from designated monitoring areas.
- Identification of standing and suspicious student interactions.
- Rule-based behavioural analysis and incident classification.

### Suspicion Scoring

- Dynamic suspicion scores for tracked students.
- Configurable event weights and detection thresholds.
- Time-based score decay and incident cooldown mechanisms.
- Temporal analysis to reduce unnecessary alerts.
- Evidence-based flagging for manual invigilator review.

### Examination Management

- Creation and management of examination sessions.
- Subject, examination hall, date and time configuration.
- Session-based monitoring and incident management.
- Centralized examination records.

### Live Monitoring Dashboard

- Real-time annotated classroom video feed.
- Student tracking and monitoring statistics.
- Visual indicators for flagged activities.
- Historical incident records with filtering capabilities.
- Interactive analytical charts.
- Configurable monitoring settings.

### Incident Reporting

- Automated timestamped incident logging.
- Evidence screenshot capture.
- Student tracking summaries.
- Examination-specific PDF report generation.
- Historical incident analysis.

### Offline-Capable Architecture

- Local AI model inference.
- Local database storage using SQLite.
- Reduced dependency on cloud infrastructure.
- Offline monitoring after required dependencies and model assets are installed.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Object Detection | Ultralytics YOLOv8 |
| Computer Vision | OpenCV |
| Head Pose Estimation | MediaPipe |
| Object Tracking | IoU-based Multi-Object Tracking |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| UI Framework | Bootstrap 5 |
| Data Visualization | Chart.js |
| Report Generation | fpdf2 |
| Authentication | Werkzeug, Flask Sessions |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Classroom Camera Feed] --> B[Video Frame Acquisition]
    B --> C[YOLOv8 Object Detection]
    C --> D[Multi-Object Tracking]
    D --> E[Head Pose Estimation]
    D --> F[Object and Activity Analysis]
    E --> G[Rule-Based Behaviour Analysis]
    F --> G
    G --> H[Suspicion Scoring Engine]
    H --> I[Incident Classification]
    I --> J[Evidence Capture]
    I --> K[SQLite Database]
    J --> K
    K --> L[Flask Dashboard]
    K --> M[PDF Report Generation]
```

## System Workflow

1. **Frame Acquisition:** Capture live video frames from the classroom camera.

2. **Object Detection:** Identify students and unauthorized mobile phones using YOLOv8.

3. **Student Tracking:** Assign tracking IDs to detected individuals and maintain their trajectories across consecutive frames.

4. **Behavioural Analysis:** Evaluate head orientation, movement, posture, proximity, and other observable activity patterns.

5. **Suspicion Scoring:** Calculate dynamic suspicion scores using predefined rules, configurable weights, and temporal information.

6. **Incident Logging:** Record flagged events with timestamps, tracking IDs, and supporting visual evidence.

7. **Dashboard Visualization:** Display live monitoring results, examination statistics, and incident records.

8. **Report Generation:** Generate structured PDF reports for post-examination review.

## Project Structure

The proctoring module follows a modular architecture organized around the following components:

```text
Unified-Exam-Management-System/
│
├── app.py
├── .gitignore
│
└── exam_proctor/
    ├── app.py
    ├── requirements.txt
    │
    ├── config/             # Application configuration
    ├── database/           # Database schema and operations
    ├── auth/               # Authentication management
    ├── camera/             # Video acquisition
    ├── detection/          # AI-based object detection
    ├── tracking/           # Multi-object tracking
    ├── analysis/           # Behaviour analysis and scoring
    ├── core/               # Monitoring pipeline
    ├── reports/            # PDF report generation
    ├── web/                # Flask routes
    ├── templates/          # HTML templates
    ├── static/             # CSS, evidence and reports
    ├── models/             # AI model weights
    └── utils/              # Utility functions
```

## Installation and Setup

### Prerequisites

- Python 3.12 or a compatible version
- Git
- Webcam or compatible IP camera
- Internet connection for initial dependency and model downloads

### 1. Clone the Repository

```bash
git clone https://github.com/shubhamjha007/Unified-Exam-Management-System.git

cd Unified-Exam-Management-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r exam_proctor/requirements.txt
```

### 4. Run the Application

From the repository root:

```bash
python app.py
```

### 5. Access the Application

Open your browser and navigate to:

```text
http://localhost:5000
```

Ensure that the required AI model weights and other runtime assets are available locally before operating the system without internet connectivity.

The default launcher enables Flask debug mode for development. Disable debug mode and configure appropriate access controls before production deployment.

## Usage

1. Launch the application and log in.
2. Create a new examination session.
3. Enter the examination and classroom details.
4. Configure the camera source.
5. Start real-time monitoring.
6. Review student tracking and flagged activities.
7. Inspect recorded incidents and supporting evidence.
8. Stop monitoring after the examination.
9. Generate and download the examination incident report.

## Suspicious Activity Detection

| Activity | Detection Approach |
|---|---|
| Unauthorized mobile phone | YOLOv8 object detection |
| Repeated head movement | MediaPipe head pose estimation |
| Looking away | Head orientation and temporal analysis |
| Standing | Bounding-box variation |
| Leaving the monitored area | Tracking history and sustained absence |
| Close student interaction | Spatial proximity analysis |
| Potential object passing | Rule-based movement heuristics |
| Prolonged face invisibility | Face visibility analysis |

## Database Management

SQLite provides lightweight local persistence for examination-related information, including:

- Administrator accounts
- Examination sessions
- Student tracking records
- Suspicious activity incidents
- Evidence references
- Generated reports
- Application settings

Local persistence allows examination records to remain accessible without relying on external database services.

## Applications

- Schools and universities
- Competitive examination centres
- Educational institutions
- Computer-based examination laboratories
- Offline assessment environments
- AI-assisted classroom monitoring

## Limitations

- Detection performance depends on lighting, camera placement, resolution, and classroom visibility.
- Occlusion may affect student detection and tracking accuracy.
- Behavioural rules may produce false positives.
- A single camera provides limited coverage of large examination halls.
- Tracking IDs represent tracked individuals and do not independently establish student identity.
- Initial dependency and model downloads may require internet connectivity.

**The system is intended to assist human invigilators rather than independently determine whether a student has engaged in examination malpractice. All flagged incidents require manual verification.**

## Privacy and Responsible Usage

- Obtain appropriate institutional authorization before monitoring students.
- Restrict access to examination records and captured evidence.
- Establish appropriate data retention and deletion policies.
- Avoid using AI-generated suspicion scores as the sole basis for disciplinary decisions.
- Review the licensing requirements of third-party libraries and AI models before deployment.

## Future Enhancements

- Integration of face-recognition-based attendance management.
- Student enrollment and identity verification.
- Liveness detection to improve identity verification reliability.
- Unified examination, attendance, and incident database.
- Multi-camera and multi-examination-hall monitoring.
- Improved student tracking and occlusion handling.
- Advanced temporal behavioural analysis.
- Reduction of false positives through threshold calibration.
- Role-based access control and enhanced data security.
- Optimized inference for resource-constrained hardware.
- Fully packaged offline installation.
- Advanced examination analytics and institutional reporting.

## Academic Project

This project is being developed as part of the B.Tech Final Year Project at the National Institute of Technology, Agartala.

**Department:** Electronics and Communication Engineering

**Academic Session:** 2026–2027

**Project Supervisor:** Dr. Atanu Chowdhury, Associate Professor

### Development Team

| Name | Institution |
|---|---|
| Shubham Kumar Jha | NIT Agartala |
| Yash Majumder | NIT Agartala |
| Rishabh Kumar Singh | NIT Agartala |
| Saptak Bhattacharya | NIT Agartala |

## Contributing

Contributions, suggestions, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Push the branch to your fork.
5. Submit a pull request.

## Acknowledgements

- Ultralytics YOLO
- OpenCV
- Google MediaPipe
- Flask
- Bootstrap
- National Institute of Technology, Agartala

---

<p align="center">
  Developed at National Institute of Technology, Agartala
  <br>
  Department of Electronics and Communication Engineering
</p>

<p align="center">
  ⭐ Star this repository if you find this project useful.
</p>
