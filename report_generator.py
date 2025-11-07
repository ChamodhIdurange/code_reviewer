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
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Helvetica Neue', sans-serif;
            line-height: 1.5;
            margin: 0;
            padding: 20px 15px;
            background: linear-gradient(135deg, #1a202c 0%, #2d3748 50%, #1a202c 100%);
            background-attachment: fixed;
            min-height: 100vh;
            color: #e2e8f0;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: rgba(26, 32, 44, 0.95);
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.5), 0 0 0 1px rgba(102, 126, 234, 0.2);
            overflow: hidden;
            border: 1px solid rgba(102, 126, 234, 0.3);
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px 25px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 2.2em;
            font-weight: 700;
            text-shadow: 0 4px 8px rgba(0,0,0,0.2);
            letter-spacing: -0.5px;
        }}
        
        .header .subtitle {{
            margin: 10px 0 0 0;
            opacity: 0.95;
            font-size: 1em;
            font-weight: 300;
            text-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        
        .summary {{
            padding: 30px 25px;
            border-bottom: 2px solid #4a5568;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
        }}
        
        .score-display {{
            text-align: center;
            margin-bottom: 25px;
            width: 100%;
        }}
        
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2.5em;
            font-weight: 700;
            color: white;
            margin-bottom: 15px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.2);
            transition: transform 0.3s ease;
        }}
        
        .score-circle:hover {{
            transform: scale(1.05);
        }}
        
        .score-excellent {{ background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); }}
        .score-good {{ background: linear-gradient(135deg, #38b2ac 0%, #319795 100%); }}
        .score-fair {{ background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%); }}
        .score-poor {{ background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%); }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 16px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            padding: 20px 18px;
            border-radius: 12px;
            text-align: center;
            border-left: 4px solid;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }}
        
        .stat-card:hover {{
            transform: translateY(-6px) scale(1.02);
            box-shadow: 0 12px 24px rgba(0,0,0,0.5);
        }}
        
        .stat-card.total {{ border-left-color: #718096; }}
        .stat-card.high {{ border-left-color: #fc466b; background: linear-gradient(135deg, #2d1a1a 0%, #1a0f0f 100%); }}
        .stat-card.medium {{ border-left-color: #f6ad55; background: linear-gradient(135deg, #2d241a 0%, #1a150f 100%); }}
        .stat-card.low {{ border-left-color: #48bb78; background: linear-gradient(135deg, #1a2d1a 0%, #0f1a0f 100%); }}
        
        .stat-number {{
            font-size: 2.2em;
            font-weight: 700;
            margin-bottom: 8px;
            line-height: 1;
        }}
        
        .stat-card.total .stat-number {{
            background: linear-gradient(135deg, #718096 0%, #4a5568 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .stat-card.high .stat-number {{
            background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .stat-card.medium .stat-number {{
            background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .stat-card.low .stat-number {{
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        .stat-label {{
            color: #a0aec0;
            font-size: 0.85em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 600;
        }}
        
        .issues-section {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
            max-width: 1100px;
            margin: 25px auto;
            box-sizing: border-box;
        }}
        
        .section-title {{
            font-size: 1.4em;
            margin-bottom: 20px;
            color: #e2e8f0;
            border-bottom: 2px solid #4a5568;
            padding-bottom: 12px;
            font-weight: 600;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            text-align: center;
        }}
        
        .section-title::before {{
            content: '';
            width: 4px;
            height: 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 2px;
        }}
        
        .issue-item {{
            background: #1a202c;
            border: 1px solid #4a5568;
            border-radius: 10px;
            margin-bottom: 12px;
            width: 100%;
            overflow: hidden;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        }}
        
        .issue-item:hover {{
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
            transform: translateY(-2px);
        }}
        
        .issue-header {{
            padding: 14px 18px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            transition: all 0.3s ease;
        }}
        
        .issue-header:hover {{
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
        }}
        
        .issue-type {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        
        .issue-badge {{
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        
        .badge-comment {{ background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); color: #1565c0; }}
        .badge-indentation {{ background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%); color: #6a1b9a; }}
        .badge-naming {{ background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%); color: #2e7d32; }}
        .badge-structure {{ background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); color: #e65100; }}
        .badge-security {{ background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%); color: #c62828; }}
        .badge-exception {{ background: linear-gradient(135deg, #fce4ec 0%, #f8bbd0 100%); color: #ad1457; }}
        .badge-transaction {{ background: linear-gradient(135deg, #e0f2f1 0%, #b2dfdb 100%); color: #00695c; }}
        .badge-performance {{ background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%); color: #f57c00; }}
        .badge-database {{ background: linear-gradient(135deg, #e1f5fe 0%, #b3e5fc 100%); color: #01579b; }}
        .badge-ifs-comment {{ background: linear-gradient(135deg, #ff5722 0%, #ff7043 100%); color: white; }}
        .badge-ifs-naming {{ background: linear-gradient(135deg, #ff9800 0%, #ffb74d 100%); color: white; }}
        .badge-ifs-structure {{ background: linear-gradient(135deg, #f44336 0%, #ef5350 100%); color: white; }}
        .badge-unknown {{ background: linear-gradient(135deg, #9e9e9e 0%, #bdbdbd 100%); color: white; }}
        
        .severity-badge {{
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.85em;
            font-weight: 600;
            box-shadow: 0 2px 4px rgba(0,0,0,0.15);
        }}
        
        .severity-high {{ background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%); color: white; }}
        .severity-medium {{ background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%); color: white; }}
        .severity-low {{ background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); color: white; }}
        
        .issue-content {{
            padding: 18px;
            display: none;
            border-top: 2px solid #4a5568;
            background: #1a202c;
        }}
        
        .issue-content.active {{
            display: block;
        }}
        
        .issue-description {{
            margin-bottom: 15px;
            color: #cbd5e0;
            font-size: 0.95em;
            line-height: 1.6;
        }}
        
        .issue-suggestion {{
            background: linear-gradient(135deg, #1a2d1a 0%, #0f1a0f 100%);
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #48bb78;
            box-shadow: 0 4px 12px rgba(72, 187, 120, 0.15);
        }}
        
        .suggestion-label {{
            font-weight: 600;
            color: #48bb78;
            margin-bottom: 10px;
            font-size: 1em;
        }}
        
        .code-section {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
        }}
        
        .code-container {{
            background: #1a202c;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
            border: 1px solid #4a5568;
            width: 100%;
        }}
        
        .code-header {{
            background: linear-gradient(135deg, #2d3748 0%, #4a5568 100%);
            color: white;
            padding: 14px 20px;
            font-weight: 600;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            font-size: 0.95em;
        }}
        
        .code-content {{
            overflow-x: auto;
            background: #1a202c;
            padding: 20px;
        }}
        
        .code-highlight {{
            background: #1a202c !important;
        }}
        
        .code-highlight pre {{
            background: #1a202c !important;
            color: #e2e8f0 !important;
            padding: 20px !important;
            margin: 0 !important;
            font-size: 0.9em !important;
            line-height: 1.6 !important;
        }}
        
        .code-highlight .hll {{
            background: #2d3748 !important;
        }}
        
        .code-highlight .c, .code-highlight .cm, .code-highlight .c1, .code-highlight .cs {{
            color: #a0aec0 !important;
        }}
        
        .code-highlight .k, .code-highlight .kd, .code-highlight .kn, .code-highlight .kp, .code-highlight .kr, .code-highlight .kt {{
            color: #f6ad55 !important;
        }}
        
        .code-highlight .s, .code-highlight .sb, .code-highlight .sc, .code-highlight .sd, .code-highlight .s2, .code-highlight .se, .code-highlight .sh, .code-highlight .si, .code-highlight .sx {{
            color: #48bb78 !important;
        }}
        
        .code-highlight .n, .code-highlight .na, .code-highlight .nb, .code-highlight .nc, .code-highlight .no, .code-highlight .nd, .code-highlight .ni, .code-highlight .nl, .code-highlight .nn, .code-highlight .nx {{
            color: #667eea !important;
        }}
        
        .code-highlight .o, .code-highlight .ow {{
            color: #fc466b !important;
        }}
        
        .code-highlight .p {{
            color: #cbd5e0 !important;
        }}
        
        .code-highlight .l, .code-highlight .m, .code-highlight .mf, .code-highlight .mh, .code-highlight .mi, .code-highlight .mo {{
            color: #38b2ac !important;
        }}
        
        .code-highlight .linenos {{
            background: #2d3748 !important;
            color: #718096 !important;
            border-right: 2px solid #4a5568 !important;
            padding: 20px 15px !important;
        }}
        
        .code-highlight .lineno {{
            color: #718096 !important;
        }}
        
        /* Ensure all code elements are visible */
        .code-highlight table, .code-highlight table td, .code-highlight table tr {{
            background: transparent !important;
            border: none !important;
        }}
        
        .code-highlight table td.linenos {{
            background: #2d3748 !important;
            color: #718096 !important;
            border-right: 2px solid #4a5568 !important;
            padding: 20px 15px !important;
            text-align: right !important;
            vertical-align: top !important;
        }}
        
        .code-highlight table td.code {{
            padding: 20px !important;
            vertical-align: top !important;
        }}
        
        .code-highlight table pre, .code-highlight pre {{
            background: transparent !important;
            color: #e2e8f0 !important;
            margin: 0 !important;
        }}
        
        .code-highlight .highlight {{
            background: transparent !important;
        }}
        
        .code-highlight .highlight pre {{
            background: transparent !important;
            color: #e2e8f0 !important;
        }}
        
        .code-highlight span {{
            color: inherit !important;
        }}
        
        .recommendations {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
        }}
        
        .recommendation-item {{
            background: #1a202c;
            padding: 18px;
            margin-bottom: 12px;
            border-radius: 10px;
            border-left: 4px solid #38b2ac;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            color: #cbd5e0;
            font-size: 0.95em;
            width: 100%;
        }}
        
        .recommendation-item:hover {{
            transform: translateX(5px);
            box-shadow: 0 8px 20px rgba(56, 178, 172, 0.3);
        }}
        
        .download-btn {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 22px;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 0.9em;
            font-weight: 600;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
            letter-spacing: 0.2px;
        }}
        
        .download-btn:hover {{
            background: linear-gradient(135deg, #5a6fd8 0%, #6a3f8f 100%);
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }}
        
        .improved-btn {{
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        }}
        
        .improved-btn:hover {{
            background: linear-gradient(135deg, #38a169 0%, #2f855a 100%);
        }}
        
        .improved-code-section {{
            background: linear-gradient(135deg, #1a2d1a 0%, #0f1a0f 100%);
            border: 2px solid #48bb78;
            border-radius: 12px;
            margin: 25px;
            padding: 25px;
        }}
        
        .improved-badge {{
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
            color: white;
            padding: 4px 12px;
            border-radius: 16px;
            font-size: 0.8em;
            font-weight: 600;
            margin-left: 12px;
            box-shadow: 0 2px 8px rgba(72, 187, 120, 0.3);
        }}
        
        .toggle-icon {{
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            font-size: 1.2em;
            color: #667eea;
        }}
        
        .toggle-icon.rotated {{
            transform: rotate(180deg);
        }}
        
        .issue-code-snippet {{
            margin: 15px 0;
            background: linear-gradient(135deg, #2d241a 0%, #1a150f 100%);
            border: 2px solid #f6ad55;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(246, 173, 85, 0.3);
        }}
        
        .code-snippet-label {{
            background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%);
            color: white;
            padding: 8px 16px;
            font-weight: 600;
            font-size: 0.85em;
            text-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        
        .code-snippet-content {{
            padding: 15px;
            overflow-x: auto;
            background: #1a150f;
        }}
        
        .code-snippet-content pre {{
            margin: 0;
            font-family: 'Courier New', 'Monaco', 'Consolas', monospace;
            font-size: 0.85em;
            line-height: 1.5;
            color: #e2e8f0;
        }}
        
        .code-snippet-content .highlight-line {{
            background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%);
            padding: 3px 6px;
            border-radius: 3px;
            font-weight: 600;
            color: #1a202c;
            box-shadow: 0 2px 4px rgba(246, 173, 85, 0.5);
        }}
        
        @media (max-width: 768px) {{
            body {{
                padding: 15px 10px;
            }}
            
            .container {{
                border-radius: 12px;
            }}
            
            .header {{
                padding: 25px 20px;
            }}
            
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .header .subtitle {{
                font-size: 0.9em;
            }}
            
            .summary, .issues-section, .code-section, .recommendations {{
                padding: 20px 15px;
            }}
            
            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
                gap: 12px;
            }}
            
            .stat-card {{
                padding: 16px 12px;
            }}
            
            .stat-number {{
                font-size: 1.8em;
            }}
            
            .score-circle {{
                width: 100px;
                height: 100px;
                font-size: 2em;
            }}
            
            .section-title {{
                font-size: 1.2em;
                margin-bottom: 15px;
            }}
            
            .issue-header {{
                padding: 12px 15px;
            }}
            
            .issue-content {{
                padding: 15px;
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
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Helvetica Neue', sans-serif;
            line-height: 1.5;
            background: linear-gradient(135deg, #1a202c 0%, #2d3748 50%, #1a202c 100%);
            background-attachment: fixed;
            overflow-x: hidden;
            color: #e2e8f0;
        }}
        
        .report-container {{
            display: flex;
            min-height: 100vh;
        }}
        
        .sidebar {{
            width: 250px;
            background: #1a202c;
            color: white;
            padding: 15px;
            overflow-y: auto;
            position: fixed;
            height: 100vh;
            box-shadow: 2px 0 10px rgba(0,0,0,0.3);
            border-right: 1px solid #4a5568;
        }}
        
        .sidebar h3 {{
            margin-bottom: 15px;
            font-size: 1.2em;
            font-weight: 600;
            border-bottom: 2px solid #4a5568;
            padding-bottom: 10px;
        }}
        
        .file-list {{
            list-style: none;
        }}
        
        .file-item {{
            background: #2d3748;
            padding: 12px;
            margin-bottom: 8px;
            border-radius: 10px;
            cursor: pointer;
            transition: all 0.3s ease;
            border-left: 3px solid transparent;
        }}
        
        .file-item:hover {{
            background: #3d566e;
            transform: translateX(5px);
        }}
        
        .file-item.active {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-left-color: #ffd700;
        }}
        
        .file-item-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }}
        
        .file-item-name {{
            font-weight: 600;
            font-size: 0.9em;
            flex: 1;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}
        
        .file-item-score {{
            padding: 4px 10px;
            border-radius: 18px;
            font-size: 0.8em;
            font-weight: 600;
            margin-left: 8px;
        }}
        
        .file-item-score.score-excellent {{ background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); }}
        .file-item-score.score-good {{ background: linear-gradient(135deg, #38b2ac 0%, #319795 100%); }}
        .file-item-score.score-fair {{ background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%); }}
        .file-item-score.score-poor {{ background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%); }}
        
        .file-item-meta {{
            display: flex;
            justify-content: space-between;
            font-size: 0.75em;
            color: #cbd5e0;
            margin-top: 4px;
        }}
        
        .content-area {{
            margin-left: 250px;
            padding: 20px 24px;
            width: calc(100% - 250px);
            max-width: calc(100% - 250px);
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        
        .file-content {{
            background: rgba(26, 32, 44, 0.95);
            border-radius: 16px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            overflow: hidden;
            border: 1px solid #4a5568;
            width: 100%;
            max-width: 1100px;
            margin: 0 auto;
        }}
        
        .file-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px 25px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .file-header h2 {{
            margin: 0;
            font-size: 1.5em;
            font-weight: 600;
        }}
        
        .file-stats {{
            display: flex;
            gap: 8px;
        }}
        
        .stat-badge {{
            padding: 6px 14px;
            border-radius: 18px;
            font-weight: 600;
            font-size: 0.85em;
        }}
        
        .stat-badge.score.score-excellent {{ background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); }}
        .stat-badge.score.score-good {{ background: linear-gradient(135deg, #38b2ac 0%, #319795 100%); }}
        .stat-badge.score.score-fair {{ background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%); }}
        .stat-badge.score.score-poor {{ background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%); }}
        .stat-badge.issues {{ background: rgba(255,255,255,0.2); }}
        
        .summary-header {{
            background: rgba(26, 32, 44, 0.95);
            padding: 25px;
            margin-bottom: 15px;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            border: 1px solid #4a5568;
        }}
        
        .summary-header h1 {{
            color: #e2e8f0;
            margin-bottom: 15px;
            text-align: center;
            font-size: 1.8em;
        }}
        
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
            gap: 12px;
            max-width: 1000px;
            margin: 0 auto;
        }}
        
        .summary-stat {{
            text-align: center;
            padding: 12px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            border-radius: 10px;
            border: 1px solid #4a5568;
        }}
        
        .summary-stat-value {{
            font-size: 1.8em;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        .summary-stat-label {{
            color: #a0aec0;
            font-size: 0.85em;
            margin-top: 4px;
        }}
        
        /* Reuse existing styles for issues, code sections, etc. */
        .issues-section {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
            max-width: 1100px;
            margin: 25px auto;
            box-sizing: border-box;
        }}
        
        .section-title {{
            font-size: 1.4em;
            margin-bottom: 20px;
            color: #e2e8f0;
            border-bottom: 2px solid #4a5568;
            padding-bottom: 12px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .section-title::before {{
            content: '';
            width: 4px;
            height: 24px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 2px;
        }}
        
        .issue-item {{
            background: #1a202c;
            border: 1px solid #4a5568;
            border-radius: 10px;
            margin: 0 0 12px 0;
            width: 100%;
            overflow: hidden;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        }}
        
        .issue-item:hover {{
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
            transform: translateY(-2px);
        }}
        
        .issue-header {{
            padding: 14px 18px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            transition: all 0.3s ease;
        }}
        
        .issue-header:hover {{
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
        }}
        
        .issue-type {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        
        .issue-badge {{
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        
        .badge-comment {{ background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); color: #1565c0; }}
        .badge-indentation {{ background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%); color: #6a1b9a; }}
        .badge-naming {{ background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%); color: #2e7d32; }}
        .badge-structure {{ background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%); color: #e65100; }}
        .badge-security {{ background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%); color: #c62828; }}
        .badge-exception {{ background: linear-gradient(135deg, #fce4ec 0%, #f8bbd0 100%); color: #ad1457; }}
        .badge-transaction {{ background: linear-gradient(135deg, #e0f2f1 0%, #b2dfdb 100%); color: #00695c; }}
        .badge-performance {{ background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%); color: #f57c00; }}
        .badge-database {{ background: linear-gradient(135deg, #e1f5fe 0%, #b3e5fc 100%); color: #01579b; }}
        .badge-ifs-comment {{ background: linear-gradient(135deg, #ff5722 0%, #ff7043 100%); color: white; }}
        .badge-ifs-naming {{ background: linear-gradient(135deg, #ff9800 0%, #ffb74d 100%); color: white; }}
        .badge-ifs-structure {{ background: linear-gradient(135deg, #f44336 0%, #ef5350 100%); color: white; }}
        .badge-unknown {{ background: linear-gradient(135deg, #9e9e9e 0%, #bdbdbd 100%); color: white; }}
        
        .severity-badge {{
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.85em;
            font-weight: 600;
            box-shadow: 0 2px 4px rgba(0,0,0,0.15);
        }}
        
        .severity-high {{ background: linear-gradient(135deg, #fc466b 0%, #e53e3e 100%); color: white; }}
        .severity-medium {{ background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%); color: white; }}
        .severity-low {{ background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); color: white; }}
        
        .issue-content {{
            padding: 18px;
            display: none;
            border-top: 2px solid #4a5568;
            background: #1a202c;
        }}
        
        .issue-content.active {{
            display: block;
        }}
        
        .issue-description {{
            margin-bottom: 15px;
            color: #cbd5e0;
            font-size: 0.95em;
            line-height: 1.6;
        }}
        
        .issue-suggestion {{
            background: linear-gradient(135deg, #1a2d1a 0%, #0f1a0f 100%);
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #48bb78;
            box-shadow: 0 4px 12px rgba(72, 187, 120, 0.15);
        }}
        
        .suggestion-label {{
            font-weight: 600;
            color: #48bb78;
            margin-bottom: 10px;
            font-size: 1em;
        }}
        
        .code-section {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
            margin: 25px 0;
        }}
        
        .code-container {{
            background: #1a202c;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(0,0,0,0.5);
            border: 1px solid #4a5568;
            width: 100%;
        }}
        
        .code-header {{
            background: linear-gradient(135deg, #2d3748 0%, #4a5568 100%);
            color: white;
            padding: 14px 20px;
            font-weight: 600;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.95em;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .code-content {{
            overflow-x: auto;
            background: #1a202c;
            padding: 20px;
        }}
        
        .code-highlight {{
            background: #1a202c !important;
        }}
        
        .code-highlight pre {{
            background: #1a202c !important;
            color: #e2e8f0 !important;
            padding: 20px !important;
            margin: 0 !important;
            font-size: 0.9em !important;
            line-height: 1.6 !important;
        }}
        
        .code-highlight .hll {{
            background: #2d3748 !important;
        }}
        
        .code-highlight .c, .code-highlight .cm, .code-highlight .c1, .code-highlight .cs {{
            color: #a0aec0 !important;
        }}
        
        .code-highlight .k, .code-highlight .kd, .code-highlight .kn, .code-highlight .kp, .code-highlight .kr, .code-highlight .kt {{
            color: #f6ad55 !important;
        }}
        
        .code-highlight .s, .code-highlight .sb, .code-highlight .sc, .code-highlight .sd, .code-highlight .s2, .code-highlight .se, .code-highlight .sh, .code-highlight .si, .code-highlight .sx {{
            color: #48bb78 !important;
        }}
        
        .code-highlight .n, .code-highlight .na, .code-highlight .nb, .code-highlight .nc, .code-highlight .no, .code-highlight .nd, .code-highlight .ni, .code-highlight .nl, .code-highlight .nn, .code-highlight .nx {{
            color: #667eea !important;
        }}
        
        .code-highlight .o, .code-highlight .ow {{
            color: #fc466b !important;
        }}
        
        .code-highlight .p {{
            color: #cbd5e0 !important;
        }}
        
        .code-highlight .l, .code-highlight .m, .code-highlight .mf, .code-highlight .mh, .code-highlight .mi, .code-highlight .mo {{
            color: #38b2ac !important;
        }}
        
        .code-highlight .linenos {{
            background: #2d3748 !important;
            color: #718096 !important;
            border-right: 2px solid #4a5568 !important;
            padding: 20px 15px !important;
        }}
        
        .code-highlight .lineno {{
            color: #718096 !important;
        }}
        
        .download-btn {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 10px 22px;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 0.9em;
            font-weight: 600;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
            letter-spacing: 0.2px;
        }}
        
        .download-btn:hover {{
            background: linear-gradient(135deg, #5a6fd8 0%, #6a3f8f 100%);
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
        }}
        
        .improved-btn {{
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        }}
        
        .improved-btn:hover {{
            background: linear-gradient(135deg, #38a169 0%, #2f855a 100%);
        }}
        
        .improved-code-section {{
            background: linear-gradient(135deg, #1a2d1a 0%, #0f1a0f 100%);
            border: 2px solid #48bb78;
            margin: 25px 0;
            border-radius: 12px;
            padding: 25px;
            width: 100%;
        }}
        
        .improved-badge {{
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
            color: white;
            padding: 4px 12px;
            border-radius: 16px;
            font-size: 0.8em;
            font-weight: 600;
            margin-left: 12px;
            box-shadow: 0 2px 8px rgba(72, 187, 120, 0.3);
        }}
        
        .toggle-icon {{
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            font-size: 1.1em;
            color: #667eea;
        }}
        
        .toggle-icon.rotated {{
            transform: rotate(180deg);
        }}
        
        .issue-code-snippet {{
            margin: 15px 0;
            background: linear-gradient(135deg, #2d241a 0%, #1a150f 100%);
            border: 2px solid #f6ad55;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 4px 12px rgba(246, 173, 85, 0.3);
        }}
        
        .code-snippet-label {{
            background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%);
            color: white;
            padding: 8px 16px;
            font-weight: 600;
            font-size: 0.85em;
            text-shadow: 0 2px 4px rgba(0,0,0,0.2);
        }}
        
        .code-snippet-content {{
            padding: 15px;
            overflow-x: auto;
            background: #1a150f;
        }}
        
        .code-snippet-content pre {{
            margin: 0;
            font-family: 'Courier New', 'Monaco', 'Consolas', monospace;
            font-size: 0.85em;
            line-height: 1.5;
            color: #e2e8f0;
        }}
        
        .code-snippet-content .highlight-line {{
            background: linear-gradient(135deg, #f6ad55 0%, #ed8936 100%);
            padding: 3px 6px;
            border-radius: 3px;
            font-weight: 600;
            color: #1a202c;
            box-shadow: 0 2px 4px rgba(246, 173, 85, 0.5);
        }}
        
        .recommendations {{
            padding: 30px 25px;
            background: linear-gradient(135deg, #2d3748 0%, #1a202c 100%);
            width: 100%;
            margin: 25px 0;
        }}
        
        .recommendation-item {{
            background: #1a202c;
            padding: 18px;
            margin: 0 0 12px 0;
            border-radius: 10px;
            border-left: 4px solid #38b2ac;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            color: #cbd5e0;
            font-size: 0.95em;
            width: 100%;
        }}
        
        .recommendation-item:hover {{
            transform: translateX(5px);
            box-shadow: 0 8px 20px rgba(56, 178, 172, 0.3);
        }}
        
        @media (max-width: 768px) {{
            body {{
                padding: 15px 10px;
            }}
            
            .sidebar {{
                width: 100%;
                height: auto;
                position: relative;
            }}
            
            .content-area {{
                margin-left: 0;
                width: 100%;
                max-width: 100%;
                padding: 15px;
            }}
            
            .report-container {{
                flex-direction: column;
            }}
            
            .file-content {{
                border-radius: 12px;
            }}
            
            .file-header {{
                padding: 18px 20px;
                flex-direction: column;
                gap: 12px;
                align-items: flex-start;
            }}
            
            .file-header h2 {{
                font-size: 1.3em;
            }}
            
            .summary-header {{
                padding: 20px;
            }}
            
            .summary-header h1 {{
                font-size: 1.5em;
            }}
            
            .summary-stats {{
                grid-template-columns: repeat(2, 1fr);
                gap: 10px;
            }}
            
            .summary-stat {{
                padding: 10px;
            }}
            
            .summary-stat-value {{
                font-size: 1.5em;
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
