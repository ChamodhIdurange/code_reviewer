// File upload and analysis functionality
class CodeAnalyzerApp {
    constructor() {
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.fileInfo = document.getElementById('fileInfo');
        this.fileName = document.getElementById('fileName');
        this.fileSize = document.getElementById('fileSize');
        this.removeFile = document.getElementById('removeFile');
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        this.resultsSummary = document.getElementById('resultsSummary');
        this.viewReportBtn = document.getElementById('viewReportBtn');
        this.progressFill = document.getElementById('progressFill');
        
        this.selectedFile = null;
        this.init();
    }
    
    init() {
        this.setupEventListeners();
    }
    
    setupEventListeners() {
        // Upload area click
        this.uploadArea.addEventListener('click', () => {
            this.fileInput.click();
        });
        
        // File input change
        this.fileInput.addEventListener('change', (e) => {
            this.handleFileSelect(e.target.files[0]);
        });
        
        // Drag and drop
        this.uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.uploadArea.classList.add('dragover');
        });
        
        this.uploadArea.addEventListener('dragleave', () => {
            this.uploadArea.classList.remove('dragover');
        });
        
        this.uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            this.uploadArea.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            this.handleFileSelect(file);
        });
        
        // Remove file
        this.removeFile.addEventListener('click', () => {
            this.clearFile();
        });
        
        // Analyze button
        this.analyzeBtn.addEventListener('click', () => {
            this.analyzeCode();
        });
        
        // View report button
        this.viewReportBtn.addEventListener('click', () => {
            this.viewReport();
        });
    }
    
    handleFileSelect(file) {
        if (!file) return;
        
        // Validate file type
        const allowedTypes = [
            'text/plain', 'text/x-python', 'text/javascript', 'text/x-java-source',
            'text/x-c', 'text/x-c++', 'text/x-csharp', 'text/x-php', 'text/x-ruby',
            'text/x-go', 'text/x-rust', 'text/x-swift', 'text/x-kotlin',
            // PL/SQL may not have a standardized MIME; include a common guess
            'text/x-plsql', 'application/sql',
            'text/x-scala', 'text/x-r', 'text/x-sql', 'text/html', 'text/css',
            'text/xml', 'application/json', 'text/x-yaml', 'application/x-yaml',
            'text/x-shellscript', 'text/x-powershell', 'text/markdown'
        ];
        
        const fileExtension = file.name.split('.').pop().toLowerCase();
        const allowedExtensions = [
            'py', 'js', 'ts', 'java', 'cpp', 'c', 'cs', 'php', 'rb', 'go', 'rs',
            'swift', 'kt', 'scala', 'r', 'm', 'sql', 'html', 'css', 'xml',
            'json', 'yaml', 'yml', 'sh', 'bash', 'ps1', 'bat', 'md', 'txt',
            // PL/SQL extension
            'plsql'
        ];
        
        if (!allowedExtensions.includes(fileExtension)) {
            this.showError('File type not supported. Please upload a code file.');
            return;
        }
        
        // Validate file size (16MB max)
        if (file.size > 16 * 1024 * 1024) {
            this.showError('File too large. Maximum size is 16MB.');
            return;
        }
        
        this.selectedFile = file;
        this.displayFileInfo(file);
        this.analyzeBtn.disabled = false;
    }
    
    displayFileInfo(file) {
        this.fileName.textContent = file.name;
        this.fileSize.textContent = this.formatFileSize(file.size);
        this.fileInfo.style.display = 'block';
        this.fileInfo.classList.add('slide-up');
    }
    
    clearFile() {
        this.selectedFile = null;
        this.fileInput.value = '';
        this.fileInfo.style.display = 'none';
        this.analyzeBtn.disabled = true;
        this.hideResults();
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    async analyzeCode() {
        if (!this.selectedFile) return;
        
        this.showLoading();
        
        const formData = new FormData();
        formData.append('file', this.selectedFile);
        
        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showResults(result.analysis);
                this.reportPath = result.report_path;
            } else {
                this.showError(result.error || 'Analysis failed');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showError('Network error. Please try again.');
        } finally {
            this.hideLoading();
        }
    }
    
    showLoading() {
        this.loadingSection.style.display = 'block';
        this.loadingSection.classList.add('fade-in');
        
        // Simulate progress
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            this.progressFill.style.width = progress + '%';
        }, 200);
        
        this.progressInterval = interval;
    }
    
    hideLoading() {
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
        }
        this.progressFill.style.width = '100%';
        
        setTimeout(() => {
            this.loadingSection.style.display = 'none';
        }, 500);
    }
    
    showResults(analysis) {
        this.resultsSummary.innerHTML = this.generateSummaryHTML(analysis);
        this.resultsSection.style.display = 'block';
        this.resultsSection.classList.add('fade-in');
        
        // Scroll to results
        this.resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    generateSummaryHTML(analysis) {
        const summary = analysis.summary || {};
        const score = analysis.overall_score || 0;
        const scoreClass = this.getScoreClass(score);
        
        return `
            <div class="summary-card score">
                <div class="summary-number summary-score ${scoreClass}">${score}</div>
                <div class="summary-label">Overall Score</div>
            </div>
            <div class="summary-card total">
                <div class="summary-number">${summary.total_issues || 0}</div>
                <div class="summary-label">Total Issues</div>
            </div>
            <div class="summary-card high">
                <div class="summary-number">${summary.high_severity || 0}</div>
                <div class="summary-label">High Severity</div>
            </div>
            <div class="summary-card medium">
                <div class="summary-number">${summary.medium_severity || 0}</div>
                <div class="summary-label">Medium Severity</div>
            </div>
            <div class="summary-card low">
                <div class="summary-number">${summary.low_severity || 0}</div>
                <div class="summary-label">Low Severity</div>
            </div>
        `;
    }
    
    getScoreClass(score) {
        if (score >= 80) return 'excellent';
        if (score >= 60) return 'good';
        if (score >= 40) return 'fair';
        return 'poor';
    }
    
    hideResults() {
        this.resultsSection.style.display = 'none';
    }
    
    viewReport() {
        if (this.reportPath) {
            window.open(`/report/${encodeURIComponent(this.reportPath)}`, '_blank');
        }
    }
    
    showError(message) {
        // Create error notification
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-notification';
        errorDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #dc3545;
            color: white;
            padding: 15px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            z-index: 1000;
            max-width: 400px;
            animation: slideInRight 0.3s ease-out;
        `;
        errorDiv.innerHTML = `
            <div style="display: flex; align-items: center; gap: 10px;">
                <i class="fas fa-exclamation-triangle"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" style="background: none; border: none; color: white; cursor: pointer; margin-left: auto;">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(errorDiv);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new CodeAnalyzerApp();
});

// Add CSS for error notification animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);
