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

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'py', 'js', 'ts', 'java', 'cpp', 'c', 'cs', 'php', 'rb', 'go', 'rs',
    'swift', 'kt', 'scala', 'r', 'm', 'sql', 'html', 'css', 'xml',
    'json', 'yaml', 'yml', 'sh', 'bash', 'ps1', 'bat', 'md', 'txt',
    'plsql', 'plsvc'  # PL/SQL extensions
}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with file upload form"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis - supports multiple files"""
    try:
        # Support both 'file' (single) and 'files' (multiple) for backward compatibility
        files = request.files.getlist('files')
        if not files or len(files) == 0:
            # Fallback to single file for backward compatibility
            single_file = request.files.get('file')
            if single_file and single_file.filename != '':
                files = [single_file]
            else:
                return jsonify({'error': 'No files provided'}), 400
        
        analyses = []
        code_contents = []
        reports = []
        
        for file in files:
            if file.filename == '':
                continue
            
            original_filename = file.filename
            file_ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'no extension'
            
            if not allowed_file(original_filename):
                # Skip invalid files but continue with others
                continue
            
            try:
                # Read file content
                content = file.read().decode('utf-8')
                filename = secure_filename(file.filename)
                
                # Analyze code
                analysis = analyzer.analyze_code(filename, content)
                
                # Store analysis and content for combined report
                analyses.append(analysis)
                code_contents.append(content)
                
            except UnicodeDecodeError:
                # Skip files with encoding issues but continue with others
                continue
            except Exception as e:
                # Log error but continue with other files
                print(f"Error analyzing {original_filename}: {str(e)}")
                continue
        
        if len(analyses) == 0:
            return jsonify({'error': 'No valid files were processed. Please check file types and encoding.'}), 400
        
        # For single file, generate individual report for backward compatibility
        if len(analyses) == 1:
            html_report = report_generator.generate_html_report(analyses[0], code_contents[0])
            import uuid
            report_id = str(uuid.uuid4())[:8]
            temp_filename = f"report_{report_id}.html"
            temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
            
            with open(temp_file_path, 'w', encoding='utf-8') as f:
                f.write(html_report)
            
            reports.append({
                'report_path': temp_filename,
                'filename': analyses[0].get('filename', 'file')
            })
            return jsonify({
                'success': True,
                'analysis': analyses[0],  # Single analysis for backward compatibility
                'analyses': analyses,  # Array of all analyses
                'report_path': reports[0]['report_path'],  # Single report path for backward compatibility
                'reports': reports  # Array of all reports
            })
        else:
            # Generate combined report for multiple files
            import uuid
            combined_report = report_generator.generate_combined_html_report(analyses, code_contents)
            report_id = str(uuid.uuid4())[:8]
            temp_filename = f"combined_report_{report_id}.html"
            temp_file_path = os.path.join(tempfile.gettempdir(), temp_filename)
            
            with open(temp_file_path, 'w', encoding='utf-8') as f:
                f.write(combined_report)
            
            return jsonify({
                'success': True,
                'analyses': analyses,
                'reports': [{
                    'report_path': temp_filename,
                    'filename': 'Combined Report',
                    'combined': True
                }],
                'combined_report_path': temp_filename  # Main report path for multiple files
            })
        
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
