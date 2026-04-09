#!/usr/bin/env python3
"""
Mission Control System Startup Script
Starts both the AI Control Service and the React frontend
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("=" * 60)
    print("Mission Control System Startup")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("package.json").exists():
        print("✗ Please run this script from the project root directory")
        return False
    
    # Check if backend directory exists
    if not Path("backend").exists():
        print("✗ Backend directory not found")
        return False
    
    # Check if AI model exists
    model_path = Path("AI models/CubeSat/cubesat_sac_model.zip")
    if not model_path.exists():
        print("⚠ AI model not found - AI control will be disabled")
        print(f"  Expected: {model_path}")
    
    print("✓ Requirements check completed")
    return True

def start_ai_service():
    """Start the AI Control Service"""
    print("\n" + "=" * 40)
    print("Starting AI Control Service...")
    print("=" * 40)
    
    try:
        # Change to backend directory
        os.chdir("backend")
        
        # Start the AI service
        process = subprocess.Popen([
            sys.executable, "start_service.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        # Monitor output
        for line in iter(process.stdout.readline, ''):
            print(f"[AI Service] {line.strip()}")
            if "Mission Control Service started" in line:
                print("✓ AI Control Service is running")
                break
        
        return process
        
    except Exception as e:
        print(f"✗ Failed to start AI Control Service: {e}")
        return None

def start_frontend():
    """Start the React frontend"""
    print("\n" + "=" * 40)
    print("Starting React Frontend...")
    print("=" * 40)
    
    try:
        # Change back to project root
        os.chdir("..")
        
        # Start the React development server
        process = subprocess.Popen([
            "npm", "run", "dev"
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        
        # Monitor output
        for line in iter(process.stdout.readline, ''):
            print(f"[Frontend] {line.strip()}")
            if "Local:" in line and "http://localhost:" in line:
                print("✓ React frontend is running")
                # Extract URL and open browser
                url = line.split("Local:")[1].strip()
                print(f"Opening browser to: {url}")
                webbrowser.open(url)
                break
        
        return process
        
    except Exception as e:
        print(f"✗ Failed to start React frontend: {e}")
        return None

def main():
    """Main startup function"""
    if not check_requirements():
        sys.exit(1)
    
    ai_process = None
    frontend_process = None
    
    try:
        # Start AI Control Service
        ai_process = start_ai_service()
        if not ai_process:
            print("✗ Failed to start AI Control Service")
            sys.exit(1)
        
        # Wait a moment for AI service to initialize
        time.sleep(3)
        
        # Start React frontend
        frontend_process = start_frontend()
        if not frontend_process:
            print("✗ Failed to start React frontend")
            sys.exit(1)
        
        print("\n" + "=" * 60)
        print("Mission Control System Started Successfully!")
        print("=" * 60)
        print("✓ AI Control Service: ws://localhost:8765")
        print("✓ React Frontend: http://localhost:5173")
        print("✓ BNO055 Sensor: COM8 (if connected)")
        print("\nPress Ctrl+C to stop all services")
        
        # Wait for processes
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nShutting down Mission Control System...")
            
    except KeyboardInterrupt:
        print("\n\nShutting down Mission Control System...")
        
    finally:
        # Cleanup processes
        if ai_process:
            print("Stopping AI Control Service...")
            ai_process.terminate()
            ai_process.wait()
            
        if frontend_process:
            print("Stopping React frontend...")
            frontend_process.terminate()
            frontend_process.wait()
            
        print("✓ Mission Control System stopped")

if __name__ == "__main__":
    main()
