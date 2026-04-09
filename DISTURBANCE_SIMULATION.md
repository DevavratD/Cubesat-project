# Disturbance Simulation Feature

## Overview
Added a "Simulate Disturbance" button that injects random attitude disturbances into the system, allowing you to observe how the RL AI controller stabilizes the spacecraft.

## How It Works

### Backend (Python)
**File:** `backend/ai_control_service.py`

1. **Disturbance State Management:**
   - `disturbance_active`: Boolean flag indicating if disturbance is active
   - `disturbance_magnitude`: Current disturbance magnitude in degrees
   - `disturbance_decay`: Decay factor (0.95) - disturbance reduces by 5% each iteration

2. **Disturbance Application:**
   ```python
   def apply_disturbance(self, magnitude: float = 30.0):
       """Apply a disturbance to the system"""
       self.disturbance_active = True
       self.disturbance_magnitude = magnitude
   ```

3. **Disturbance Injection:**
   - Random disturbances added to roll, pitch, and yaw
   - Disturbance decays exponentially over time
   - RL model receives disturbed telemetry and generates corrective actions

4. **WebSocket Command:**
   - Listens for `apply_disturbance` messages
   - Accepts custom magnitude parameter (default: 30°)

### Frontend (React)
**File:** `src/pages/mission-control-center/components/DigitalTwin3D.jsx`

1. **Disturbance Button:**
   - Located in top-left of 3D viewer
   - Shows "Simulate Disturbance" when ready
   - Shows "Stabilizing..." with spinner when active
   - Disabled when WebSocket not connected

2. **Button States:**
   - **Ready:** Orange button with lightning icon
   - **Active:** Dimmed with spinning loader icon
   - **Disabled:** Gray when not connected

## Usage

### From UI:
1. Ensure backend is running and connected
2. Click "Simulate Disturbance" button in Digital Twin viewer
3. Watch the 3D model react to the disturbance
4. Observe the RL AI controller stabilize the attitude
5. Monitor AI metrics panel for confidence and control effort

### From Code:
```javascript
// Send disturbance command via WebSocket
ws.send(JSON.stringify({
  type: 'apply_disturbance',
  magnitude: 30.0  // degrees
}));
```

## System Behavior

### Disturbance Phase (0-3 seconds):
- Random attitude perturbations applied
- Magnitude decays exponentially (95% per iteration)
- 3D model shows erratic movement
- AI confidence may drop
- Control effort increases

### Stabilization Phase (3-10 seconds):
- RL model generates corrective actions
- Reaction wheels and magnetorquers activated
- Attitude error decreases
- AI confidence recovers
- Model returns to stable orientation

## Observable Effects

### In Digital Twin 3D:
- Model rotates erratically during disturbance
- Smooth return to stable attitude
- Real-time attitude indicators show changes

### In AI Metrics Panel:
- Confidence drops during disturbance
- Angle error increases
- Control effort spikes
- Reasoning updates: "Major attitude correction needed"
- Gradual recovery to "Excellent control"

### In System Logs:
- "Disturbance applied: 30.0° magnitude"
- Telemetry updates show changing attitude
- Control actions logged
- Confidence warnings if error is high

### In Alerts Feed:
- "High Attitude Error" alert may trigger
- "Low AI Confidence" warning during recovery
- "System Nominal" when stabilized

## Technical Details

### Disturbance Model:
```python
disturbed_roll = original_roll + random(-magnitude, +magnitude)
disturbed_pitch = original_pitch + random(-magnitude, +magnitude)
disturbed_yaw = original_yaw + random(-magnitude, +magnitude)

magnitude = magnitude * 0.95  # Decay each iteration
```

### RL Stabilization:
1. Receives disturbed quaternion state
2. Calculates angle error from target attitude
3. Predicts optimal control actions (6D vector)
   - 3 reaction wheel torques
   - 3 magnetorquer moments
4. Actions minimize angle error and control effort
5. Iterates until stable (angle error < 0.01 rad)

## Configuration

### Adjust Disturbance Magnitude:
```javascript
// In DigitalTwin3D.jsx
ws.send(JSON.stringify({
  type: 'apply_disturbance',
  magnitude: 45.0  // Increase for stronger disturbance
}));
```

### Adjust Decay Rate:
```python
# In ai_control_service.py
self.disturbance_decay = 0.90  # Faster decay (10% per iteration)
```

### Adjust Stabilization Threshold:
```python
# In ai_control_service.py
if self.disturbance_magnitude < 0.5:  # Stop at 0.5° instead of 0.1°
    self.disturbance_active = False
```

## Demonstration Scenarios

### Scenario 1: Small Disturbance (10°)
- Quick recovery (2-3 seconds)
- Minimal control effort
- Confidence stays above 70%

### Scenario 2: Medium Disturbance (30°)
- Moderate recovery (5-7 seconds)
- Visible control actions
- Confidence may drop to 50-60%

### Scenario 3: Large Disturbance (60°)
- Extended recovery (10-15 seconds)
- High control effort
- Confidence may drop below 50%
- Multiple correction cycles

## Benefits

1. **Demonstrates RL Capability:** Shows AI's ability to handle unexpected events
2. **Real-time Visualization:** See stabilization in action on 3D model
3. **Performance Metrics:** Quantify recovery time and control efficiency
4. **Testing Tool:** Validate RL model performance under stress
5. **Educational:** Understand spacecraft attitude control dynamics

## Future Enhancements

- [ ] Adjustable disturbance magnitude slider
- [ ] Different disturbance types (impulse, continuous, oscillating)
- [ ] Disturbance history and replay
- [ ] Performance scoring (recovery time, overshoot, settling time)
- [ ] Comparison with PID controller
- [ ] Multi-axis disturbances (roll-only, pitch-only, etc.)
- [ ] Scheduled disturbances for automated testing
