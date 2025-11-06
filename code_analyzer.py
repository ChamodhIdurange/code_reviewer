import os
import re
from typing import Dict, List, Any
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

class CodeAnalyzer:
    def __init__(self):
        self.client = AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-12-01-preview")
        )
        self.deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
        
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
    
    def analyze_code(self, filename: str, content: str) -> Dict[str, Any]:
        """Analyze code using Azure OpenAI"""
        language = self.detect_language(filename, content)
        
        # Use IFS-specific prompt for PL/SQL files
        if language == 'PL/SQL':
            prompt = self._generate_plsql_prompt(content)
        else:
            prompt = self._generate_general_prompt(language, content)
        
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are an expert code reviewer specializing in PL/SQL and Oracle database best practices. Always respond with valid JSON format."},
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
    
    def _generate_plsql_prompt(self, content: str) -> str:
        """Generate PL/SQL-specific prompt with IFS Custom Coding Standards"""
        return f"""
You are an expert PL/SQL code reviewer specializing in Oracle PL/SQL and IFS Custom Coding Standards. Analyze the following PL/SQL code and provide detailed feedback on best practices.

Code to analyze:
```plsql
{content}
```

Please provide a comprehensive analysis covering these areas in PRIORITY ORDER (IFS standards are HIGHEST PRIORITY):

0. **IFS Custom Coding Standards (Highest Priority)**

0.1. Code Comments:
- Header Format: Must match: -- <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID>: <Comment>
- Date Format: The <DATE> tag must be in the format [YYMMDD].
- Body (Wrapping): All changes (new, removed, updated) MUST be wrapped with (START) and (FINISH) comments. Header comments are exempt from this requirement.
- Body Format: 
  - Start Comment: --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (START) OR --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (START)
  - Finish Comment: --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (FINISH) OR --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (FINISH)
  - Note: For body comments (START/FINISH), COMPANY is NOT mandatory. The format can be either M-<COMPANY>-<CRIM_ID> or M-<CRIM_ID>.
- Icons:
  (+): For newly added code.
  (-): For removed code.
  (-/+): For updated code.
- Note: When creating, updating, or removing code (except header comments), the code must be wrapped with START and FINISH comments using the format above.
- Comment Matching Rules:
  - Functions/procedures do NOT require header comments describing their purpose.
  - Primary check: Verify that date, sign, CRIM_ID, and Jira_Ticket_ID match between header and body comments.
  - If at least one header comment has the same date, sign, CRIM_ID, and Jira_Ticket_ID as at least one body comment, that is acceptable.
  - Vice versa: If at least one body comment has the same date, sign, CRIM_ID, and Jira_Ticket_ID as at least one header comment, that is acceptable.
  - Focus on matching these four parameters (date, sign, CRIM_ID, Jira_Ticket_ID) rather than requiring header comments for every function.
  - START/FINISH Comment Pairing:
    - Every START comment MUST have a corresponding FINISH comment with the same parameters (date, sign, CRIM_ID, Jira_Ticket_ID). Note: COMPANY is NOT mandatory for body comments, so matching should focus on date, sign, CRIM_ID, and Jira_Ticket_ID only.
    - If code is wrapped with START and FINISH comments, it is NOT mandatory to add additional comments inside the function/procedure.
  - Comment Issue Severity Guidelines:
    - HIGH Priority: Commenting logic issues (missing START/FINISH pairs, wrong parameters, missing required comments, incorrect format structure).
    - LOW Priority: Space differences or minor formatting variations in comments (extra spaces, spacing inconsistencies, etc.). These are formatting issues, not logic errors.

0.2. Adding New Codes:
- **CRITICAL**: First, check if the method (procedure/function) has '@Overriden' or '@Overtake' annotation/comment before the method declaration. If these exist, it's a Core layer method.
- **Core Layer Methods (with @Overriden or @Overtake)**: 
  - DO NOT check Core layer methods for C_ naming convention. They can have any name (e.g., New__, New, Get_Details, etc.).
  - Core layer methods are exempt from C_ naming requirements.
  - Only check variable naming conventions inside Core layer methods if they are custom variables (not Core variables).
- **Custom Methods (NEWLY ADDED and NOT Core layer - no @Overriden/@Overtake)**:
  - Method name MUST start with C_. (e.g., C_Get_Customer_Details, C_Create_Quo_Contr_Prod_Templ_).
  - Each letter after an underscore _ in the method name MUST be capital.
  - All variables inside this NEW (non-Core) method MUST start with c_ AND end with _ (e.g., c_customer_).
  - Variables MUST be all lowercase.
- **Code Wrapping for New Codes**: All newly added code (except header comments) MUST be wrapped with START and FINISH comments using format: --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (FINISH) OR --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (FINISH). Note: COMPANY is NOT mandatory for body comments.

0.3. Removing Existing Codes:
- Old code MUST NOT be deleted.
- The old code MUST be commented out (each line prefixed with --).
- The entire commented-out block MUST be wrapped with START and FINISH comments using format: --(-)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(-)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (FINISH) OR --(-)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(-)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (FINISH). Note: COMPANY is NOT mandatory for body comments.

0.4. Updating Existing Codes:
- The old code MUST NOT be deleted. It MUST be commented out.
- The commented-out old code block MUST be wrapped with START and FINISH comments using format: --(-/+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(-/+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (FINISH) OR --(-/+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(-/+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (FINISH).
- The new, updated code should be added directly below the commented-out block.
- The new, updated code block MUST also be wrapped with START and FINISH comments using format: --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(+)   <DATE> <SIGN> M-<COMPANY>-<CRIM_ID>:<Jira_Ticket_ID> (FINISH) OR --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (START) and --(+)   <DATE> <SIGN> M-<CRIM_ID>:<Jira_Ticket_ID> (FINISH). Note: COMPANY is NOT mandatory for body comments.

1. **General Code Comments & Documentation**
- Note: Functions/procedures do NOT require header comments describing their purpose. This is optional.

2. **General Indentation & Formatting**
- Consistent indentation (typically 2-4 spaces).
- Proper spacing around keywords (BEGIN, END, IF, THEN, etc.).
- Alignment of code blocks and nested structures.
- Oracle PL/SQL style guide compliance.

3. **General Naming Conventions (if not covered by custom rules)**
- Variables: Use descriptive names, avoid reserved words.
- Constants: Use UPPER_CASE with underscores (e.g., MAX_RETRY_COUNT).
- Procedures/Functions: Use descriptive verb-noun patterns (e.g., calculate_total, get_customer_info).
- Packages: Use singular, descriptive names.
- Cursors: Use descriptive names with _CURSOR suffix.
- Parameters: Use meaningful prefixes (p_ for parameters, v_ for variables, c_ for constants).

4. **General PL/SQL Code Structure & Best Practices**
- Proper use of packages vs standalone procedures/functions.
- Package organization (specification vs body separation).
- Procedure/function length and complexity (avoid overly long procedures).
- Proper use of %TYPE and %ROWTYPE for variable declarations.
- Proper cursor management (explicit vs implicit cursors).
- Proper use of collections (VARRAY, NESTED TABLE, ASSOCIATIVE ARRAY).
- Bulk operations (BULK COLLECT, FORALL) for performance.
- Proper use of DETERMINISTIC, PARALLEL_ENABLE for functions.
- Code reusability and modularity.

# 5. **General Exception Handling**
# - Proper use of EXCEPTION blocks.
# - Avoid WHEN OTHERS without proper logging/error handling.
# - Specific exception handling (NO_DATA_FOUND, TOO_MANY_ROWS, DUP_VAL_ON_INDEX, etc.).
# - Proper error logging and propagation.
# - Use of RAISE_APPLICATION_ERROR with meaningful error codes and messages.
# - Proper use of EXCEPTION_INIT pragma for custom exceptions.

6. **General Transaction Control**
- Proper use of COMMIT and ROLLBACK.
- Avoid COMMIT in stored procedures (let caller control transactions).
- Proper transaction boundary management.
- Avoid autonomous transactions unless necessary.

7. **General Performance Considerations**
- Use of bind variables (avoid hardcoded values in SQL).
- Proper indexing considerations.
- Avoid row-by-row processing when bulk operations are possible.
- Proper use of hints only when necessary.
- Cursor reuse and proper cursor closing.
- Avoid unnecessary loops and iterations.

8. **General Security & Vulnerabilities**
- SQL injection risks (use of concatenated strings in dynamic SQL).
- Proper use of bind variables in dynamic SQL (EXECUTE IMMEDIATE with USING clause).
- Input validation and sanitization.
- Privilege management (avoid excessive privileges).
- Hardcoded credentials or sensitive data.
- Proper use of AUTHID DEFINER vs AUTHID CURRENT_USER.

9. **General Database-Specific Best Practices**
- Proper use of RETURNING clauses.
- Proper use of MERGE statements.
- Proper handling of NULL values.
- Date/time handling best practices.
- Proper use of sequences and identity columns.
- Proper use of TRIGGERs if applicable.

For each issue found, provide:
- Issue type (IFS Comment, IFS Naming, IFS Structure, Comment, Indentation, Naming, Structure, Exception, Transaction, Performance, Security, Database)
- Severity (High, Medium, Low)
  - HIGH: Commenting logic issues (missing START/FINISH pairs, wrong parameters, missing required comments, incorrect format structure)
  - LOW: Space differences or formatting variations in comments (extra spaces, spacing inconsistencies)
  - MEDIUM: Other comment-related issues that don't fall into HIGH or LOW categories
- Line number (if applicable)
- Description of the issue
- Suggested improvement with PL/SQL-specific recommendations

**CRITICAL RULES - DO NOT VIOLATE**:
1. **NEVER flag Core layer methods (with @Overriden or @Overtake) for C_ naming convention violations**. Methods like "New__", "New", "Get_Details" are valid if they have @Overriden/@Overtake annotations.
2. **ONLY check C_ naming convention for custom methods that are NEWLY ADDED and do NOT have @Overriden/@Overtake annotations**.

**IMPORTANT - When Generating Improved Code**:
- After analyzing the issues, generate a complete improved version of the PL/SQL code that addresses ALL the issues found.
- **CRITICAL for Improved Code**: 
  - **DO NOT change method names** that have @Overriden or @Overtake annotations. Keep their original names (e.g., if original is "New__", keep it as "New__" - do NOT change to "C_New__").
  - **ONLY rename methods** that are custom methods (newly added, no @Overriden/@Overtake) and currently don't follow C_ naming convention.
  - Preserve all Core layer method names exactly as they appear in the original code.
- The improved code should have proper comments, naming conventions (following IFS rules), formatting, exception handling, transaction control, and structure following Oracle PL/SQL best practices and IFS Custom Coding Standards.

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
            "type": "IFS Comment|IFS Naming|IFS Structure|Comment|Indentation|Naming|Structure|Exception|Transaction|Performance|Security|Database",
            "severity": "High|Medium|Low",
            "line": number or null,
            "description": "Issue description",
            "suggestion": "Suggested improvement with PL/SQL-specific recommendations"
        }}
    ],
    "overall_score": number (0-100),
    "recommendations": ["General PL/SQL-specific recommendations for improvement"],
    "improved_code": "Complete corrected version of the PL/SQL code with all issues fixed. IMPORTANT: Preserve all Core layer method names (with @Overriden/@Overtake) exactly as they appear in the original code - do NOT add C_ prefix to them. Only apply C_ naming to custom methods that are newly added and don't have @Overriden/@Overtake. Include proper comments, naming conventions (following IFS rules), formatting, exception handling, transaction control, and structure following Oracle PL/SQL best practices"
}}
"""
    
    def _generate_general_prompt(self, language: str, content: str) -> str:
        """Generate general prompt for non-PL/SQL languages"""
        return f"""
You are an expert code reviewer. Analyze the following {language} code and provide detailed feedback on best practices.

Code to analyze:
```{language.lower()}
{content}
```

Please provide a comprehensive analysis covering these areas:

1. **Code Comments & Documentation**
   - Missing docstrings/documentation
   - File/module header comments

2. **Indentation & Formatting**
   - Consistent indentation
   - Proper spacing and line breaks
   - Style guide compliance ({self._get_style_guide(language)})

3. **Naming Conventions**
   - Variable names (camelCase, snake_case, etc.)
   - Function/method names
   - Class names
   - Constants

4. **Code Structure & Best Practices**
   - Function/class length and complexity
   - Code organization
   - Error handling
   - Performance considerations

5. **Security & Vulnerabilities**
   - Hardcoded credentials
   - SQL injection risks
   - Input validation
   - Other security issues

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
}}
"""

    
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
