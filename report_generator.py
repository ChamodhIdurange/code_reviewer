from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
import json
from typing import Dict, Any, List, Tuple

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
        
        .issue-code-snippet {{
            margin: 15px 0;
            background: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 6px;
            overflow: hidden;
        }}
        
        .code-snippet-label {{
            background: #ffc107;
            color: #212529;
            padding: 8px 15px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .code-snippet-content {{
            padding: 15px;
            overflow-x: auto;
            background: #fffbf0;
        }}
        
        .code-snippet-content pre {{
            margin: 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: #212529;
        }}
        
        .code-snippet-content .highlight-line {{
            background-color: #ffe69c;
            padding: 2px 4px;
            border-radius: 3px;
            font-weight: bold;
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
        
        {self._generate_issues_section(analysis.get('issues', []), code_content, language)}
        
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
    
    def _generate_issues_section(self, issues: list, code_content: str, language: str) -> str:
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
            
            # Extract code snippet if line number is available
            code_snippet_html = ''
            if line is not None and code_content:
                try:
                    # Convert line to int if it's a string
                    line_num = int(line) if isinstance(line, (str, int)) else None
                    if line_num and line_num > 0:
                        code_snippet = self._extract_code_snippet(code_content, line_num, language)
                        if code_snippet:
                            code_snippet_html = f"""
                    <div class="issue-code-snippet">
                        <div class="code-snippet-label">📝 Code with Issue:</div>
                        <div class="code-snippet-content">
                            {code_snippet}
                        </div>
                    </div>
                    """
                except (ValueError, TypeError):
                    # If line number can't be converted, skip code snippet
                    pass
            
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
                    {code_snippet_html}
                    <div class="issue-suggestion">
                        <div class="suggestion-label">💡 Suggestion:</div>
                        {suggestion}
                    </div>
                </div>
            </div>
            """
        
        issues_html += '</div>'
        return issues_html
    
    def _extract_code_snippet(self, code_content: str, line_number: int, language: str, context_lines: int = 3) -> str:
        """Extract code snippet around the issue line with syntax highlighting"""
        try:
            lines = code_content.split('\n')
            total_lines = len(lines)
            
            # Calculate start and end lines (with context)
            start_line = max(0, line_number - context_lines - 1)  # -1 because line numbers are 1-indexed
            end_line = min(total_lines, line_number + context_lines)
            
            # Extract the snippet
            snippet_lines = lines[start_line:end_line]
            
            # Create snippet with line numbers
            snippet_html = '<pre>'
            for i, line in enumerate(snippet_lines, start=start_line + 1):
                # Highlight the problematic line
                if i == line_number:
                    snippet_html += f'<span class="highlight-line">{i:4d} | {self._escape_html(line)}</span>\n'
                else:
                    snippet_html += f'<span>{i:4d} | {self._escape_html(line)}</span>\n'
            snippet_html += '</pre>'
            
            return snippet_html
        except Exception as e:
            # Fallback: return plain text snippet
            try:
                lines = code_content.split('\n')
                if line_number > 0 and line_number <= len(lines):
                    line_idx = line_number - 1
                    start = max(0, line_idx - context_lines)
                    end = min(len(lines), line_idx + context_lines + 1)
                    snippet = '\n'.join(f'{i+1:4d} | {lines[i]}' for i in range(start, end))
                    return f'<pre>{self._escape_html(snippet)}</pre>'
            except:
                pass
            return ''
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
    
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
    
    def generate_combined_html_report(self, analyses: List[Dict[str, Any]], code_contents: List[str]) -> str:
        """Generate combined HTML report with sidebar navigation for multiple files"""
        
        if len(analyses) != len(code_contents):
            raise ValueError("Number of analyses must match number of code contents")
        
        # Generate CSS
        css = self.formatter.get_style_defs('.code-highlight')
        
        # Prepare file data
        file_data = []
        for i, (analysis, code_content) in enumerate(zip(analyses, code_contents)):
            filename = analysis.get('filename', f'file_{i+1}')
            language = analysis.get('language', 'text').lower()
            
            # Highlight code
            try:
                lexer = get_lexer_by_name(language)
            except ClassNotFound:
                try:
                    lexer = guess_lexer_for_filename(filename, code_content)
                except ClassNotFound:
                    lexer = get_lexer_by_name('text')
            
            highlighted_code = highlight(code_content, lexer, self.formatter)
            
            # Highlight improved code if available
            improved_code = analysis.get('improved_code', '')
            highlighted_improved_code = ''
            if improved_code:
                try:
                    lexer_improved = get_lexer_by_name(language)
                except ClassNotFound:
                    try:
                        lexer_improved = guess_lexer_for_filename(filename, improved_code)
                    except ClassNotFound:
                        lexer_improved = get_lexer_by_name('text')
                highlighted_improved_code = highlight(improved_code, lexer_improved, self.formatter)
            
            file_data.append({
                'id': f'file_{i}',
                'filename': filename,
                'language': language,
                'analysis': analysis,
                'code_content': code_content,
                'highlighted_code': highlighted_code,
                'improved_code': improved_code,
                'highlighted_improved_code': highlighted_improved_code,
                'score': analysis.get('overall_score', 0),
                'total_issues': analysis.get('summary', {}).get('total_issues', 0)
            })
        
        # Generate sidebar HTML
        sidebar_html = '<div class="sidebar"><h3>Files</h3><ul class="file-list">'
        for file_info in file_data:
            file_id = file_info['id']
            filename = file_info['filename']
            score = file_info['score']
            total_issues = file_info['total_issues']
            score_class = self._get_score_class(score)
            
            sidebar_html += f'''
            <li class="file-item" onclick="showFile('{file_id}')">
                <div class="file-item-header">
                    <span class="file-item-name">{filename}</span>
                    <span class="file-item-score {score_class}">{score}</span>
                </div>
                <div class="file-item-meta">
                    <span class="file-item-language">{file_info['language']}</span>
                    <span class="file-item-issues">{total_issues} issues</span>
                </div>
            </li>
            '''
        sidebar_html += '</ul></div>'
        
        # Generate content area HTML for each file
        content_html = '<div class="content-area">'
        for file_info in file_data:
            file_id = file_info['id']
            filename = file_info['filename']
            analysis = file_info['analysis']
            code_content = file_info['code_content']
            language = file_info['language']
            highlighted_code = file_info['highlighted_code']
            improved_code = file_info['improved_code']
            highlighted_improved_code = file_info['highlighted_improved_code']
            
            is_active = file_id == file_data[0]['id']  # First file is active by default
            
            content_html += f'''
            <div class="file-content" id="{file_id}" style="display: {'block' if is_active else 'none'}">
                <div class="file-header">
                    <h2>{filename}</h2>
                    <div class="file-stats">
                        <span class="stat-badge score {self._get_score_class(analysis.get('overall_score', 0))}">
                            Score: {analysis.get('overall_score', 0)}
                        </span>
                        <span class="stat-badge issues">
                            {analysis.get('summary', {}).get('total_issues', 0)} Issues
                        </span>
                    </div>
                </div>
                
                {self._generate_issues_section(analysis.get('issues', []), code_content, language)}
                
                {self._generate_improved_code_section_combined(improved_code, highlighted_improved_code, filename, language, file_id)}
                
                <div class="code-section">
                    <h2 class="section-title">Original Source Code</h2>
                    <div class="code-container">
                        <div class="code-header">
                            <span>{filename}</span>
                            <button class="download-btn" onclick="downloadCode('{file_id}')">Download Original Code</button>
                        </div>
                        <div class="code-content">
                            {highlighted_code}
                        </div>
                    </div>
                </div>
                
                {self._generate_recommendations_section(analysis.get('recommendations', []))}
            </div>
            '''
        
        content_html += '</div>'
        
        # Calculate aggregate statistics
        total_files = len(file_data)
        total_issues = sum(f['total_issues'] for f in file_data)
        total_high = sum(f['analysis'].get('summary', {}).get('high_severity', 0) for f in file_data)
        total_medium = sum(f['analysis'].get('summary', {}).get('medium_severity', 0) for f in file_data)
        total_low = sum(f['analysis'].get('summary', {}).get('low_severity', 0) for f in file_data)
        avg_score = sum(f['score'] for f in file_data) / total_files if total_files > 0 else 0
        
        # Generate HTML
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Combined Code Analysis Report - {total_files} files</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        {css}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            background-color: #f8f9fa;
            overflow-x: hidden;
        }}
        
        .report-container {{
            display: flex;
            min-height: 100vh;
        }}
        
        .sidebar {{
            width: 300px;
            background: #2c3e50;
            color: white;
            padding: 20px;
            overflow-y: auto;
            position: fixed;
            height: 100vh;
            box-shadow: 2px 0 10px rgba(0,0,0,0.1);
        }}
        
        .sidebar h3 {{
            margin-bottom: 20px;
            font-size: 1.3em;
            border-bottom: 2px solid #34495e;
            padding-bottom: 10px;
        }}
        
        .file-list {{
            list-style: none;
        }}
        
        .file-item {{
            background: #34495e;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            border-left: 4px solid transparent;
        }}
        
        .file-item:hover {{
            background: #3d566e;
            transform: translateX(5px);
        }}
        
        .file-item.active {{
            background: #667eea;
            border-left-color: #764ba2;
        }}
        
        .file-item-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }}
        
        .file-item-name {{
            font-weight: bold;
            font-size: 0.95em;
            flex: 1;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}
        
        .file-item-score {{
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
            margin-left: 10px;
        }}
        
        .file-item-score.score-excellent {{ background: #28a745; }}
        .file-item-score.score-good {{ background: #17a2b8; }}
        .file-item-score.score-fair {{ background: #ffc107; color: #212529; }}
        .file-item-score.score-poor {{ background: #dc3545; }}
        
        .file-item-meta {{
            display: flex;
            justify-content: space-between;
            font-size: 0.8em;
            color: #bdc3c7;
            margin-top: 5px;
        }}
        
        .content-area {{
            margin-left: 300px;
            flex: 1;
            padding: 20px;
            max-width: calc(100vw - 300px);
        }}
        
        .file-content {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        
        .file-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .file-header h2 {{
            margin: 0;
            font-size: 1.8em;
        }}
        
        .file-stats {{
            display: flex;
            gap: 10px;
        }}
        
        .stat-badge {{
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .stat-badge.score.score-excellent {{ background: #28a745; }}
        .stat-badge.score.score-good {{ background: #17a2b8; }}
        .stat-badge.score.score-fair {{ background: #ffc107; color: #212529; }}
        .stat-badge.score.score-poor {{ background: #dc3545; }}
        .stat-badge.issues {{ background: rgba(255,255,255,0.2); }}
        
        .summary-header {{
            background: white;
            padding: 30px;
            margin-bottom: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .summary-header h1 {{
            color: #2c3e50;
            margin-bottom: 20px;
        }}
        
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }}
        
        .summary-stat {{
            text-align: center;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
        }}
        
        .summary-stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        
        .summary-stat-label {{
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        
        /* Reuse existing styles for issues, code sections, etc. */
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
        
        .download-btn {{
            background: #007bff;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9em;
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
            margin: 20px 30px;
            border-radius: 8px;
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
        
        .issue-code-snippet {{
            margin: 15px 0;
            background: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 6px;
            overflow: hidden;
        }}
        
        .code-snippet-label {{
            background: #ffc107;
            color: #212529;
            padding: 8px 15px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .code-snippet-content {{
            padding: 15px;
            overflow-x: auto;
            background: #fffbf0;
        }}
        
        .code-snippet-content pre {{
            margin: 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: #212529;
        }}
        
        .code-snippet-content .highlight-line {{
            background-color: #ffe69c;
            padding: 2px 4px;
            border-radius: 3px;
            font-weight: bold;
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
        
        @media (max-width: 768px) {{
            .sidebar {{
                width: 100%;
                height: auto;
                position: relative;
            }}
            
            .content-area {{
                margin-left: 0;
                max-width: 100%;
            }}
            
            .report-container {{
                flex-direction: column;
            }}
        }}
    </style>
</head>
<body>
    <div class="report-container">
        {sidebar_html}
        <div class="content-area">
            <div class="summary-header">
                <h1>Combined Code Analysis Report</h1>
                <div class="summary-stats">
                    <div class="summary-stat">
                        <div class="summary-stat-value">{total_files}</div>
                        <div class="summary-stat-label">Files Analyzed</div>
                    </div>
                    <div class="summary-stat">
                        <div class="summary-stat-value">{int(avg_score)}</div>
                        <div class="summary-stat-label">Average Score</div>
                    </div>
                    <div class="summary-stat">
                        <div class="summary-stat-value">{total_issues}</div>
                        <div class="summary-stat-label">Total Issues</div>
                    </div>
                    <div class="summary-stat">
                        <div class="summary-stat-value">{total_high}</div>
                        <div class="summary-stat-label">High Severity</div>
                    </div>
                    <div class="summary-stat">
                        <div class="summary-stat-value">{total_medium}</div>
                        <div class="summary-stat-label">Medium Severity</div>
                    </div>
                    <div class="summary-stat">
                        <div class="summary-stat-value">{total_low}</div>
                        <div class="summary-stat-label">Low Severity</div>
                    </div>
                </div>
            </div>
            {content_html}
        </div>
    </div>
    
    <script>
        const fileData = {json.dumps({f['id']: {'code': f['code_content'], 'improved': f['improved_code'], 'filename': f['filename']} for f in file_data})};
        
        function showFile(fileId) {{
            // Hide all file contents
            document.querySelectorAll('.file-content').forEach(content => {{
                content.style.display = 'none';
            }});
            
            // Remove active class from all file items
            document.querySelectorAll('.file-item').forEach(item => {{
                item.classList.remove('active');
            }});
            
            // Show selected file content
            const selectedContent = document.getElementById(fileId);
            if (selectedContent) {{
                selectedContent.style.display = 'block';
            }}
            
            // Add active class to selected file item
            const selectedItem = event.target.closest('.file-item');
            if (selectedItem) {{
                selectedItem.classList.add('active');
            }}
            
            // Scroll to top
            window.scrollTo({{ top: 0, behavior: 'smooth' }});
        }}
        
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
        
        function downloadCode(fileId) {{
            const data = fileData[fileId];
            if (!data) return;
            
            const code = data.code;
            const filename = data.filename;
            
            const blob = new Blob([code], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        function downloadImprovedCode(fileId) {{
            const data = fileData[fileId];
            if (!data) return;
            
            const improvedCode = data.improved;
            const filename = data.filename;
            
            if (!improvedCode) {{
                alert('No improved code available for this file');
                return;
            }}
            
            const blob = new Blob([improvedCode], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename.replace('.', '_improved.');
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        // Set first file as active on load
        document.addEventListener('DOMContentLoaded', function() {{
            const firstFileItem = document.querySelector('.file-item');
            if (firstFileItem) {{
                firstFileItem.classList.add('active');
            }}
        }});
    </script>
</body>
</html>
"""
        return html
    
    def _generate_improved_code_section_combined(self, improved_code: str, highlighted_improved_code: str, filename: str, language: str, file_id: str) -> str:
        """Generate improved code section HTML for combined report"""
        if not improved_code:
            return ''
        
        return f'''
        <div class="code-section improved-code-section">
            <h2 class="section-title">
                <i class="fas fa-magic"></i> Improved Code
                <span class="improved-badge">All Issues Fixed</span>
            </h2>
            <div class="code-container">
                <div class="code-header">
                    <span>{filename} (Improved)</span>
                    <button class="download-btn improved-btn" onclick="downloadImprovedCode('{file_id}')">
                        <i class="fas fa-download"></i> Download Improved Code
                    </button>
                </div>
                <div class="code-content">
                    {highlighted_improved_code}
                </div>
            </div>
        </div>
        '''
