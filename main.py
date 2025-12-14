import os
import zipfile
import tempfile
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agent.graph import agent
from agent.tools import PROJECT_ROOT, init_project_root

app = FastAPI(title="Coder Buddy API", description="AI-powered coding assistant")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    prompt: str

class GenerateResponse(BaseModel):
    success: bool
    message: str
    project_id: str = None

@app.post("/generate", response_model=GenerateResponse)
async def generate_project(request: GenerateRequest):
    """Generate a project based on the user prompt using the agent workflow"""
    import logging
    import time
    
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"Starting project generation for prompt: {request.prompt[:100]}...")
        
        # Initialize project root
        logger.info("Initializing project root...")
        init_project_root()
        
        # Create a unique project ID based on timestamp
        project_id = f"project_{int(time.time())}"
        logger.info(f"Generated project ID: {project_id}")
        
        # Use the agent workflow for intelligent project generation
        logger.info("Starting agent workflow...")
        start_time = time.time()
        
        result = agent.invoke(
            {"user_prompt": request.prompt},
            {"recursion_limit": 50}  # Reasonable limit to prevent infinite loops
        )
        
        end_time = time.time()
        logger.info(f"Agent workflow completed in {end_time - start_time:.2f} seconds")
        logger.info(f"Agent result status: {result.get('status', 'Unknown')}")
        
        # Check if generation was successful
        if result.get("status") == "DONE":
            coder_state = result.get("coder_state")
            if coder_state and coder_state.task_plan:
                plan = coder_state.task_plan.plan
                logger.info(f"✅ Successfully generated project: {plan.name}")
                logger.info(f"📁 Files created: {len(coder_state.task_plan.implementation_steps)}")
                
                return GenerateResponse(
                    success=True,
                    message=f"Project '{plan.name}' generated successfully with {len(coder_state.task_plan.implementation_steps)} files",
                    project_id=project_id
                )
            else:
                raise ValueError("Agent completed but no valid project state found")
        else:
            raise ValueError(f"Agent workflow did not complete successfully. Status: {result.get('status', 'Unknown')}")
        
    except Exception as e:
        logger.error(f"Generation failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")



@app.get("/download/{project_id}")
async def download_project(project_id: str):
    """Download the generated project as a zip file"""
    try:
        # Create a temporary zip file
        temp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(temp_dir, f"{project_id}.zip")
        
        # Create zip file with all generated files
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(PROJECT_ROOT):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, PROJECT_ROOT)
                    zipf.write(file_path, arcname)
        
        return FileResponse(
            zip_path,
            media_type='application/zip',
            filename=f"{project_id}.zip"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)