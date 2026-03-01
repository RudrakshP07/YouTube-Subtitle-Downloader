from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from pathlib import Path
import json
from datetime import datetime
import traceback

# YouTube subtitle libraries
try:
    from yt_dlp import YoutubeDL
except ImportError:
    YoutubeDL = None

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path('/tmp/subtitles')
UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

def parse_subtitle_data(subtitle_data):
    """
    Parse VTT or SRT subtitle data and format with timestamps
    """
    lines = subtitle_data.strip().split('\n')
    subtitles = []
    
    current_timing = None
    current_text = []
    
    for line in lines:
        line = line.strip()
        
        if not line:
            if current_timing and current_text:
                subtitles.append({
                    'timing': current_timing,
                    'text': ' '.join(current_text)
                })
                current_timing = None
                current_text = []
            continue
        
        # Check if line is a timestamp (SRT or VTT format)
        if '-->' in line or '=>' in line:
            current_timing = line
        elif current_timing and line and not line.startswith('WEBVTT') and not line.startswith('NOTE'):
            current_text.append(line)
    
    # Don't forget the last subtitle
    if current_timing and current_text:
        subtitles.append({
            'timing': current_timing,
            'text': ' '.join(current_text)
        })
    
    return subtitles

def get_video_title(url):
    """
    Extract video title from YouTube URL
    """
    if not YoutubeDL:
        return "subtitle"
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'skip_download': True,
        }
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info.get('title', 'subtitle')
    except Exception as e:
        print(f"Error getting video title: {e}")
        return "subtitle"

def download_subtitles(url, lang='en'):
    """
    Download subtitles from YouTube video
    Returns the subtitle text and video title
    """
    if not YoutubeDL:
        return None, None, "yt-dlp not installed"
    
    try:
        ydl_opts = {
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': [lang],
            'subtitlesformat': 'vtt',
            'skip_download': True,
            'quiet': True,
            'no_warnings': True,
            'outtmpl': str(UPLOAD_FOLDER / '%(id)s'),
        }
        
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            video_id = info.get('id')
            video_title = info.get('title', 'subtitle')
            
            # Look for downloaded subtitle file
            subtitle_file = UPLOAD_FOLDER / f"{video_id}.{lang}.vtt"
            
            if subtitle_file.exists():
                with open(subtitle_file, 'r', encoding='utf-8') as f:
                    subtitle_text = f.read()
                # Clean up
                subtitle_file.unlink()
                return subtitle_text, video_title, None
            
            # Try auto-generated subtitles if manual not found
            auto_subtitle_file = UPLOAD_FOLDER / f"{video_id}.en.vtt"
            if auto_subtitle_file.exists():
                with open(auto_subtitle_file, 'r', encoding='utf-8') as f:
                    subtitle_text = f.read()
                auto_subtitle_file.unlink()
                return subtitle_text, video_title, None
            
            return None, video_title, "No subtitles found"
    
    except Exception as e:
        error_msg = str(e)
        return None, None, error_msg

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/download-subtitles', methods=['POST'])
def download_subtitles_endpoint():
    """
    API endpoint to download and process YouTube subtitles
    Expected JSON: {"url": "...", "language": "en"}
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        url = data.get('url', '').strip()
        language = data.get('language', 'en').strip()
        
        if not url:
            return jsonify({'error': 'YouTube URL is required'}), 400
        
        # Validate URL
        if 'youtube.com' not in url and 'youtu.be' not in url:
            return jsonify({'error': 'Invalid YouTube URL'}), 400
        
        # Download subtitles
        subtitle_text, video_title, error = download_subtitles(url, language)
        
        if error:
            return jsonify({'error': error}), 400
        
        if not subtitle_text:
            return jsonify({'error': 'No subtitles available for this video'}), 400
        
        # Parse subtitles
        parsed_subtitles = parse_subtitle_data(subtitle_text)
        
        if not parsed_subtitles:
            return jsonify({'error': 'Could not parse subtitle data'}), 400
        
        # Generate clean filename
        clean_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
        clean_title = clean_title.replace(' ', '_')
        
        # Create output text with timestamps
        output_lines = [f"Video: {video_title}", f"Downloaded: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "", "=" * 80, ""]
        
        for subtitle in parsed_subtitles:
            output_lines.append(f"[{subtitle['timing']}]")
            output_lines.append(subtitle['text'])
            output_lines.append("")
        
        output_text = '\n'.join(output_lines)
        
        # Save to file
        filename = f"{clean_title}.txt"
        filepath = UPLOAD_FOLDER / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(output_text)
        
        return jsonify({
            'success': True,
            'video_title': video_title,
            'filename': filename,
            'subtitle_count': len(parsed_subtitles),
            'subtitles': parsed_subtitles[:50],  # Return first 50 for preview
            'total_subtitles': len(parsed_subtitles)
        })
    
    except Exception as e:
        error_trace = traceback.format_exc()
        print(error_trace)
        return jsonify({
            'error': f'Server error: {str(e)}',
            'trace': error_trace
        }), 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """
    Download the generated subtitle file
    """
    try:
        filepath = UPLOAD_FOLDER / filename
        
        # Security check - prevent directory traversal
        if '..' in filename or '/' in filename:
            return jsonify({'error': 'Invalid filename'}), 400
        
        if not filepath.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/plain'
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/available-languages', methods=['GET'])
def available_languages():
    """Return list of available subtitle languages"""
    languages = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese',
        'ar': 'Arabic',
        'hi': 'Hindi',
    }
    return jsonify(languages)

@app.route('/', methods=['GET'])
def index():
    """Serve the frontend HTML"""
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
