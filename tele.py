import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.animation as animation
import serial
import time
import math
import sys
import threading
import queue
import re

print("BNO055 Working 3D Visualization")
print("=" * 40)

# Global variables for data sharing
data_queue = queue.Queue()
running = True
last_data_time = time.time()

# Try to connect to the BNO055 sensor
try:
    ser = serial.Serial("COM8", 115200, timeout=1)
    print("✓ Serial connection established - BNO055 sensor detected")

    # Flush input to clear any stale data
    ser.flushInput()
    print("✓ Input buffer flushed")

    # Wait a moment for sensor to stabilize
    time.sleep(2)

except Exception as e:
    print(f"✗ Failed to connect to BNO055 sensor on /dev/cu.usbserial-0001")
    print(f"Error: {e}")
    sys.exit(1)


def parse_bno_data(line):
    """Parse BNO055 data from the +RCV= format"""
    try:
        line = line.strip()
        if not line:
            return None

        # Look for the pattern: +RCV=0,35,BNO,ROLL:341.00,PITCH:1.62,YAW:3.94,-50,6
        # We want to extract: ROLL:341.00,PITCH:1.62,YAW:3.94
        if "ROLL:" in line and "PITCH:" in line and "YAW:" in line:
            # Extract the part between "BNO," and the next comma after YAW
            pattern = r"BNO,([^,]+,[^,]+,[^,]+)"
            match = re.search(pattern, line)
            if match:
                orientation_data = match.group(1)
                # Now parse the individual values
                roll_match = re.search(r"ROLL:([+-]?\d+\.?\d*)", orientation_data)
                pitch_match = re.search(r"PITCH:([+-]?\d+\.?\d*)", orientation_data)
                yaw_match = re.search(r"YAW:([+-]?\d+\.?\d*)", orientation_data)

                if roll_match and pitch_match and yaw_match:
                    roll = float(roll_match.group(1))
                    pitch = float(pitch_match.group(1))
                    yaw = float(yaw_match.group(1))
                    return roll, pitch, yaw
    except (ValueError, IndexError, AttributeError) as e:
        # Ignore parsing errors and continue
        pass
    return None


# Serial reading thread function
def serial_reader():
    """Thread function to continuously read serial data"""
    global last_data_time
    buffer = ""

    while running:
        try:
            if ser.in_waiting > 0:
                # Read raw bytes
                raw_bytes = ser.read(ser.in_waiting)

                # Try to decode, ignoring errors
                try:
                    text_data = raw_bytes.decode("utf-8", errors="ignore")
                    buffer += text_data

                    # Process complete lines (split by \n)
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        line = line.strip()

                        # Check if it contains orientation data
                        if (
                            line
                            and "ROLL:" in line
                            and "PITCH:" in line
                            and "YAW:" in line
                        ):
                            # Parse the data
                            result = parse_bno_data(line)
                            if result:
                                roll, pitch, yaw = result

                                # Put data in queue with timestamp
                                data_queue.put(
                                    {
                                        "roll": roll,
                                        "pitch": pitch,
                                        "yaw": yaw,
                                        "timestamp": time.time(),
                                    }
                                )
                                last_data_time = time.time()
                                # Uncomment for debugging:
                                # print(f"Parsed: Roll={roll:.2f}°, Pitch={pitch:.2f}°, Yaw={yaw:.2f}°")

                except Exception as e:
                    # If decoding fails, skip this data
                    continue

            time.sleep(0.01)  # Small delay to prevent excessive CPU usage
        except Exception as e:
            if running:  # Only print error if we're still running
                print(f"Serial read error: {e}")
            break


# Start serial reading thread
print("Starting serial reader thread...")
serial_thread = threading.Thread(target=serial_reader, daemon=True)
serial_thread.start()

# Wait a moment to see if we get data
print("Waiting for sensor data...")
time.sleep(3)

# Check if we've received any data
if time.time() - last_data_time < 5:
    print("✓ Sensor data received")
else:
    print("⚠ Warning: No data received from sensor yet")

# Set up the figure and subplots
fig = plt.figure(figsize=(15, 10))
fig.suptitle("BNO055 3D Orientation Visualization", fontsize=16)

# 3D point visualization
ax1 = fig.add_subplot(231, projection="3d")
ax1.set_xlim([-1, 1])
ax1.set_ylim([-1, 1])
ax1.set_zlim([-1, 1])
ax1.set_xlabel("X")
ax1.set_ylabel("Y")
ax1.set_zlabel("Z")
ax1.set_title("3D Orientation")

# Roll graph
ax2 = fig.add_subplot(232)
ax2.set_xlim([0, 100])
ax2.set_ylim([-180, 180])
ax2.set_xlabel("Sample")
ax2.set_ylabel("Roll (degrees)")
ax2.set_title("Roll vs Time")

# Pitch graph
ax3 = fig.add_subplot(233)
ax3.set_xlim([0, 100])
ax3.set_ylim([-180, 180])
ax3.set_xlabel("Sample")
ax3.set_ylabel("Pitch (degrees)")
ax3.set_title("Pitch vs Time")

# Yaw graph
ax4 = fig.add_subplot(234)
ax4.set_xlim([0, 100])
ax4.set_ylim([-180, 180])
ax4.set_xlabel("Sample")
ax4.set_ylabel("Yaw (degrees)")
ax4.set_title("Yaw vs Time")

# 3D trajectory plot
ax5 = fig.add_subplot(235, projection="3d")
ax5.set_xlim([-1, 1])
ax5.set_ylim([-1, 1])
ax5.set_zlim([-1, 1])
ax5.set_xlabel("X")
ax5.set_ylabel("Y")
ax5.set_zlabel("Z")
ax5.set_title("3D Trajectory")

# Data storage for graphs
max_points = 100
roll_data = []
pitch_data = []
yaw_data = []
x_data = []
y_data = []
z_data = []
sample_count = 0

# Statistics
data_count = 0
last_update_time = time.time()

print("Starting visualization... Move your BNO055 sensor to see changes")
print("Close the plot window to exit")


# Function to update the 3D point position based on orientation
def update_3d_point(roll, pitch, yaw):
    """Convert orientation to 3D point position"""
    # Convert degrees to radians
    roll_rad = math.radians(roll)
    pitch_rad = math.radians(pitch)
    yaw_rad = math.radians(yaw)

    # Calculate point position based on orientation
    x = math.sin(yaw_rad) * math.cos(pitch_rad)
    y = math.sin(pitch_rad)
    z = math.cos(yaw_rad) * math.cos(pitch_rad)

    return x, y, z


# Animation function
def animate(frame):
    global sample_count, data_count, last_update_time

    # Process all available data from queue
    updated = False
    while True:
        try:
            data = data_queue.get_nowait()
            roll = data["roll"]
            pitch = data["pitch"]
            yaw = data["yaw"]
            timestamp = data["timestamp"]

            # Update 3D point
            x, y, z = update_3d_point(roll, pitch, yaw)

            # Update data storage
            sample_count += 1
            data_count += 1
            roll_data.append(roll)
            pitch_data.append(pitch)
            yaw_data.append(yaw)
            x_data.append(x)
            y_data.append(y)
            z_data.append(z)

            # Keep only the last max_points
            if len(roll_data) > max_points:
                roll_data.pop(0)
                pitch_data.pop(0)
                yaw_data.pop(0)
                x_data.pop(0)
                y_data.pop(0)
                z_data.pop(0)

            updated = True

        except queue.Empty:
            break

    # Only update plots if we have new data
    if updated:
        # Update 3D point visualization
        ax1.clear()
        ax1.set_xlim([-1, 1])
        ax1.set_ylim([-1, 1])
        ax1.set_zlim([-1, 1])
        ax1.set_xlabel("X")
        ax1.set_ylabel("Y")
        ax1.set_zlabel("Z")
        ax1.set_title("3D Orientation")
        ax1.scatter([x], [y], [z], c="b", s=100)

        # Draw orientation axes
        ax1.quiver(0, 0, 0, x, y, z, color="r", length=0.5, arrow_length_ratio=0.1)

        # Create x-axis for graphs
        x_axis = list(
            range(max(0, sample_count - len(roll_data) + 1), sample_count + 1)
        )

        # Update roll graph
        ax2.clear()
        ax2.set_xlim([max(0, sample_count - max_points), sample_count + 10])
        ax2.set_ylim([-180, 180])
        ax2.set_xlabel("Sample")
        ax2.set_ylabel("Roll (degrees)")
        ax2.set_title("Roll vs Time")
        ax2.plot(x_axis, roll_data, "r-", linewidth=2)
        ax2.grid(True)

        # Update pitch graph
        ax3.clear()
        ax3.set_xlim([max(0, sample_count - max_points), sample_count + 10])
        ax3.set_ylim([-180, 180])
        ax3.set_xlabel("Sample")
        ax3.set_ylabel("Pitch (degrees)")
        ax3.set_title("Pitch vs Time")
        ax3.plot(x_axis, pitch_data, "g-", linewidth=2)
        ax3.grid(True)

        # Update yaw graph
        ax4.clear()
        ax4.set_xlim([max(0, sample_count - max_points), sample_count + 10])
        ax4.set_ylim([-180, 180])
        ax4.set_xlabel("Sample")
        ax4.set_ylabel("Yaw (degrees)")
        ax4.set_title("Yaw vs Time")
        ax4.plot(x_axis, yaw_data, "b-", linewidth=2)
        ax4.grid(True)

        # Update trajectory plot
        ax5.clear()
        ax5.set_xlim([-1, 1])
        ax5.set_ylim([-1, 1])
        ax5.set_zlim([-1, 1])
        ax5.set_xlabel("X")
        ax5.set_ylabel("Y")
        ax5.set_zlabel("Z")
        ax5.set_title("3D Trajectory")
        if len(x_data) > 1:
            ax5.plot(x_data, y_data, z_data, "b-", linewidth=1, alpha=0.5)
            ax5.scatter(
                x_data[-10:], y_data[-10:], z_data[-10:], c="r", s=30
            )  # Highlight recent points
        ax5.scatter([x], [y], [z], c="b", s=100)  # Current position

        # Update status
        last_update_time = time.time()

        # Print current values periodically (every 10 updates)
        if data_count % 10 == 0:
            print(
                f"Data points: {data_count} | Roll: {roll:.2f}°, Pitch: {pitch:.2f}°, Yaw: {yaw:.2f}°"
            )

    # Check if we haven't received data for a while (only warn if we previously had data)
    if data_count > 0 and time.time() - last_update_time > 5:
        print("⚠ Warning: No new data received for 5 seconds")


# Create animation
ani = animation.FuncAnimation(
    fig, animate, interval=50, blit=False, cache_frame_data=False
)


# Handle window close event
def on_close(event):
    global running
    running = False
    if ser.is_open:
        ser.close()
    print("Serial connection closed")


fig.canvas.mpl_connect("close_event", on_close)

# Show the plot
plt.tight_layout()
plt.show()

# Cleanup
running = False
if ser.is_open:
    ser.close()
print("Serial connection closed")
print(f"Total data points processed: {data_count}")
