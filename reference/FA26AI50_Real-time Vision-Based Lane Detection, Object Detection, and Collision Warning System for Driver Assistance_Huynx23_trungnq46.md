# CAPSTONE PROJECT REGISTER

**Class:**  
**Duration time:** from 09/2026 To 12/2026  
**(*) Profession:** <Artificial Intelligence>  
**Specialty:**  
* <ES>
* <IS>
* <JS>

**(*) Kinds of person make registers:**  
* Lecturer:
* Students: x

---

## 1. Register information for supervisor (if have)

| Role | Full name | Phone | E-Mail | Title |
| :--- | :--- | :--- | :--- | :--- |
| Supervisor 1 | Nguyễn Xuân Huy | 094 3199 979 | Huynx23@fe.edu.vn | Mr. |
| Supervisor 2 | Nguyễn Quốc Trung | 0979350707 | trungnq46@fe.edu.vn | Mr. |

---

## 2. Register information for students (if have)

| No. | Full name | Student code | Phone | E-mail | Role in Group |
| :---: | :--- | :---: | :---: | :--- | :---: |
| 1 | Nguyễn Trần Minh Quân | SE194342 | 0858940434 | nguyentranminhquanb@gmail.com | Leader |
| 2 | Nguyễn Minh Triết | SE194257 | 0981908680 | minhtriet.gect@gmail.com | Member |
| 3 | Đỗ Khang | SE196305 | 0943091761 | dokhang307@gmail.com | Member |

---

## 3. Register content of the Capstone Project

### (*) 3.1. Capstone Project name:
* **English:** Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance
* **Vietnamese:** Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm

#### Description:
This capstone project aims to develop a real-time vision-based Advanced Driver Assistance System (ADAS) using a forward-facing camera. The proposed system integrates lane detection, object detection, vision-based distance estimation, and collision warning to improve driving safety in various traffic environments.

Unlike traditional ADAS systems that rely on expensive sensors such as radar or LiDAR, this project adopts a low-cost camera-based perception approach. Lane detection will be implemented by fine-tuning a state-of-the-art lane detection model, while object detection will be developed by fine-tuning a pretrained object detection model. Obstacle distance will be estimated using either stereo vision or pretrained monocular depth estimation models. Finally, a rule-based warning module will analyze the estimated distance and Time-to-Collision (TTC) to generate real-time visual and audio alerts when potential collision risks are detected.

The project demonstrates an end-to-end perception-to-warning pipeline for intelligent driving assistance and provides a practical prototype for computer vision applications in autonomous driving.

#### Objectives:
The project aims to achieve the following objectives:
* Develop a lane detection module by fine-tuning a state-of-the-art lane detection model to accurately estimate lane boundaries and vehicle position.
* Develop an object detection module by fine-tuning a pretrained object detection model for detecting vehicles, pedestrians, bicycles, and road obstacles.
* Estimate obstacle distance using stereo vision or pretrained monocular depth estimation models without relying on radar or LiDAR.
* Design a rule-based collision warning algorithm based on estimated distance and Time-to-Collision (TTC).
* Generate real-time visual and audio warnings to assist drivers in potentially dangerous situations.
* Build a real-time prototype demonstrating the complete perception, distance estimation, and collision warning pipeline.

#### Module List and AI Core Functions

##### Lane Detection
* Fine-tuned SOTA lane detection model
* Lane boundary extraction
* Lane center estimation
* Lane departure recognition

##### Object Detection
* Fine-tuned pretrained object detector
* Vehicle detection
* Pedestrian detection
* Bicycle detection
* Traffic obstacle detection
* Bounding box prediction
* Class classification

##### Distance Estimation
* Stereo vision-based depth estimation
* Pretrained monocular depth estimation
* Object distance calculation

##### Risk Assessment
* Time-to-Collision (TTC) calculation
* Distance threshold evaluation
* Rule-based danger classification

##### Warning Module
* Rule-based decision logic
* Visual warning messages
* Audio warning alerts

#### Baseline Models (Benchmarking)
The proposed solution will be compared with several baseline approaches:

##### Lane Detection
* **Classical baseline:**
  * Canny Edge Detection
  * Region of Interest (ROI)
  * Hough Transform
* **Deep Learning benchmark:**
  * UFLD
  * LaneATT
  * RESA
  * CLRNet

##### Object Detection
* YOLOv11
* YOLOv10
* YOLOv8

##### Distance Estimation
* **Stereo Vision:**
  * Stereo Geometry
  * Stereo Matching
* **Monocular Depth Estimation:**
  * Depth Anything V2
  * Metric3D
  * UniDepth

##### Warning Logic
* Rule-based TTC threshold
* Distance threshold

#### Proposed Solution:
The proposed system consists of four integrated modules: lane detection, object detection, distance estimation, and collision warning.

First, a state-of-the-art lane detection model will be fine-tuned to accurately recognize lane boundaries under different road and weather conditions. Simultaneously, a pretrained object detection model will be fine-tuned to detect traffic participants, including vehicles, pedestrians, bicycles, and other road obstacles.

Instead of relying on radar or LiDAR sensors, obstacle distance will be estimated using either stereo vision or pretrained monocular depth estimation models. The estimated depth information will be combined with object detection results to determine the distance of each detected object.

The system will then calculate Time-to-Collision (TTC) based on the estimated distance and vehicle motion assumptions. Finally, a rule-based warning engine will evaluate collision risk using predefined TTC and distance thresholds and generate visual and audio warnings when dangerous situations are detected.

The entire pipeline is designed for real-time execution using a single RGB camera or stereo camera setup.

#### Data Collection and Preparation:
* Collect front-view driving images and videos from public autonomous driving datasets.
* Collect additional driving videos using dashboard cameras if necessary.
* Annotate lane boundaries for lane detection.
* Annotate vehicles, pedestrians, bicycles, and obstacles for object detection.
* Use synchronized stereo images when stereo vision is adopted.
* Apply image preprocessing including resizing, normalization, and data augmentation.
* Simulate different weather and lighting conditions through augmentation.
* Split datasets into training, validation, and testing sets.

#### Training Method Selection:
* Apply transfer learning for all trainable models.
* Fine-tune a pretrained state-of-the-art lane detection model.
* Fine-tune a pretrained object detection model.
* Utilize pretrained depth estimation models without retraining.
* Optimize hyperparameters using validation datasets.
* Apply early stopping and learning rate scheduling to improve generalization.

#### Model Customization:
* Customize object categories according to project requirements.
* Optimize input image resolution for real-time inference.
* Tune confidence and Non-Maximum Suppression (NMS) thresholds.
* Apply lane smoothing and temporal filtering.
* Integrate depth estimation with detected object bounding boxes.
* Build a unified perception output for the warning module.

#### Real-time Production:
* Capture live video from a forward-facing camera.
* Execute lane detection and object detection on each video frame.
* Estimate obstacle distance using stereo vision or pretrained monocular depth estimation.
* Calculate TTC for detected objects.
* Apply rule-based warning logic based on distance and TTC thresholds.
* Display warning messages on the user interface.
* Trigger audio alerts during dangerous situations.
* Maintain real-time processing performance suitable for driving scenarios.

#### Performance Evaluation:
The proposed model will be evaluated using:

##### Lane Detection
* Accuracy
* IoU
* F1-score
* Lane localization error

##### Object Detection
* mAP
* Precision
* Recall
* FPS

##### Distance Estimation
* Mean Absolute Error (MAE)
* Relative Error
* RMSE

##### Warning Logic
* TTC estimation correctness
* Warning accuracy
* False warning rate
* Missed warning rate
* Alert response time

#### Model Optimization and Deployment
* Apply model pruning when necessary.
* Apply quantization for lightweight deployment.
* Select lightweight model variants for real-time inference.
* Optimize GPU inference pipeline.
* Deploy on desktop computers or NVIDIA Jetson edge devices.
* Package the system as a real-time demonstration application.

#### Project Outcome:
* Fine-tuned lane detection model.
* Fine-tuned object detection model.
* Integrated stereo or monocular depth estimation module.
* Rule-based collision warning system.
* Real-time ADAS demonstration software.
* Experimental evaluation and benchmarking report.
* Complete capstone report and presentation.

#### Business Cases
* Driver assistance in urban traffic.
* Lane departure warning.
* Forward collision warning.
* Pedestrian collision prevention.
* Intelligent transportation research.
* Low-cost camera-based ADAS prototype.
* Educational and research platform for autonomous driving perception.

---

### (*) 3.2. Main proposal content (including result and product)

#### Theory and practice (document):
The report will present the theoretical foundations and practical implementation of a vision-based ADAS prototype. It covers lane detection, object detection, vision-based depth estimation, collision-risk assessment, system integration, and real-time deployment. The document also includes model benchmarking, experimental evaluation, and performance analysis.

#### Key Theory:
* Computer Vision for Autonomous Driving
* Lane Detection Algorithms
* Deep Learning-based Object Detection
* Stereo Vision and Monocular Depth Estimation
* Camera Calibration and Perspective Geometry
* Time-to-Collision (TTC)
* Rule-based Collision Warning Systems
* Real-time AI Inference

#### Research:
* Compare classical and deep learning lane detection methods.
* Compare different state-of-the-art lane detection models.
* Compare pretrained object detection models before and after fine-tuning.
* Compare stereo vision and monocular depth estimation methods.
* Analyze the influence of depth estimation accuracy on collision warning performance.
* Evaluate rule-based collision warning using TTC and distance thresholds.

#### Technologies:
* **Programming Language:** Python
* **Frameworks:**
  * PyTorch
  * OpenCV
  * Ultralytics YOLO
  * NumPy
  * Pandas
  * Matplotlib
* **Lane Detection:**
  * CLRNet / LaneATT / UFLD
* **Depth Estimation:**
  * Depth Anything V2
  * Metric3D
  * UniDepth
  * RAFT-Stereo (optional)
  * CREStereo (optional)
* **Deployment:**
  * Desktop application
  * Live webcam or dashcam input
  * Optional NVIDIA Jetson deployment
  * Real-time visualization of:
    * Lane boundaries
    * Detected objects
    * Estimated distance
    * TTC value
    * Warning status
* **Monitoring and Testing Tools:**
  * Offline video testing
  * Live camera testing
  * mAP evaluation
  * FPS measurement
  * Latency analysis
  * Confusion matrix
  * Scenario-based testing

#### Products:

##### Key Deliverables:
* Source code
* Fine-tuned lane detection model
* Fine-tuned object detection model
* Integrated depth estimation module
* Rule-based collision warning module
* Experimental report
* Capstone thesis
* Presentation slides
* Demo video

##### Demo Application / Interface
The demo application will provide a real-time dashboard displaying:
* Lane boundaries
* Detected traffic objects
* Estimated object distances
* Time-to-Collision (TTC)
* Collision risk level
* Visual warning messages
* Audio warning alerts
* Live FPS and inference time

##### Comprehensive Research Paper
The research paper will present the motivation, literature review, methodology, implementation, experiments, evaluation, and conclusions of the proposed vision-based ADAS system. It will emphasize the integration of fine-tuned lane detection, fine-tuned object detection, stereo or monocular depth estimation, and a rule-based collision warning module to deliver a practical, low-cost, real-time driver assistance solution. The paper will also analyze the trade-offs between stereo vision and monocular depth estimation in terms of accuracy, computational efficiency, and deployment feasibility for intelligent transportation applications.

---

## 4. Other comment (propose all relative thing if have)

---

## 5. References

---

| Supervisor (If have)<br>*(Sign and full name)* | On behalf of Registers<br>*(Sign and full name)* |
| :--- | :--- |
| **Nguyễn Xuân Huy**<br><br>**Nguyễn Quốc Trung** | *Ho Chi Minh City, 15/07/2026* |

`11.14-BM/DH/HDCV/FU 1/0`