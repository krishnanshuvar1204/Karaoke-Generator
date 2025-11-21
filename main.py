from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import subprocess
import os
import shutil
from pathlib import Path
import uuid

# Set torchaudio backend to soundfile to avoid torchcodec dependency
os.environ['TORCHAUDIO_BACKEND'] = 'soundfile'

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
Path("public/downloads").mkdir(parents=True, exist_ok=True)
Path("temp").mkdir(exist_ok=True)

app.mount("/downloads", StaticFiles(directory="public/downloads"), name="downloads")

# Find ffmpeg path
def find_ffmpeg():
    # Try system PATH first
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return "ffmpeg"
    except:
        pass
    
    # Try common Windows winget location
    import glob
    winget_paths = glob.glob(os.path.expandvars(
        r"$LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\ffmpeg.exe"
    ), recursive=True)
    if winget_paths:
        return winget_paths[0]
    
    return None

FFMPEG_PATH = find_ffmpeg()

if not FFMPEG_PATH:
    print("\n" + "="*60)
    print("WARNING: ffmpeg is not installed!")
    print("Please install ffmpeg to use this application.")
    print("\nWindows: winget install Gyan.FFmpeg")
    print("Mac: brew install ffmpeg")
    print("Linux: sudo apt install ffmpeg")
    print("="*60 + "\n")

class GenerateRequest(BaseModel):
    youtubeUrl: str

@app.post("/api/generate")
async def generate_karaoke(request: GenerateRequest):
    # Check ffmpeg first
    if not FFMPEG_PATH:
        raise HTTPException(
            status_code=500, 
            detail="ffmpeg is not installed. Please install ffmpeg and restart the server."
        )
    
    job_id = str(uuid.uuid4())
    temp_dir = f"temp/{job_id}"
    os.makedirs(temp_dir, exist_ok=True)
    
    try:
        # Download audio with yt-dlp
        audio_path = f"{temp_dir}/audio.wav"
        
        # Get ffmpeg directory for yt-dlp
        ffmpeg_dir = os.path.dirname(FFMPEG_PATH) if FFMPEG_PATH != "ffmpeg" else None
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'wav',
            }],
            'outtmpl': f'{temp_dir}/audio',
            'noplaylist': True,  # Only download single video, not playlist
            'quiet': False,
            'no_warnings': False,
        }
        
        if ffmpeg_dir:
            ydl_opts['ffmpeg_location'] = ffmpeg_dir
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([request.youtubeUrl])
        
        # Run Demucs for vocal separation
        # Pass environment variables to subprocess
        env = os.environ.copy()
        env['TORCHAUDIO_BACKEND'] = 'soundfile'
        
        subprocess.run([
            "demucs",
            "--two-stems=vocals",
            "-o", temp_dir,
            audio_path
        ], check=True, env=env)
        
        # Find the no_vocals file
        separated_dir = Path(temp_dir) / "htdemucs" / "audio"
        no_vocals = separated_dir / "no_vocals.wav"
        
        if not no_vocals.exists():
            raise HTTPException(status_code=500, detail="Vocal separation failed")
        
        # Copy to public downloads
        output_filename = f"karaoke_{job_id}.wav"
        output_path = f"public/downloads/{output_filename}"
        shutil.copy(no_vocals, output_path)
        
        # Cleanup temp files
        shutil.rmtree(temp_dir)
        
        return {"downloadUrl": f"/downloads/{output_filename}"}
    
    except Exception as e:
        # Cleanup on error
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "Karaoke Generator API"}
