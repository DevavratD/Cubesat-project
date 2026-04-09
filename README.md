[Watch on YouTube](https://www.youtube.com/watch?v=lzIx67MJWkU)
# 🛰️ AI-Integrated Mission Control System

This project is a comprehensive, AI-powered ecosystem for CubeSat mission control. It integrates a trained Reinforcement Learning (RL) model for flight control, a machine learning model for anomaly detection, and a live space debris tracking service into a unified, real-time dashboard.

The system uses a Hardware-in-the-Loop (HIL) architecture where a physical BNO055 IMU sensor provides a live target orientation for the AI Pilot to track within a high-fidelity simulation.

-----

## ✨ Key Features

  * **🧠 Real-Time AI Attitude Control:** A pre-trained SAC (Soft Actor-Critic) model provides robust 3-axis attitude control, commanding virtual reaction wheels and magnetorquers to stabilize the spacecraft.
  * **💥 Interactive Disturbance Simulation:** A "Simulate Disturbance" button on the UI injects random attitude perturbations, allowing for a live demonstration of the AI Pilot's ability to recover from unexpected events.
  * **☄️ Live Debris Tracking & Conjunction Alerts:** A dedicated microservice fetches live TLE data from CelesTrak for the Starlink constellation, predicts potential collisions (conjunctions) within a 10 km threshold, and displays real-time alerts.
  * **🩺 AI-Powered Anomaly Detection:** An ensemble machine learning model continuously monitors the satellite's simulated telemetry to autonomously detect and flag system faults like sensor spikes.
  * **🖥️ Interactive 3D Visualization:** The React frontend provides an interactive 3D model of the CubeSat, real-time performance metrics, and a dedicated space awareness view for debris tracking.

-----

## 🏛️ System Architecture

The project is architected as a set of communicating services, with a clear separation between the hardware interface, AI control, debris tracking, and the user interface.

```
┌─────────────────┐    ┌────────────────────────────────┐    ┌─────────────────┐
│   BNO055 IMU    │───▶│ Python Backend (AI Service)  │───▶│  React Frontend │
│   (Hardware)    │    │ - RL Model Inference         │    │ (Visualization) │
└─────────────────┘    │ - Disturbance Simulation     │    └─────────────────┘
                       │ - Anomaly Detection          │
                       └────────────────────────────────┘
                                     ^
                                     | (REST API)
                       ┌────────────────────────────────┐
                       │ Python Backend (Debris Service)│
                       │ - TLE Fetching & Propagation   │
                       │ - Conjunction Analysis         │
                       └────────────────────────────────┘
                                     ^
                                     | (Internet)
                             ┌────────────────┐
                             │ CelesTrak.org  │
                             └────────────────┘
```

-----

## 🛠️ Technology Stack

| Category                | Technology                                                                |
| :---------------------- | :------------------------------------------------------------------------ |
| **AI / Machine Learning** | `Stable-Baselines3`, `Scikit-learn`, `PyTorch`, `Gymnasium`                 |
| **Backend & Simulation** | `Python`, `Flask`, `Flask-Cors`, `SGP4`, `NumPy`, `WebSockets`, `Requests`  |
| **Frontend** | `React`, `JavaScript`, `Canvas API`                                       |
| **Hardware** | `BNO055 IMU`, `Microcontroller` (e.g., ESP32/Arduino)                     |
| **External Data** | `CelesTrak` (for live TLE data)      |

-----

## 🚀 Getting Started

### Prerequisites

  * A physical "Sensor Pod" with a BNO055 IMU sending telemetry over a known serial port.
  * Python 3.8+
  * Node.js 16+

### 1\. Install Dependencies

```bash
# For all backend services
cd backend/
pip install -r requirements.txt
```

```bash
# For the frontend UI
npm install
```

### 2\. Run the System

You must run three processes in separate terminals.

**Terminal 1: Start the Debris Tracking Service**

```bash
cd backend/
python start_debris_service.py
```

This service will start on `http://localhost:5000`.

**Terminal 2: Start the AI Control Service**

  * **Configuration:** Before running, edit `backend/ai_control_service.py` to set the correct serial port for your BNO055 sensor (e.g., "COM8").

<!-- end list -->

```python
# Edit Line 22 in ai_control_service.py
ser = serial.Serial("COM8", 115200, timeout=1)  # Change COM8 to your port
```

  * **Run the service:**

<!-- end list -->

```bash
cd backend/
python start_service.py
```

This service will start a WebSocket server on port `8765`.

**Terminal 3: Start the Frontend Application**

```bash
npm run dev
```

Navigate to `http://localhost:5173` (or the address provided) in your browser.

-----

## 📂 Project Structure

```
├── backend/
│   ├── ai_control_service.py         # Main RL Pilot service & HIL integration ⭐
│   ├── debris_service.py             # Debris tracking microservice ⭐
│   ├── start_service.py              # Startup script for AI service
│   ├── start_debris_service.py       # Startup script for debris service ⭐
│   ├── test_debris_service.py        # Test suite for debris service ⭐
│   ├── requirements.txt              # All Python dependencies ⭐
│   └── models/
│       └── cubesat_sac_model.zip     # The trained RL model
│
├── src/
│   └── pages/                        # React frontend components ⭐
│
├── DEBRIS_TRACKING_INTEGRATION.md    # Detailed documentation for debris feature
├── DISTURBANCE_SIMULATION.md         # Detailed documentation for disturbance feature
└── README.md                         # This file
```

⭐ = Key operational files

[PCB Schematic (PDF)](fusionhack.pdf)

-----

## \<details\>\<summary\>🔬 Debris Service API Endpoints\</summary\>

| Endpoint                 | Method | Purpose                                     |
| :----------------------- | :----- | :------------------------------------------ |
| `/api/debris/status`       | GET    | Check service health and initialization state |
| `/api/debris/positions`    | GET    | Get current positions for visualization     |
| `/api/debris/conjunctions` | GET    | Get potential collision alerts            |
| `/api/debris/refresh`      | POST   | Force a refresh of TLE data from CelesTrak  |
| `/api/debris/update`       | POST   | Update the primary satellite's TLE data     |

\</details\>

-----

## 🔮 Future Enhancements

  * Implement a full 3D WebGL visualization with accurate orbit paths.
  * Add different disturbance types (e.g., impulse, continuous, oscillating).
  * Develop a maneuver planning simulation for automated collision avoidance.
  * Expand the anomaly detector to not only detect but also diagnose the root cause of a fault.
  * Implement machine learning for collision probability estimation.

-----

## 🧰 Troubleshooting

  * **BNO055 Sensor Not Detected:** Verify the serial port in `ai_control_service.py` matches your Device Manager and check the USB connection.
  * **No Debris Data:** Ensure the debris service is running and your computer has an active internet connection to reach CelesTrak.
  * **WebSocket Connection Failed:** Make sure the `ai_control_service.py` is running before you start the frontend. Check firewall settings if the issue persists.
