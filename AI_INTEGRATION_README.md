# AI-Integrated Mission Control System

This system integrates a trained RL (Reinforcement Learning) model with real-time telemetry data from a BNO055 IMU sensor to provide AI-controlled spacecraft attitude control visualization.

## System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   BNO055 IMU    │───▶│  Python Backend  │───▶│  React Frontend │
│   (Hardware)    │    │  (AI Control)    │    │  (Visualization)│
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌──────────────────┐
                       │  Trained RL Model│
                       │  (SAC Algorithm) │
                       └──────────────────┘
```

## Components

### 1. Python Backend (`backend/`)
- **AI Control Service** (`ai_control_service.py`): Main service that runs the RL model
- **Telemetry Reader**: Reads real-time data from BNO055 sensor via serial
- **WebSocket Server**: Streams AI control data to frontend
- **RL Model Integration**: Loads and runs the trained SAC model

### 2. React Frontend (`src/`)
- **DigitalTwin3D**: 3D visualization with AI control indicators
- **AIMetricsPanel**: Real-time AI performance metrics
- **WebSocket Client**: Receives AI control data from backend

### 3. AI Model (`AI models/CubeSat/`)
- **Trained SAC Model**: Pre-trained reinforcement learning model
- **Environment**: CubeSat attitude control simulation environment

## Prerequisites

### Hardware
- BNO055 IMU sensor connected via USB/Serial (COM8 on Windows)
- Computer with Python 3.8+ and Node.js 16+

### Software Dependencies

#### Python Backend
```bash
cd backend
pip install -r requirements.txt
```

#### React Frontend
```bash
npm install
```

## Quick Start

### Option 1: Automated Startup (Recommended)
```bash
python start_mission_control.py
```

This will:
1. Start the AI Control Service
2. Start the React development server
3. Open your browser to the mission control interface

### Option 2: Manual Startup

#### Terminal 1: Start AI Control Service
```bash
cd backend
python start_service.py
```

#### Terminal 2: Start React Frontend
```bash
npm run dev
```

Then open http://localhost:5173 in your browser.

## Configuration

### Serial Port Configuration
Edit `backend/ai_control_service.py` line 22:
```python
ser = serial.Serial("COM8", 115200, timeout=1)  # Change COM8 to your port
```

### WebSocket Port
Edit `backend/ai_control_service.py` line 876:
```python
async with websockets.serve(self._handle_client, "localhost", 8765):
```

### Frontend WebSocket URL
Edit `src/pages/mission-control-center/components/DigitalTwin3D.jsx` line 53:
```javascript
const ws = new WebSocket('ws://localhost:8765');
```

## Features

### Real-Time AI Control
- **Live Telemetry**: Real-time attitude data from BNO055 sensor
- **AI Actions**: Reaction wheel torques and magnetorquer moments
- **Performance Metrics**: Confidence, reasoning, and control quality
- **3D Visualization**: Interactive 3D model with AI control indicators

### AI Metrics Dashboard
- **Confidence Level**: Real-time AI confidence (0-100%)
- **Control Performance**: Angle error and control effort metrics
- **AI Reasoning**: Human-readable explanations of AI decisions
- **Sensor Status**: Connection status and data quality

### Mission Control Interface
- **KPI Cards**: System health and performance indicators
- **Alerts Feed**: Real-time system alerts and notifications
- **System Logs**: Detailed logging and diagnostics
- **Performance Comparison**: AI vs traditional control methods

## Troubleshooting

### Common Issues

#### 1. BNO055 Sensor Not Detected
```
✗ Failed to connect to BNO055 sensor on COM8
```
**Solution**: 
- Check USB connection
- Verify COM port in Device Manager
- Update serial port in configuration

#### 2. AI Model Not Found
```
⚠ Model file not found: AI models/CubeSat/cubesat_sac_model.zip
```
**Solution**:
- Ensure the trained model file exists
- Check file path in `AIController` class

#### 3. WebSocket Connection Failed
```
WebSocket error: Failed to connect to AI Control Service
```
**Solution**:
- Ensure AI Control Service is running
- Check firewall settings
- Verify WebSocket port (8765)

#### 4. Frontend Build Errors
```
Module not found: Can't resolve 'ws'
```
**Solution**:
- Run `npm install` to install dependencies
- Check Node.js version compatibility

### Debug Mode

#### Enable Backend Debug Logging
```python
logging.basicConfig(level=logging.DEBUG)
```

#### Enable Frontend Console Logs
Open browser DevTools (F12) and check Console tab for WebSocket messages.

## Development

### Adding New AI Metrics
1. Update `AIController` class in `ai_control_service.py`
2. Add new fields to WebSocket message format
3. Update frontend components to display new metrics

### Modifying RL Model
1. Retrain model using `AI models/CubeSat/main.py`
2. Update model path in `AIController` class
3. Ensure observation/action spaces match

### Customizing UI
1. Edit React components in `src/pages/mission-control-center/components/`
2. Update Tailwind CSS classes for styling
3. Add new visualization components as needed

## Performance Optimization

### Backend
- Adjust control loop frequency (default: 10Hz)
- Optimize RL model inference
- Use GPU acceleration if available

### Frontend
- Implement data buffering for smooth animations
- Use React.memo for expensive components
- Optimize 3D rendering with LOD

## Security Considerations

- WebSocket server runs on localhost only
- No authentication required for local development
- Serial port access requires appropriate permission

