from flask import Flask, request, render_template, jsonify, send_file
import os
import tempfile
from werkzeug.utils import secure_filename
from code_analyzer import CodeAnalyzer
from report_generator import ReportGenerator
import json

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize components
analyzer = CodeAnalyzer()
report_generator = ReportGenerator()

# Allowed file extensions - only PL/SQL files
ALLOWED_EXTENSIONS = {'plsql'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with file upload form"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Debug: Check what filename we're receiving
        original_filename = file.filename
        file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'no extension'
        
        if not allowed_file(original_filename):
            return jsonify({
                'error': 'File type not supported',
                'debug': {
                    'filename': original_filename,
                    'extension': file_ext,
                    'allowed_extensions': list(ALLOWED_EXTENSIONS)
                }
            }), 400
        
        # Read file content
        content = file.read().decode('utf-8')
        filename = secure_filename(file.filename)
        
        # Analyze code
        analysis = analyzer.analyze_code(filename, content)
        
        # Generate HTML report
        html_report = report_generator.generate_html_report(analysis, content)
        
        # Save report to temporary file with a simpler name
        import uuid
        report_id = str(uuid.uuid4())[:8]
        temp_filename = f"report_{report_id}.html"
        temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
        
        with open(temp_file_path, 'w', encoding='utf-8') as f:
            f.write(html_report)
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'report_path': temp_filename,  # Return just the filename, not full path
            'filename': filename
        })
        
    except UnicodeDecodeError:
        return jsonify({'error': 'File encoding not supported. Please use UTF-8 encoded files.'}), 400
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/report/<report_filename>')
def view_report(report_filename):
    """Serve the generated HTML report"""
    try:
        # Construct the full path to the temporary file
        temp_file_path = os.path.join(tempfile.gettempdir(), report_filename)
        
        # Check if file exists
        if os.path.exists(temp_file_path):
            return send_file(temp_file_path, as_attachment=False, mimetype='text/html')
        else:
            return jsonify({'error': f'Report not found: {report_filename}'}), 404
    except Exception as e:
        return jsonify({'error': f'Error serving report: {str(e)}'}), 500

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for direct code analysis"""
    try:
        data = request.get_json()
        if not data or 'code' not in data:
            return jsonify({'error': 'Code content required'}), 400
        
        code = data['code']
        # filename = data.get('filename', 'code.py')
        filename = data.get('filename', 'code.plsql')
        language = data.get('language', None)
        
        # Analyze code
        analysis = analyzer.analyze_code(filename, code)
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Code Analyzer',
        'version': '1.0.0'
    })

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Check if required environment variables are set
    required_vars = [
        'AZURE_OPENAI_ENDPOINT',
        'AZURE_OPENAI_API_KEY',
        'AZURE_OPENAI_DEPLOYMENT_NAME'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Warning: Missing environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your .env file or environment")
    
    app.run(debug=True, host='0.0.0.0', port=5004)
