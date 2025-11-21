import React, { useState } from 'react';
import './App.css';

function App() {
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [downloadUrl, setDownloadUrl] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setDownloadUrl('');

    try {
      // Create an AbortController with a 10 minute timeout
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 600000); // 10 minutes

      const response = await fetch('/api/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ youtubeUrl }),
        signal: controller.signal,
      });

      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to generate karaoke track');
      }

      const data = await response.json();
      setDownloadUrl(data.downloadUrl);
    } catch (err) {
      if (err.name === 'AbortError') {
        setError('Request timed out. Please try again with a shorter video.');
      } else {
        setError(err.message);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <h1>🎤 Karaoke Generator</h1>
        <p>Remove vocals from any YouTube video</p>

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Paste YouTube URL here..."
            value={youtubeUrl}
            onChange={(e) => setYoutubeUrl(e.target.value)}
            disabled={loading}
            required
          />
          <button type="submit" disabled={loading || !youtubeUrl}>
            {loading ? 'Processing...' : 'Generate Karaoke'}
          </button>
        </form>

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Processing your track... This may take a few minutes.</p>
          </div>
        )}

        {error && (
          <div className="error">
            <p>❌ {error}</p>
          </div>
        )}

        {downloadUrl && (
          <div className="success">
            <p>✅ Your karaoke track is ready!</p>
            <a href={downloadUrl} download className="download-btn">
              Download Karaoke Track
            </a>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
