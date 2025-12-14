import streamlit as st
import requests
import time

# Configure Streamlit page
st.set_page_config(
    page_title="Coder Buddy",
    page_icon="🛠️",
    layout="centered"
)

# FastAPI backend URL
API_URL = "http://localhost:8000"

def main():
    """Main Streamlit application"""
    st.title("🛠️ Coder Buddy")
    st.markdown("**AI-powered coding assistant that generates complete projects**")
    
    # Input section
    st.subheader("Project Generation")
    prompt = st.text_area(
        "Enter your project prompt:",
        placeholder="e.g., Create a to-do list application using HTML, CSS, and JavaScript",
        height=100
    )
    
    # Generate button
    if st.button("🚀 Generate Project", type="primary", use_container_width=True):
        if not prompt.strip():
            st.error("Please enter a project prompt")
            return
        
        # Show progress
        with st.spinner("Generating your project... This may take a few minutes."):
            try:
                # Call FastAPI backend
                response = requests.post(
                    f"{API_URL}/generate",
                    json={"prompt": prompt.strip()},
                    timeout=300  # 5 minute timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result["success"]:
                        st.success("✅ Project generated successfully!")
                        
                        # Store project ID in session state
                        st.session_state.project_id = result["project_id"]
                        st.session_state.generated = True
                        
                        # Show download button
                        st.rerun()
                    else:
                        st.error(f"Generation failed: {result['message']}")
                else:
                    st.error(f"API Error: {response.status_code} - {response.text}")
                    
            except requests.exceptions.Timeout:
                st.error("⏰ Request timed out. The project might be too complex.")
            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot connect to the backend. Make sure the FastAPI server is running.")
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")
    
    # Download section (only show if project was generated)
    if st.session_state.get("generated", False) and st.session_state.get("project_id"):
        st.subheader("Download Project")
        st.info("Your project has been generated successfully!")
        
        if st.button("📥 Download ZIP", type="secondary", use_container_width=True):
            try:
                # Get download URL
                download_url = f"{API_URL}/download/{st.session_state.project_id}"
                
                # Create download link
                st.markdown(f"[Click here to download your project]({download_url})")
                st.success("Download link generated! Click the link above to download your project.")
                
            except Exception as e:
                st.error(f"Download failed: {str(e)}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "Built with ❤️ using [LangGraph](https://github.com/langchain-ai/langgraph), "
        "[FastAPI](https://fastapi.tiangolo.com/), and [Streamlit](https://streamlit.io/)"
    )

if __name__ == "__main__":
    main()