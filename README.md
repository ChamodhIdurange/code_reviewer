# AI Code Analyzer

An intelligent code analysis tool powered by Azure OpenAI that reviews your code files and provides detailed feedback on best practices, including code comments, indentation, naming conventions, code structure, and security issues.

## Features

- **Multi-language Support**: Python, JavaScript, Java, C++, C#, Go, Rust, Swift, and more
- **Comprehensive Analysis**: 
  - Code Comments & Documentation
  - Indentation & Formatting
  - Naming Conventions
  - Code Structure & Best Practices
  - Security & Vulnerabilities
- **Beautiful Reports**: HTML reports with syntax highlighting and interactive features
- **Web Interface**: Modern, responsive web UI with drag-and-drop file upload
- **Azure OpenAI Integration**: Powered by GPT-4 for intelligent analysis

## Prerequisites

- Python 3.8 or higher
- Azure OpenAI Service access
- Azure subscription with OpenAI resource

## Installation

1. **Clone or download the project**
   ```bash
   cd "Code Analyzer"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Azure OpenAI credentials**
   - Copy `.env.example` to `.env`
   - Fill in your Azure OpenAI details:
   ```env
   AZURE_OPENAI_ENDPOINT=https://your-resource-name.openai.azure.com/
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_API_VERSION=2023-12-01-preview
   AZURE_OPENAI_DEPLOYMENT_NAME=your-deployment-name
   ```

## Azure OpenAI Setup

1. **Create Azure OpenAI Resource**
   - Go to [Azure Portal](https://portal.azure.com)
   - Create a new "Azure OpenAI" resource
   - Note the endpoint URL

2. **Deploy a Model**
   - In your Azure OpenAI resource, go to "Model deployments"
   - Deploy GPT-4 or GPT-3.5-turbo model
   - Note the deployment name

3. **Get API Key**
   - Go to "Keys and Endpoint" in your resource
   - Copy Key 1 or Key 2

## Usage

1. **Start the application**
   ```bash
   python app.py
   ```

2. **Open your browser**
   - Navigate to `http://localhost:5000`

3. **Upload and analyze code**
   - Drag and drop a code file or click to browse
   - Click "Analyze Code" to start the analysis
   - View the detailed HTML report

## Supported File Types

- **Python**: `.py`
- **JavaScript**: `.js`, `.ts`
- **Java**: `.java`
- **C/C++**: `.c`, `.cpp`
- **C#**: `.cs`
- **PHP**: `.php`
- **Ruby**: `.rb`
- **Go**: `.go`
- **Rust**: `.rs`
- **Swift**: `.swift`
- **Kotlin**: `.kt`
- **Scala**: `.scala`
- **R**: `.r`
- **SQL**: `.sql`
- **Web**: `.html`, `.css`, `.xml`
- **Data**: `.json`, `.yaml`, `.yml`
- **Scripts**: `.sh`, `.bash`, `.ps1`, `.bat`
- **Documentation**: `.md`, `.txt`

## API Endpoints

- `GET /` - Main web interface
- `POST /upload` - Upload and analyze code file
- `GET /report/<path>` - View generated HTML report
- `POST /api/analyze` - Direct API analysis (JSON)
- `GET /health` - Health check

## Example API Usage

```bash
# Analyze code via API
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def hello_world():\n    print(\"Hello, World!\")",
    "filename": "hello.py",
    "language": "Python"
  }'
```

## Configuration

### Environment Variables

- `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI endpoint URL
- `AZURE_OPENAI_API_KEY`: Your Azure OpenAI API key
- `AZURE_OPENAI_API_VERSION`: API version (default: 2023-12-01-preview)
- `AZURE_OPENAI_DEPLOYMENT_NAME`: Your deployed model name
- `FLASK_ENV`: Flask environment (development/production)
- `FLASK_DEBUG`: Enable debug mode (True/False)

### File Size Limits

- Maximum file size: 16MB
- Supported encodings: UTF-8

## Troubleshooting

### Common Issues

1. **"Missing environment variables" error**
   - Ensure all required environment variables are set in `.env`
   - Check that your Azure OpenAI credentials are correct

2. **"Analysis failed" error**
   - Verify your Azure OpenAI deployment is active
   - Check your API key permissions
   - Ensure the file is properly encoded (UTF-8)

3. **File upload issues**
   - Check file size (max 16MB)
   - Verify file extension is supported
   - Ensure file is not corrupted

### Debug Mode

Enable debug mode for detailed error messages:
```bash
export FLASK_DEBUG=True
python app.py
```

## Project Structure

```
Code Analyzer/
├── app.py                 # Main Flask application
├── code_analyzer.py       # Azure OpenAI integration
├── report_generator.py    # HTML report generation
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
├── static/
│   ├── style.css         # Web interface styles
│   └── script.js         # Frontend JavaScript
└── templates/
    ├── index.html        # Main upload page
    └── report.html       # Report display page
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
- Check the troubleshooting section above
- Verify your Azure OpenAI setup
- Ensure all dependencies are installed correctly

## Changelog

### Version 1.0.0
- Initial release
- Azure OpenAI integration
- Multi-language support
- HTML report generation
- Web interface
- API endpoints
