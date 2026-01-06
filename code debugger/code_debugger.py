import tempfile
import subprocess
import os
import re

def detect_language(code):
    code = code.strip()
    if not code:
        return 'unknown'
    # Improved heuristics for language detection
    # Check for C++ before C
    if '#include' in code and ('<iostream>' in code or 'std::' in code or 'cout' in code or 'cin' in code):
        return 'cpp'
    # Detect C/C++ function signature (fragment) before JS/Java
    c_func_pattern = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_\s\*]*\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)\s*\{', re.MULTILINE)
    if c_func_pattern.search(code):
        # Heuristic: if code contains printf, treat as C; if cout/cin/std::, treat as C++
        if 'printf' in code or '#include <stdio.h>' in code:
            return 'c'
        if 'cout' in code or 'cin' in code or 'std::' in code:
            return 'cpp'
        # Default to C if unsure
        return 'c'
    if 'def ' in code or 'import ' in code or (code.startswith('class ') and ':' in code):
        return 'python'
    if '#include' in code or 'printf(' in code or 'scanf(' in code:
        return 'c'
    if 'public static void main' in code or 'System.out.println' in code or code.strip().endswith('}'): 
        return 'java'
    return 'unknown'

def wrap_code_fragment(code, language):
    """
    Wraps code fragments in minimal valid boilerplate for syntax checking.
    """
    code = code.strip()
    if language == 'python':
        # Python: No wrapping needed, compile() works for fragments
        return code
    elif language == 'c':
        # C: Wrap in main if not already
        if 'main(' in code:
            return code
        return f"#include <stdio.h>\nint main() {{\n{code}\nreturn 0;\n}}"
    elif language == 'cpp':
        # C++: Wrap in main if not already
        if 'main(' in code:
            return code
        return f"#include <iostream>\nusing namespace std;\nint main() {{\n{code}\nreturn 0;\n}}"
    elif language == 'java':
        # Java: Wrap in class and main if not already
        if 'class' in code and 'main(' in code:
            return code
        return f"public class TestFragment {{\npublic static void main(String[] args) {{\n{code}\n}}\n}}"
    else:
        return code

def analyze_code(code, language):
    if not code.strip():
        return 'No code provided.'
    # Wrap code fragments for all languages
    wrapped_code = wrap_code_fragment(code, language)
    code = wrapped_code
    if language == 'python':
        try:
            compile(code, '<string>', 'exec')
            return 'No syntax errors detected. (Optimization suggestions coming soon.)\n[Detected: Python]'
        except Exception as e:
            return f'Error detected: {e}\n[Detected: Python]'
    elif language == 'c':
        # Try to use gcc to check for syntax errors
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.c', mode='w', encoding='utf-8') as f:
                f.write(code)
                temp_path = f.name
            result = subprocess.run(['gcc', '-fsyntax-only', temp_path], capture_output=True, text=True)
            os.unlink(temp_path)
            if result.returncode == 0:
                return 'No syntax errors detected.\n[Detected: C]'
            else:
                return f'Error detected:\n{result.stderr}\n[Detected: C]'
        except Exception as e:
            return f'C analysis failed: {e}\n[Detected: C]'
    elif language == 'cpp':
        # Try to use g++ to check for syntax errors
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.cpp', mode='w', encoding='utf-8') as f:
                f.write(code)
                temp_path = f.name
            result = subprocess.run(['g++', '-fsyntax-only', temp_path], capture_output=True, text=True)
            os.unlink(temp_path)
            if result.returncode == 0:
                return 'No syntax errors detected.\n[Detected: C++]'
            else:
                return f'Error detected:\n{result.stderr}\n[Detected: C++]'
        except Exception as e:
            return f'C++ analysis failed: {e}\n[Detected: C++]'
    elif language == 'java':
        # Try to use javac to check for syntax errors
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.java', mode='w', encoding='utf-8') as f:
                f.write(code)
                temp_path = f.name
            result = subprocess.run(['javac', temp_path], capture_output=True, text=True)
            os.unlink(temp_path)
            if result.returncode == 0:
                return 'No syntax errors detected.\n[Detected: Java]'
            else:
                return f'Error detected:\n{result.stderr}\n[Detected: Java]'
        except Exception as e:
            return f'Java analysis failed: {e}\n[Detected: Java]'
    else:
        return 'Language not recognized or not supported yet.'

def main():
    print("Code Analyzer - Command Line Version")
    print("Enter your code (Ctrl+Z on Windows to submit):")
    
    # Read multiline input from user
    code_lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        code_lines.append(line)
    
    code = '\n'.join(code_lines)
    
    if not code.strip():
        print("No code provided.")
        return
    
    detected_language = detect_language(code)
    print(f"\nDetected language: {detected_language}")
    
    result = analyze_code(code, detected_language)
    print("\nAnalysis Results:")
    print(result)

if __name__ == '__main__':
    main()