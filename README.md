# Karaoke Generator

Remove vocals from YouTube videos to create karaoke tracks.

## Setup

### Prerequisites
You need ffmpeg installed on your system:

**Windows:**
1. Download from https://www.gyan.dev/ffmpeg/builds/
2. Extract and add to PATH, OR
3. Use chocolatey: `choco install ffmpeg`

**Mac:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg
```

### Backend
```bash
pip install -r requirements.txt
```

### Frontend
```bash
npm install
```

## Running

### Start Backend (Terminal 1)
```bash
uvicorn main:app --reload
```

### Start Frontend (Terminal 2)
```bash
npm start
```

The app will open at http://localhost:3000

## Usage

1. Paste a YouTube URL
2. Click "Generate Karaoke"
3. Wait for processing (may take a few minutes)
4. Download your karaoke track
