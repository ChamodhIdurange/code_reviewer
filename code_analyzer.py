import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

class CodeAnalyzer:
    def __init__(self, knowledge_base_path: str = "knowledge_base"):
        self.client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-12-01-preview")
        )
        self.deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
        self.kb_path = Path(knowledge_base_path)
        self.plsql_rules = {}
        self.general_rules = {}
        self._load_knowledge_base()
        
    def detect_language(self, filename: str, content: str) -> str:
        """Detect programming language from file extension and content"""
        extension_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.java': 'Java',
            '.cpp': 'C++',
            '.c': 'C',
            '.cs': 'C#',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.go': 'Go',
            '.rs': 'Rust',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.r': 'R',
            '.m': 'MATLAB',
            '.sql': 'SQL',
            '.plsql': 'PL/SQL',
            '.plsvc': 'PL/SQL',
            '.html': 'HTML',
            '.css': 'CSS',
            '.xml': 'XML',
            '.json': 'JSON',
            '.yaml': 'YAML',
            '.yml': 'YAML'
        }
        
        # Get file extension
        ext = os.path.splitext(filename)[1].lower()
        if ext in extension_map:
            return extension_map[ext]
        
        # Check for PL/SQL content patterns
        if 'PROCEDURE' in content.upper() or 'FUNCTION' in content.upper() or 'PACKAGE' in content.upper() or 'BEGIN' in content.upper() or 'END;' in content.upper():
            if 'DECLARE' in content.upper() or 'EXCEPTION' in content.upper() or 'CURSOR' in content.upper():
                return 'PL/SQL'
            elif ext == '.sql':
                # Could be PL/SQL or SQL
                return 'PL/SQL'
        
        # Fallback to content analysis
        if 'def ' in content and 'import ' in content:
            return 'Python'
        elif 'function ' in content or 'const ' in content or 'let ' in content:
            return 'JavaScript'
        elif 'public class' in content or 'import java' in content:
            return 'Java'
        elif '#include' in content:
            return 'C++'
        
        return 'Unknown'
    
    def _load_knowledge_base(self):
        """Load knowledge base rules from files"""
        try:
            plsql_rules_file = self.kb_path / "plsql_rules.json"
            if plsql_rules_file.exists():
                with open(plsql_rules_file, 'r', encoding='utf-8') as f:
                    self.plsql_rules = json.load(f)
            else:
                print(f"Warning: PL/SQL rules file not found at {plsql_rules_file}")
                self.plsql_rules = {}
            
            general_rules_file = self.kb_path / "general_rules.json"
            if general_rules_file.exists():
                with open(general_rules_file, 'r', encoding='utf-8') as f:
                    self.general_rules = json.load(f)
            else:
                print(f"Warning: General rules file not found at {general_rules_file}")
                self.general_rules = {}
        except Exception as e:
            print(f"Warning: Could not load knowledge base: {e}")
            self.plsql_rules = {}
            self.general_rules = {}
    
    def _format_plsql_rules(self) -> str:
        """Format PL/SQL rules from knowledge base into readable text"""
        if not self.plsql_rules:
            return "Refer to IFS Custom Coding Standards for all rules."
        
        rules_sections = []
        ifs = self.plsql_rules.get("ifs_standards", {})
        
        # File Header section
        file_header = ifs.get("file_header", {})
        if file_header:
            file_header_rules = []
            file_header_rules.append(f"IFS Developer Studio Template: {file_header.get('ifs_developer_studio_template', '')}")
            if file_header.get('structure'):
                file_header_rules.append(f"Structure: {file_header.get('structure', '')}")
            if file_header.get('closing_separator'):
                file_header_rules.append(f"Closing Separator: {file_header.get('closing_separator', '')}")
            file_header_rules.append(f"Placement: {file_header.get('placement', '')}")
            file_header_rules.append(f"Severity: {file_header.get('severity', '')}")
            file_header_rules.append(f"Empty File Body: {file_header.get('empty_file_body', '')}")
            rules_sections.append("0.0. File Header:\n" + "\n".join(f"  - {rule}" for rule in file_header_rules))
        
        # Comments section
        comments = ifs.get("comments", {})
        if comments:
            comment_rules = []
            comment_rules.append(f"Header Format: {comments.get('header_format', '')}")
            if comments.get('header_structure'):
                comment_rules.append(f"Header Structure: {comments.get('header_structure', '')}")
            comment_rules.append(f"Date Format: {comments.get('date_format', '')}")
            comment_rules.append(f"Body Wrapping: {comments.get('body_wrapping', '')}")
            
            body_format = comments.get("body_format", {})
            if body_format:
                comment_rules.append(f"Start Comment: {body_format.get('start_comment', '')}")
                comment_rules.append(f"Finish Comment: {body_format.get('finish_comment', '')}")
                comment_rules.append(f"Note: {body_format.get('note', '')}")
            
            icons = comments.get("icons", {})
            if icons:
                icon_list = [f"{k}: {v}" for k, v in icons.items()]
                comment_rules.append(f"Icons: {', '.join(icon_list)}")
            
            matching = comments.get("matching_rules", {})
            if matching:
                comment_rules.append(f"Matching Rules: {matching.get('header_not_required', '')} {matching.get('primary_check', '')} {matching.get('acceptable_match', '')} {matching.get('start_finish_pairing', '')}")
            
            severity = comments.get("severity_guidelines", {})
            if severity:
                comment_rules.append(f"Severity: HIGH={severity.get('high', '')}, MEDIUM={severity.get('medium', '')}, LOW={severity.get('low', '')}")
            
            rules_sections.append("0.1. Code Comments:\n" + "\n".join(f"  - {rule}" for rule in comment_rules))
        
        # Adding New Codes section
        adding = ifs.get("adding_new_codes", {})
        if adding:
            adding_rules = []
            adding_rules.append(f"CRITICAL: {adding.get('critical_check', '')}")
            
            core = adding.get("core_layer_methods", {})
            if core:
                adding_rules.append(f"Core Layer Methods: {core.get('exempt', '')} {core.get('exempt_reason', '')}")
                if core.get('body_comments_required'):
                    adding_rules.append(f"Core Layer Body Comments: {core.get('body_comments_required', '')}")
            
            custom = adding.get("custom_methods", {})
            if custom:
                adding_rules.append(f"Custom Methods: {custom.get('method_naming', '')} {custom.get('capital_after_underscore', '')} Variables: {custom.get('variable_naming', '')} {custom.get('variable_case', '')}")
            
            adding_rules.append(f"Code Wrapping: {adding.get('code_wrapping', '')}")
            rules_sections.append("0.2. Adding New Codes:\n" + "\n".join(f"  - {rule}" for rule in adding_rules))
        
        # Removing Existing Codes section
        removing = ifs.get("removing_existing_codes", {})
        if removing:
            removing_rules = [
                removing.get("no_deletion", ""),
                removing.get("comment_out", ""),
                removing.get("wrapping", "")
            ]
            rules_sections.append("0.3. Removing Existing Codes:\n" + "\n".join(f"  - {rule}" for rule in removing_rules if rule))
        
        # Updating Existing Codes section
        updating = ifs.get("updating_existing_codes", {})
        if updating:
            updating_rules = [
                updating.get("no_deletion", ""),
                updating.get("old_code_wrapping", ""),
                updating.get("new_code_placement", ""),
                updating.get("new_code_wrapping", "")
            ]
            rules_sections.append("0.4. Updating Existing Codes:\n" + "\n".join(f"  - {rule}" for rule in updating_rules if rule))
        
        # PL/SQL Body Sections section
        body_sections = ifs.get("plsql_body_sections", {})
        if body_sections:
            sections_rules = []
            sections_rules.append(f"Description: {body_sections.get('description', '')}")
            
            required_sections = body_sections.get("required_sections", [])
            if required_sections:
                sections_rules.append(f"Possible Sections: {', '.join(required_sections)}")
            
            sections_rules.append(f"Section Format: {body_sections.get('section_format', '')}")
            sections_rules.append(f"Section Order: {body_sections.get('section_order', '')}")
            sections_rules.append(f"Placement: {body_sections.get('placement', '')}")
            sections_rules.append(f"Empty Sections: {body_sections.get('empty_sections', '')}")
            sections_rules.append(f"Severity: {body_sections.get('severity', '')}")
            
            # Section naming conventions
            naming_conventions = body_sections.get("section_naming_conventions", {})
            if naming_conventions:
                sections_rules.append(f"Section Naming Conventions: {naming_conventions.get('description', '')}")
                sections_rules.append(f"  - Implementation Section (LU SPECIFIC IMPLEMENTATION METHODS): {naming_conventions.get('implementation_section', '')}")
                sections_rules.append(f"  - Private Section (LU SPECIFIC PRIVATE METHODS): {naming_conventions.get('private_section', '')}")
                sections_rules.append(f"  - Protected Section (LU SPECIFIC PROTECTED METHODS): {naming_conventions.get('protected_section', '')}")
                sections_rules.append(f"  - Public Section (LU SPECIFIC PUBLIC METHODS): {naming_conventions.get('public_section', '')}")
                sections_rules.append(f"  - Validation Rule: {naming_conventions.get('validation_rule', '')}")
                sections_rules.append(f"  - Severity: {naming_conventions.get('severity', '')}")
                if naming_conventions.get('correction_rule'):
                    sections_rules.append(f"  - Correction Rule: {naming_conventions.get('correction_rule', '')}")
            
            rules_sections.append("0.5. PL/SQL Body Sections:\n" + "\n".join(f"  - {rule}" for rule in sections_rules))
        
        # General Practices
        general = self.plsql_rules.get("general_practices", {})
        if general:
            general_sections = []
            if isinstance(general.get("indentation_formatting"), list):
                general_sections.append(f"Indentation & Formatting: {', '.join(general['indentation_formatting'])}")
            
            naming = general.get("naming_conventions", {})
            if naming:
                naming_list = [f"{k}: {v}" for k, v in naming.items()]
                general_sections.append(f"Naming: {', '.join(naming_list)}")
            
            if isinstance(general.get("code_structure"), list):
                general_sections.append(f"Structure: {', '.join(general['code_structure'])}")
            
            if isinstance(general.get("transaction_control"), list):
                general_sections.append(f"Transaction: {', '.join(general['transaction_control'])}")
            
            if isinstance(general.get("performance"), list):
                general_sections.append(f"Performance: {', '.join(general['performance'])}")
            
            if isinstance(general.get("security"), list):
                general_sections.append(f"Security: {', '.join(general['security'])}")
            
            if isinstance(general.get("database_practices"), list):
                general_sections.append(f"Database: {', '.join(general['database_practices'])}")
            
            if general_sections:
                rules_sections.append("General Practices:\n" + "\n".join(f"  - {section}" for section in general_sections))
        
        # Critical Rules
        critical = self.plsql_rules.get("critical_rules", [])
        if critical:
            rules_sections.append("CRITICAL RULES:\n" + "\n".join(f"  - {rule}" for rule in critical))
        
        return "\n\n".join(rules_sections)
    
    def _format_general_rules(self, language: str) -> str:
        """Format general rules from knowledge base for a specific language"""
        if not self.general_rules:
            return ""
        
        lang_key = language.lower()
        lang_rules = self.general_rules.get(lang_key, self.general_rules.get("default", {}))
        
        if not lang_rules:
            return ""
        
        rules_sections = []
        
        style_guide = lang_rules.get("style_guide", "")
        if style_guide:
            rules_sections.append(f"Style Guide: {style_guide}")
        
        for category, items in lang_rules.items():
            if category == "style_guide":
                continue
            if isinstance(items, list):
                rules_sections.append(f"{category.replace('_', ' ').title()}: {', '.join(items)}")
            elif isinstance(items, dict):
                items_list = [f"{k}: {v}" for k, v in items.items()]
                rules_sections.append(f"{category.replace('_', ' ').title()}: {', '.join(items_list)}")
            else:
                rules_sections.append(f"{category.replace('_', ' ').title()}: {items}")
        
        return "\n".join(f"- {section}" for section in rules_sections)
    
    def analyze_code(self, filename: str, content: str) -> Dict[str, Any]:
        """Analyze code using Azure OpenAI with knowledge base"""
        language = self.detect_language(filename, content)
        
        # Get relevant rules from knowledge base
        if language == 'PL/SQL':
            rules_text = self._format_plsql_rules()
            prompt = self._generate_plsql_prompt(content, rules_text)
            system_message = "You are an expert PL/SQL code reviewer specializing in Oracle PL/SQL and IFS Custom Coding Standards. Always respond with valid JSON format. Use the provided knowledge base rules as the authoritative source for all coding standards."
        else:
            rules_text = self._format_general_rules(language)
            prompt = self._generate_general_prompt(language, content, rules_text)
            system_message = f"You are an expert code reviewer for {language}. Always respond with valid JSON format. Use the provided knowledge base rules as the authoritative source for all coding standards."
        
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=4000
            )
            
            result = response.choices[0].message.content
            
            # Try to parse JSON response
            import json
            try:
                # Clean the response - remove markdown code blocks if present
                cleaned_result = result.strip()
                if cleaned_result.startswith('```json'):
                    cleaned_result = cleaned_result[7:]  # Remove ```json
                if cleaned_result.endswith('```'):
                    cleaned_result = cleaned_result[:-3]  # Remove ```
                cleaned_result = cleaned_result.strip()
                
                analysis = json.loads(cleaned_result)
                analysis['language'] = language
                analysis['filename'] = filename
                return analysis
            except json.JSONDecodeError as e:
                # Fallback if JSON parsing fails
                return {
                    "summary": {"total_issues": 0, "high_severity": 0, "medium_severity": 0, "low_severity": 0},
                    "issues": [],
                    "overall_score": 50,
                    "recommendations": [f"Unable to parse AI response: {str(e)}"],
                    "language": language,
                    "filename": filename,
                    "raw_response": result
                }
                
        except Exception as e:
            return {
                "summary": {"total_issues": 0, "high_severity": 0, "medium_severity": 0, "low_severity": 0},
                "issues": [],
                "overall_score": 0,
                "recommendations": [f"Error analyzing code: {str(e)}"],
                "language": language,
                "filename": filename,
                "error": str(e)
            }
    
    def _generate_plsql_prompt(self, content: str, rules_text: str) -> str:
        """Generate PL/SQL-specific prompt with knowledge base rules"""
        issue_types = self.plsql_rules.get("issue_types", ["IFS Comment", "IFS Naming", "IFS Structure", "Comment", "Indentation", "Naming", "Structure", "Transaction", "Performance", "Security", "Database"])
        issue_types_str = "|".join(issue_types)
        priority_order = self.plsql_rules.get("priority_order", "IFS Standards > Comments > Formatting > Naming > Structure > Transaction > Performance > Security > Database")
        
        return f"""Analyze this PL/SQL code per IFS Custom Coding Standards (highest priority) and Oracle PL/SQL best practices.

Code to analyze:
```plsql
{content}
```

Priority Order: {priority_order}

Knowledge Base Rules (IFS Custom Coding Standards - Highest Priority):
{rules_text}

For each issue found, provide:
- Issue type ({issue_types_str})
- Severity (High, Medium, Low)
- Line number (if applicable)
- Description of the issue
- Suggested improvement with PL/SQL-specific recommendations

**IMPORTANT - When Generating Improved Code**:
- After analyzing the issues, generate a complete improved version of the PL/SQL code that addresses ALL the issues found.
- The improved code should have proper comments, naming conventions (following IFS rules), formatting, exception handling, transaction control, and structure following Oracle PL/SQL best practices and IFS Custom Coding Standards.
- If the PL/SQL file body is empty, do NOT add dummy functions and variables. Empty file bodies are acceptable.
- Follow all rules from the Knowledge Base Rules section above, including moving functions/procedures to correct sections based on underscore count.

Format your response as JSON with this structure:
{{
    "summary": {{
        "total_issues": number,
        "high_severity": number,
        "medium_severity": number,
        "low_severity": number
    }},
    "issues": [
        {{
            "type": "{issue_types_str}",
            "severity": "High|Medium|Low",
            "line": number or null,
            "description": "Issue description",
            "suggestion": "Suggested improvement with PL/SQL-specific recommendations"
        }}
    ],
    "overall_score": number (0-100),
    "recommendations": ["General PL/SQL-specific recommendations for improvement"],
    "improved_code": "Complete corrected version of the PL/SQL code with all issues fixed. Follow all rules from the Knowledge Base Rules section above. IMPORTANT: Preserve all Core layer method names (with @Overriden/@Overtake) exactly as they appear in the original code - do NOT add C_ prefix to them. Only apply C_ naming to custom methods that are newly added and don't have @Overriden/@Overtake. If the file body is empty, do NOT add dummy functions or variables - empty file bodies are acceptable."
}}"""
    
    def _generate_general_prompt(self, language: str, content: str, rules_text: str) -> str:
        """Generate general prompt for non-PL/SQL languages with knowledge base rules"""
        style_guide = self._get_style_guide(language)
        
        if rules_text:
            rules_section = f"\nKnowledge Base Rules:\n{rules_text}\n"
        else:
            rules_section = f"\nCheck: Comments/docstrings, indentation/formatting ({style_guide}), naming, structure, security.\n"
        
        return f"""Analyze this {language} code per best practices.

Code to analyze:
```{language.lower()}
{content}
```
{rules_section}
For each issue found, provide:
- Issue type (Comment, Indentation, Naming, Structure, Security)
- Severity (High, Medium, Low)
- Line number (if applicable)
- Description of the issue
- Suggested improvement

**IMPORTANT**: After analyzing the issues, generate a complete improved version of the code that addresses ALL the issues found. This should be a fully corrected version with proper comments, naming, formatting, and structure.

Format your response as JSON with this structure:
{{
    "summary": {{
        "total_issues": number,
        "high_severity": number,
        "medium_severity": number,
        "low_severity": number
    }},
    "issues": [
        {{
            "type": "Comment|Indentation|Naming|Structure|Security",
            "severity": "High|Medium|Low",
            "line": number or null,
            "description": "Issue description",
            "suggestion": "Suggested improvement"
        }}
    ],
    "overall_score": number (0-100),
    "recommendations": ["General recommendations for improvement"],
    "improved_code": "Complete corrected version of the code with all issues fixed, including proper comments, naming, formatting, and structure"
}}"""

    
    def _get_style_guide(self, language: str) -> str:
        """Get the appropriate style guide for the language"""
        style_guides = {
            'Python': 'PEP 8',
            'JavaScript': 'ESLint/Prettier',
            'TypeScript': 'ESLint/Prettier',
            'Java': 'Google Java Style Guide',
            'C++': 'Google C++ Style Guide',
            'C#': 'Microsoft C# Style Guide',
            'Go': 'Go Code Review Comments',
            'Rust': 'Rust Style Guide',
            'PL/SQL': 'Oracle PL/SQL Style Guide'
        }
        return style_guides.get(language, 'Language-specific conventions')
