# Debris Tracking Integration Guide

## Overview

This integration connects the **Space Debris Collision Detection System** with the **Space Awareness Tab** in the frontend. It provides real-time tracking of space debris and collision risk assessment for your satellite.

## Architecture

### Backend Components

1. **`backend/Debris.py`** - Original debris tracking script with TLE fetching and collision detection logic
2. **`backend/debris_service.py`** - Flask REST API service that exposes debris tracking functionality
3. **`backend/start_debris_service.py`** - Startup script for the debris service

### Frontend Components

1. **`src/pages/system-helath-analytics/components/SpaceAwarenessSimulation.jsx`** - Updated to integrate real debris data visualization

## Features

### ✅ Real-Time Debris Tracking
- Fetches TLE (Two-Line Element) data from CelesTrak for Starlink constellation
- Tracks up to 50 debris objects simultaneously
- Updates debris positions every 30 seconds

### ✅ Collision Detection
- Calculates conjunction (close approach) events
- Configurable alert threshold (default: 10 km)
- Time horizon: 90 minutes ahead
- Provides Time of Closest Approach (TCA) for each alert

### ✅ 3D Visualization
- Real-time debris positions rendered on canvas
- Color-coded debris:
  - **Red**: High-risk debris (within alert threshold)
  - **Orange**: Tracked debris (safe distance)
  - **Cyan**: Your satellite
- Interactive canvas with drag-to-rotate capability

### ✅ Alert System
- Real-time collision alerts displayed in Space Table overlay
- Shows debris name, distance, and TCA
- Automatic threat detection triggers when alerts are present

## Installation & Setup

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Required packages:
- `flask>=2.3.0`
- `flask-cors>=4.0.0`
- `requests>=2.31.0`
- `sgp4>=2.21`
- `numpy>=1.21.0`

### 2. Start the Debris Tracking Service

**Option A: Using the startup script (Recommended)**
```bash
cd backend
python start_debris_service.py
```

**Option B: Direct execution**
```bash
cd backend
python debris_service.py
```

The service will start on `http://localhost:5000`

### 3. Start the Frontend

```bash
npm run dev
```

Navigate to the **System Health Analytics** page and view the **Space Awareness** section.

## API Endpoints

### GET `/api/debris/status`
Check service status and initialization state.

**Response:**
```json
{
  "status": "online",
  "tracker_initialized": true,
  "last_update": 1234567890.123,
  "timestamp": 1234567890.456
}
```

### GET `/api/debris/conjunctions`
Get potential collision alerts.

**Query Parameters:**
- `time_horizon` (int): Time horizon in minutes (default: 90)
- `time_step` (int): Time step in seconds (default: 30)

**Response:**
```json
{
  "timestamp": "2025-10-10T01:22:52.000Z",
  "satellite": "CUBESAT-1",
  "alert_threshold_km": 10.0,
  "time_horizon_mins": 90,
  "alerts": [
    {
      "debris_name": "STARLINK-1234",
      "min_distance_km": 8.5,
      "tca": "2025-10-10T02:15:30.000Z"
    }
  ],
  "alert_count": 1
}
```

### GET `/api/debris/positions`
Get current positions of debris and satellite for visualization.

**Query Parameters:**
- `limit` (int): Maximum number of debris objects to return (default: 50)

**Response:**
```json
{
  "timestamp": "2025-10-10T01:22:52.000Z",
  "satellite": {
    "name": "CUBESAT-1",
    "position": {"x": 6878.0, "y": 0.0, "z": 0.0},
    "velocity": {"x": 0.0, "y": 7.5, "z": 0.0}
  },
  "debris": [
    {
      "name": "STARLINK-1234",
      "position": {"x": 6900.0, "y": 100.0, "z": 50.0},
      "velocity": {"x": 0.1, "y": 7.4, "z": 0.2}
    }
  ],
  "debris_count": 30
}
```

### POST `/api/debris/refresh`
Force refresh of debris TLE data from CelesTrak.

**Response:**
```json
{
  "status": "success",
  "message": "Debris data refreshed",
  "timestamp": 1234567890.456
}
```

### POST `/api/debris/update`
Update the satellite TLE data.

**Request Body:**
```json
{
  "name": "MY-SATELLITE",
  "line1": "1 99999U 25001A   25282.50000000  .00000000  00000-0  50000-4 0  9992",
  "line2": "2 99999  97.6000 340.0000 0001400  90.0000 270.0000 15.00000000    05"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Satellite TLE updated",
  "satellite": "MY-SATELLITE"
}
```

## Frontend Integration

### State Management

The `SpaceAwarenessSimulation` component manages:
- `debrisData`: Array of debris positions
- `conjunctionAlerts`: Array of collision alerts
- `satellitePosition`: Current satellite position
- `serviceStatus`: Connection status ('connected', 'disconnected', 'initializing', 'error')
- `isLoadingDebris`: Loading state for debris data

### Data Flow

1. **Initialization**: Component checks service status on mount
2. **Polling**: Every 30 seconds, fetches debris positions and conjunction alerts
3. **Visualization**: Canvas renders debris and satellite positions
4. **Alerts**: Collision alerts trigger threat detection state and display in Space Table

### UI Elements

#### Header Status Bar
- **Service Status**: Shows connection state
- **Debris Count**: Number of tracked debris objects
- **Alerts Count**: Number of active collision alerts
- **Simulation Status**: Current state (Standby, Threat Detected, etc.)

#### Canvas Controls
- **Refresh Button**: Manually refresh debris data
- **Simulate Threat Button**: Trigger manual threat simulation
- **Interactive Canvas**: Drag to rotate view

#### Space Table Overlay
- **Case Information**: Anomaly type and description
- **Collision Alerts**: List of high-risk debris with distance and TCA
- **System Output**: Current action being taken

## Configuration

### Satellite TLE Configuration

Default satellite (550 km circular orbit):
```python
YOUR_SATELLITE_TLE = (
    "CUBESAT-1",
    "1 99999U 25001A   25282.50000000  .00000000  00000-0  50000-4 0  9992",
    "2 99999  97.6000 340.0000 0001400  90.0000 270.0000 15.00000000    05"
)
```

To update, use the `/api/debris/update` endpoint or modify `debris_service.py`.

### Alert Threshold

Default: 10 km

To change, modify the `alert_threshold_km` parameter in `debris_service.py`:
```python
tracker = DebrisTracker(YOUR_SATELLITE_TLE, debris_data, alert_threshold_km=10.0)
```

### Debris Data Source

Default: Starlink constellation from CelesTrak

To change, modify the URL in `debris_service.py`:
```python
STARLINK_TLE_URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP=starlink&FORMAT=tle"
```

Other available groups:
- `active` - All active satellites
- `analyst` - Analyst satellites
- `debris` - Space debris
- `iridium` - Iridium constellation
- `oneweb` - OneWeb constellation

### Update Interval

Debris data is refreshed every 5 minutes by default. To change:
```python
update_interval = 300  # seconds
```

## Troubleshooting

### Service Won't Start

**Error**: `ModuleNotFoundError: No module named 'flask'`
**Solution**: Install dependencies
```bash
pip install flask flask-cors requests sgp4 numpy
```

### No Debris Data

**Error**: Service status shows "initializing" or "error"
**Solution**: 
1. Check internet connection (TLE data is fetched from CelesTrak)
2. Check firewall settings
3. View backend logs for detailed error messages

### CORS Errors

**Error**: `Access-Control-Allow-Origin` error in browser console
**Solution**: Ensure `flask-cors` is installed and CORS is enabled in `debris_service.py`

### No Collision Alerts

This is normal! Collision alerts only appear when debris comes within the alert threshold (10 km by default). To test:
1. Lower the alert threshold in the backend
2. Increase the time horizon
3. Use a different debris source with more objects

## Performance Considerations

### Backend
- Conjunction checking is computationally intensive
- Default configuration checks 30-second intervals over 90 minutes
- Processing time: ~1-5 seconds depending on debris count
- Consider reducing `time_step` or `time_horizon` for faster responses

### Frontend
- Canvas rendering updates at 60 FPS
- Debris positions update every 30 seconds
- Limit debris count to 50 for smooth performance
- Use `limit` parameter in API calls to control data volume

## Future Enhancements

### Planned Features
- [ ] 3D WebGL visualization with orbit paths
- [ ] Historical conjunction data and trends
- [ ] Maneuver planning and simulation
- [ ] Multiple satellite tracking
- [ ] Custom debris database integration
- [ ] Email/SMS alerts for high-risk conjunctions
- [ ] Machine learning for collision probability estimation

### Customization Ideas
- Integrate with your own satellite TLE data
- Add real-time telemetry from ground stations
- Connect to Space-Track.org for official debris catalog
- Implement automated collision avoidance maneuvers
- Add predictive analytics for long-term risk assessment

## Technical Details

### Coordinate Systems
- **ECI (Earth-Centered Inertial)**: Used for SGP4 propagation
- **Canvas 2D**: Simplified projection for visualization
- Scale factor: 0.05 (adjustable in component)

### Propagation Model
- **SGP4**: Simplified General Perturbations satellite orbit model
- Accurate for near-Earth objects
- Accounts for atmospheric drag and gravitational perturbations

### Time Synchronization
- Backend uses UTC time
- Frontend converts to local time for display
- TCA (Time of Closest Approach) provided in ISO 8601 format

## Support & Resources

### Documentation
- [SGP4 Library](https://pypi.org/project/sgp4/)
- [CelesTrak TLE Data](https://celestrak.org/)
- [Flask Documentation](https://flask.palletsprojects.com/)

### Related Files
- `backend/Debris.py` - Original collision detection script
- `backend/debris_service.py` - REST API service
- `backend/start_debris_service.py` - Service startup script
- `src/pages/system-helath-analytics/components/SpaceAwarenessSimulation.jsx` - Frontend component

## License & Credits

This integration uses:
- **SGP4** library for satellite propagation
- **CelesTrak** for TLE data
- **Flask** for REST API
- **React** for frontend visualization

---

**Last Updated**: October 10, 2025
**Version**: 1.0.0
