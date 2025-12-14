import subprocess
import time
import sys

def main():
    """Start both FastAPI and Streamlit servers"""
    print("🚀 Starting Coder Buddy servers...")
    
    try:
        # Start FastAPI server
        print("📡 Starting FastAPI server on http://localhost:8000")
        fastapi_process = subprocess.Popen(["uvicorn", "main:app", "--reload"])
        
        # Wait a moment for FastAPI to start
        time.sleep(2)
        
        # Start Streamlit server
        print("🎨 Starting Streamlit server on http://localhost:8501")
        streamlit_process = subprocess.Popen(["streamlit", "run", "app.py"])
        
        print("\n✅ Both servers are running!")
        print("📡 FastAPI API: http://localhost:8000")
        print("🎨 Streamlit UI: http://localhost:8501")
        print("\nPress ENTER to stop all servers...")
        
        # Wait for user input to stop
        input()
        
    except KeyboardInterrupt:
        print("\n⏹️ Stopping servers...")
    except Exception as e:
        print(f"❌ Error starting servers: {e}")
    finally:
        # Terminate both processes
        try:
            fastapi_process.terminate()
            streamlit_process.terminate()
            print("🛑 All servers stopped.")
        except:
            pass

if __name__ == "__main__":
    main()