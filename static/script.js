// File upload and analysis functionality
class CodeAnalyzerApp {
    constructor() {
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.fileInfo = document.getElementById('fileInfo');
        this.filesList = document.getElementById('filesList');
        this.analyzeBtn = document.getElementById('analyzeBtn');
        this.loadingSection = document.getElementById('loadingSection');
        this.resultsSection = document.getElementById('resultsSection');
        this.resultsSummary = document.getElementById('resultsSummary');
        this.viewReportBtn = document.getElementById('viewReportBtn');
        this.progressFill = document.getElementById('progressFill');
        
        this.selectedFiles = new Map(); // Map to store files with unique IDs
        this.fileCounter = 0;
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
            this.handleFilesSelect(Array.from(e.target.files));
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
            const files = Array.from(e.dataTransfer.files);
            this.handleFilesSelect(files);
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
    
    handleFilesSelect(files) {
        if (!files || files.length === 0) return;
        
        const allowedExtensions = [
            'py', 'js', 'ts', 'java', 'cpp', 'c', 'cs', 'php', 'rb', 'go', 'rs',
            'swift', 'kt', 'scala', 'r', 'm', 'sql', 'html', 'css', 'xml',
            'json', 'yaml', 'yml', 'sh', 'bash', 'ps1', 'bat', 'md', 'txt',
            // PL/SQL extension
            'plsql', 'plsvc'
        ];
        
        let addedCount = 0;
        let skippedCount = 0;
        
        files.forEach(file => {
            const fileExtension = file.name.split('.').pop().toLowerCase();
            
            // Validate file type
            if (!allowedExtensions.includes(fileExtension)) {
                skippedCount++;
                return;
            }
            
            // Validate file size (16MB max)
            if (file.size > 16 * 1024 * 1024) {
                skippedCount++;
                return;
            }
            
            // Generate unique ID for this file
            const fileId = `file_${this.fileCounter++}`;
            this.selectedFiles.set(fileId, file);
            addedCount++;
        });
        
        if (addedCount === 0) {
            if (skippedCount > 0) {
                this.showError('No valid files were selected. Please select code files under 16MB.');
            }
            return;
        }
        
        if (skippedCount > 0) {
            this.showError(`${skippedCount} file(s) were skipped due to invalid type or size.`);
        }
        
        this.displayFilesInfo();
        this.analyzeBtn.disabled = false;
    }
    
    displayFilesInfo() {
        if (this.selectedFiles.size === 0) {
            this.fileInfo.style.display = 'none';
            return;
        }
        
        this.filesList.innerHTML = '';
        
        this.selectedFiles.forEach((file, fileId) => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-details';
            fileItem.innerHTML = `
                <i class="fas fa-file-code file-icon"></i>
                <div class="file-text">
                    <div class="file-name">${file.name}</div>
                    <div class="file-size">${this.formatFileSize(file.size)}</div>
                </div>
                <button class="remove-file" data-file-id="${fileId}">
                    <i class="fas fa-times"></i>
                </button>
            `;
            
            // Add remove event listener
            const removeBtn = fileItem.querySelector('.remove-file');
            removeBtn.addEventListener('click', () => {
                this.removeFile(fileId);
            });
            
            this.filesList.appendChild(fileItem);
        });
        
        this.fileInfo.style.display = 'block';
        this.fileInfo.classList.add('slide-up');
    }
    
    removeFile(fileId) {
        this.selectedFiles.delete(fileId);
        if (this.selectedFiles.size === 0) {
            this.clearFiles();
        } else {
            this.displayFilesInfo();
        }
    }
    
    clearFiles() {
        this.selectedFiles.clear();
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
        if (this.selectedFiles.size === 0) return;
        
        this.showLoading();
        
        const formData = new FormData();
        // Append all files
        this.selectedFiles.forEach((file) => {
            formData.append('files', file);
        });
        
        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Handle both single file (backward compatibility) and multiple files
                const analyses = result.analyses || (result.analysis ? [result.analysis] : []);
                const reports = result.reports || (result.report_path ? [{'report_path': result.report_path}] : []);
                
                // Use combined report path if available (for multiple files)
                if (result.combined_report_path && reports.length > 0) {
                    reports[0].report_path = result.combined_report_path;
                }
                
                this.showResults(analyses, reports);
                this.reports = reports;
                // Keep for backward compatibility
                this.reportPath = result.report_path || result.combined_report_path;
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
    
    showResults(analyses, reports) {
        this.resultsSummary.innerHTML = this.generateSummaryHTML(analyses, reports);
        this.resultsSection.style.display = 'block';
        this.resultsSection.classList.add('fade-in');
        
        // Scroll to results
        this.resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
    
    generateSummaryHTML(analyses, reports) {
        // Calculate aggregate statistics
        let totalIssues = 0;
        let totalHigh = 0;
        let totalMedium = 0;
        let totalLow = 0;
        let totalScore = 0;
        let fileCount = analyses.length;
        
        analyses.forEach(analysis => {
            const summary = analysis.summary || {};
            totalIssues += summary.total_issues || 0;
            totalHigh += summary.high_severity || 0;
            totalMedium += summary.medium_severity || 0;
            totalLow += summary.low_severity || 0;
            totalScore += analysis.overall_score || 0;
        });
        
        const avgScore = fileCount > 0 ? Math.round(totalScore / fileCount) : 0;
        const scoreClass = this.getScoreClass(avgScore);
        
        let html = `
            <div class="summary-card score">
                <div class="summary-number summary-score ${scoreClass}">${avgScore}</div>
                <div class="summary-label">Average Score</div>
            </div>
            <div class="summary-card total">
                <div class="summary-number">${totalIssues}</div>
                <div class="summary-label">Total Issues</div>
            </div>
            <div class="summary-card high">
                <div class="summary-number">${totalHigh}</div>
                <div class="summary-label">High Severity</div>
            </div>
            <div class="summary-card medium">
                <div class="summary-number">${totalMedium}</div>
                <div class="summary-label">Medium Severity</div>
            </div>
            <div class="summary-card low">
                <div class="summary-number">${totalLow}</div>
                <div class="summary-label">Low Severity</div>
            </div>
            <div class="summary-card files">
                <div class="summary-number">${fileCount}</div>
                <div class="summary-label">Files Analyzed</div>
            </div>
        `;
        
        // Add file-by-file breakdown
        if (fileCount > 1) {
            html += '<div style="grid-column: 1 / -1; margin-top: 20px; padding-top: 20px; border-top: 2px solid #e9ecef;">';
            html += '<h4 style="margin-bottom: 15px; color: #495057;">File-by-File Results</h4>';
            html += '<div style="display: grid; gap: 15px;">';
            
            analyses.forEach((analysis, index) => {
                const summary = analysis.summary || {};
                const score = analysis.overall_score || 0;
                const filename = analysis.filename || `File ${index + 1}`;
                const reportPath = reports[index]?.report_path;
                
                html += `
                    <div class="file-result-item" style="background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                            <div>
                                <strong style="color: #495057;">${filename}</strong>
                                <span style="color: #6c757d; font-size: 0.9em; margin-left: 10px;">${analysis.language || 'Unknown'}</span>
                            </div>
                            ${reportPath ? `<button class="view-file-report-btn" data-report-path="${reportPath}" style="background: #667eea; color: white; border: none; padding: 6px 12px; border-radius: 4px; cursor: pointer; font-size: 0.9em;">
                                <i class="fas fa-eye"></i> View Report
                            </button>` : ''}
                        </div>
                        <div style="display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin-top: 10px;">
                            <div style="text-align: center;">
                                <div style="font-weight: bold; color: #667eea;">${score}</div>
                                <div style="font-size: 0.8em; color: #6c757d;">Score</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-weight: bold;">${summary.total_issues || 0}</div>
                                <div style="font-size: 0.8em; color: #6c757d;">Issues</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-weight: bold; color: #dc3545;">${summary.high_severity || 0}</div>
                                <div style="font-size: 0.8em; color: #6c757d;">High</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-weight: bold; color: #ffc107;">${summary.medium_severity || 0}</div>
                                <div style="font-size: 0.8em; color: #6c757d;">Medium</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-weight: bold; color: #28a745;">${summary.low_severity || 0}</div>
                                <div style="font-size: 0.8em; color: #6c757d;">Low</div>
                            </div>
                        </div>
                    </div>
                `;
            });
            
            html += '</div></div>';
            
            // Add event listeners for view report buttons
            setTimeout(() => {
                document.querySelectorAll('.view-file-report-btn').forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        const reportPath = e.target.closest('.view-file-report-btn').dataset.reportPath;
                        if (reportPath) {
                            window.open(`/report/${encodeURIComponent(reportPath)}`, '_blank');
                        }
                    });
                });
            }, 100);
        }
        
        return html;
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
        // If multiple reports, open the combined report or first one
        if (this.reports && this.reports.length > 0) {
            // Check if there's a combined report
            const combinedReport = this.reports.find(r => r.combined);
            if (combinedReport) {
                window.open(`/report/${encodeURIComponent(combinedReport.report_path)}`, '_blank');
            } else if (this.reports.length === 1) {
                window.open(`/report/${encodeURIComponent(this.reports[0].report_path)}`, '_blank');
            } else {
                // Open all reports in new tabs
                this.reports.forEach(report => {
                    window.open(`/report/${encodeURIComponent(report.report_path)}`, '_blank');
                });
            }
        } else if (this.reportPath) {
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
