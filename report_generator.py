from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
import json
from typing import Dict, Any

class ReportGenerator:
    def __init__(self):
        self.formatter = HtmlFormatter(
            style='default',
            linenos=True,
            linenostart=1,
            cssclass='code-highlight'
        )
    
    def generate_html_report(self, analysis: Dict[str, Any], code_content: str) -> str:
        """Generate HTML report with syntax highlighting and analysis results"""
        
        # Get language for syntax highlighting
        language = analysis.get('language', 'text').lower()
        filename = analysis.get('filename', 'code.py')
        
        # Highlight code
        try:
            lexer = get_lexer_by_name(language)
        except ClassNotFound:
            try:
                lexer = guess_lexer_for_filename(filename, code_content)
            except ClassNotFound:
                lexer = get_lexer_by_name('text')
        
        highlighted_code = highlight(code_content, lexer, self.formatter)
        
        # Generate CSS
        css = self.formatter.get_style_defs('.code-highlight')
        
        # Generate HTML
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Code Analysis Report - {filename}</title>
    <style>
        {css}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header .subtitle {{
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .summary {{
            padding: 30px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .score-display {{
            text-align: center;
            margin-bottom: 30px;
        }}
        
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2em;
            font-weight: bold;
            color: white;
            margin-bottom: 15px;
        }}
        
        .score-excellent {{ background: #28a745; }}
        .score-good {{ background: #17a2b8; }}
        .score-fair {{ background: #ffc107; color: #212529; }}
        .score-poor {{ background: #dc3545; }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid;
        }}
        
        .stat-card.total {{ border-left-color: #6c757d; }}
        .stat-card.high {{ border-left-color: #dc3545; }}
        .stat-card.medium {{ border-left-color: #ffc107; }}
        .stat-card.low {{ border-left-color: #28a745; }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            color: #6c757d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .issues-section {{
            padding: 30px;
        }}
        
        .section-title {{
            font-size: 1.5em;
            margin-bottom: 20px;
            color: #495057;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 10px;
        }}
        
        .issue-item {{
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            margin-bottom: 15px;
            overflow: hidden;
            transition: box-shadow 0.2s;
        }}
        
        .issue-item:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        
        .issue-header {{
            padding: 15px 20px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #f8f9fa;
        }}
        
        .issue-header:hover {{
            background: #e9ecef;
        }}
        
        .issue-type {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .issue-badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .badge-comment {{ background: #e3f2fd; color: #1976d2; }}
        .badge-indentation {{ background: #f3e5f5; color: #7b1fa2; }}
        .badge-naming {{ background: #e8f5e8; color: #388e3c; }}
        .badge-structure {{ background: #fff3e0; color: #f57c00; }}
        .badge-security {{ background: #ffebee; color: #d32f2f; }}
        .badge-exception {{ background: #fce4ec; color: #c2185b; }}
        .badge-transaction {{ background: #e0f2f1; color: #00796b; }}
        .badge-performance {{ background: #fff8e1; color: #f57f17; }}
        .badge-database {{ background: #e1f5fe; color: #0277bd; }}
        .badge-ifs-comment {{ background: #ff5722; color: white; }}
        .badge-ifs-naming {{ background: #ff9800; color: white; }}
        .badge-ifs-structure {{ background: #f44336; color: white; }}
        .badge-unknown {{ background: #9e9e9e; color: white; }}
        
        .severity-badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
        }}
        
        .severity-high {{ background: #dc3545; color: white; }}
        .severity-medium {{ background: #ffc107; color: #212529; }}
        .severity-low {{ background: #28a745; color: white; }}
        
        .issue-content {{
            padding: 20px;
            display: none;
            border-top: 1px solid #e9ecef;
        }}
        
        .issue-content.active {{
            display: block;
        }}
        
        .issue-description {{
            margin-bottom: 15px;
            color: #495057;
        }}
        
        .issue-suggestion {{
            background: #e8f5e8;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #28a745;
        }}
        
        .suggestion-label {{
            font-weight: bold;
            color: #28a745;
            margin-bottom: 8px;
        }}
        
        .code-section {{
            padding: 30px;
            background: #f8f9fa;
        }}
        
        .code-container {{
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .code-header {{
            background: #495057;
            color: white;
            padding: 15px 20px;
            font-weight: bold;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .code-content {{
            overflow-x: auto;
        }}
        
        .recommendations {{
            padding: 30px;
            background: #f8f9fa;
        }}
        
        .recommendation-item {{
            background: white;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            border-left: 4px solid #17a2b8;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }}
        
        .download-btn {{
            background: #007bff;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin-top: 20px;
            transition: background 0.2s;
        }}
        
        .download-btn:hover {{
            background: #0056b3;
        }}
        
        .improved-btn {{
            background: #28a745;
        }}
        
        .improved-btn:hover {{
            background: #218838;
        }}
        
        .improved-code-section {{
            background: linear-gradient(135deg, #e8f5e8 0%, #f0f8f0 100%);
            border: 2px solid #28a745;
        }}
        
        .improved-badge {{
            background: #28a745;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            margin-left: 15px;
        }}
        
        .toggle-icon {{
            transition: transform 0.2s;
        }}
        
        .toggle-icon.rotated {{
            transform: rotate(180deg);
        }}
        
        @media (max-width: 768px) {{
            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
            
            .header h1 {{
                font-size: 2em;
            }}
            
            .container {{
                margin: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Code Analysis Report</h1>
            <div class="subtitle">{filename} • {analysis.get('language', 'Unknown')}</div>
        </div>
        
        <div class="summary">
            <div class="score-display">
                <div class="score-circle {self._get_score_class(analysis.get('overall_score', 0))}">
                    {analysis.get('overall_score', 0)}
                </div>
                <div>Overall Code Quality Score</div>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card total">
                    <div class="stat-number">{analysis.get('summary', {}).get('total_issues', 0)}</div>
                    <div class="stat-label">Total Issues</div>
                </div>
                <div class="stat-card high">
                    <div class="stat-number">{analysis.get('summary', {}).get('high_severity', 0)}</div>
                    <div class="stat-label">High Severity</div>
                </div>
                <div class="stat-card medium">
                    <div class="stat-number">{analysis.get('summary', {}).get('medium_severity', 0)}</div>
                    <div class="stat-label">Medium Severity</div>
                </div>
                <div class="stat-card low">
                    <div class="stat-number">{analysis.get('summary', {}).get('low_severity', 0)}</div>
                    <div class="stat-label">Low Severity</div>
                </div>
            </div>
        </div>
        
        {self._generate_issues_section(analysis.get('issues', []))}
        
        {self._generate_improved_code_section(analysis.get('improved_code', ''), filename, language)}
        
        <div class="code-section">
            <h2 class="section-title">Original Source Code</h2>
            <div class="code-container">
                <div class="code-header">
                    <span>{filename}</span>
                    <button class="download-btn" onclick="downloadCode()">Download Original Code</button>
                </div>
                <div class="code-content">
                    {highlighted_code}
                </div>
            </div>
        </div>
        
        {self._generate_recommendations_section(analysis.get('recommendations', []))}
    </div>
    
    <script>
        function toggleIssue(element) {{
            const content = element.nextElementSibling;
            const icon = element.querySelector('.toggle-icon');
            
            if (content.classList.contains('active')) {{
                content.classList.remove('active');
                icon.classList.remove('rotated');
            }} else {{
                content.classList.add('active');
                icon.classList.add('rotated');
            }}
        }}
        
        function downloadCode() {{
            const code = {json.dumps(code_content)};
            const blob = new Blob([code], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = '{filename}';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        function downloadImprovedCode() {{
            const improvedCode = {json.dumps(analysis.get('improved_code', ''))};
            const blob = new Blob([improvedCode], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = '{filename.replace('.', '_improved.')}';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        // Auto-expand first issue if any
        const firstIssue = document.querySelector('.issue-item');
        if (firstIssue) {{
            const header = firstIssue.querySelector('.issue-header');
            const content = firstIssue.querySelector('.issue-content');
            const icon = firstIssue.querySelector('.toggle-icon');
            content.classList.add('active');
            icon.classList.add('rotated');
        }}
    </script>
</body>
</html>
"""
        return html
    
    def _get_score_class(self, score: int) -> str:
        """Get CSS class based on score"""
        if score >= 80:
            return 'score-excellent'
        elif score >= 60:
            return 'score-good'
        elif score >= 40:
            return 'score-fair'
        else:
            return 'score-poor'
    
    def _generate_issues_section(self, issues: list) -> str:
        """Generate issues section HTML"""
        if not issues:
            return f"""
            <div class="issues-section">
                <h2 class="section-title">Issues Found</h2>
                <div style="text-align: center; padding: 40px; color: #28a745; font-size: 1.2em;">
                    🎉 No issues found! Your code looks great!
                </div>
            </div>
            """
        
        issues_html = '<div class="issues-section"><h2 class="section-title">Issues Found</h2>'
        
        for issue in issues:
            issue_type = issue.get('type', 'Unknown')
            issue_type_display = issue_type
            # Normalize issue type for CSS class (convert to lowercase, replace spaces and special chars)
            issue_type_normalized = issue_type.lower().replace(' ', '-').replace('/', '-').replace('_', '-')
            # Check if we have a specific badge class, otherwise use 'unknown'
            known_badges = ['comment', 'indentation', 'naming', 'structure', 'security', 'exception', 
                          'transaction', 'performance', 'database', 'ifs-comment', 'ifs-naming', 'ifs-structure']
            if issue_type_normalized not in known_badges:
                issue_type_normalized = 'unknown'
            severity = issue.get('severity', 'Low').lower()
            line = issue.get('line')
            description = issue.get('description', 'No description provided')
            suggestion = issue.get('suggestion', 'No suggestion provided')
            
            issues_html += f"""
            <div class="issue-item">
                <div class="issue-header" onclick="toggleIssue(this)">
                    <div class="issue-type">
                        <span class="issue-badge badge-{issue_type_normalized}">{issue_type_display}</span>
                        <span class="severity-badge severity-{severity}">{severity}</span>
                        {f'<span style="color: #6c757d;">Line {line}</span>' if line else ''}
                    </div>
                    <span class="toggle-icon">▼</span>
                </div>
                <div class="issue-content">
                    <div class="issue-description">
                        <strong>Issue:</strong> {description}
                    </div>
                    <div class="issue-suggestion">
                        <div class="suggestion-label">💡 Suggestion:</div>
                        {suggestion}
                    </div>
                </div>
            </div>
            """
        
        issues_html += '</div>'
        return issues_html
    
    def _generate_recommendations_section(self, recommendations: list) -> str:
        """Generate recommendations section HTML"""
        if not recommendations:
            return ''
        
        recommendations_html = '<div class="recommendations"><h2 class="section-title">General Recommendations</h2>'
        
        for i, rec in enumerate(recommendations, 1):
            recommendations_html += f"""
            <div class="recommendation-item">
                <strong>{i}.</strong> {rec}
            </div>
            """
        
        recommendations_html += '</div>'
        return recommendations_html
    
    def _generate_improved_code_section(self, improved_code: str, filename: str, language: str) -> str:
        """Generate improved code section HTML"""
        if not improved_code:
            return ''
        
        # Highlight the improved code
        try:
            lexer = get_lexer_by_name(language.lower())
        except ClassNotFound:
            try:
                lexer = guess_lexer_for_filename(filename, improved_code)
            except ClassNotFound:
                lexer = get_lexer_by_name('text')
        
        highlighted_improved_code = highlight(improved_code, lexer, self.formatter)
        
        return f'''
        <div class="code-section improved-code-section">
            <h2 class="section-title">
                <i class="fas fa-magic"></i> Improved Code
                <span class="improved-badge">All Issues Fixed</span>
            </h2>
            <div class="code-container">
                <div class="code-header">
                    <span>{filename} (Improved)</span>
                    <button class="download-btn improved-btn" onclick="downloadImprovedCode()">
                        <i class="fas fa-download"></i> Download Improved Code
                    </button>
                </div>
                <div class="code-content">
                    {highlighted_improved_code}
                </div>
            </div>
        </div>
        '''
