import tempfile
import subprocess
import os
import re
import sys
import contextlib

def detect_language(code):
    code = code.strip()
    if not code:
        return 'unknown'
    lower_code = code.lower()

    # Detect C++ before C
    if '#include' in code and ('<iostream>' in code or 'std::' in code or 'cout' in code or 'cin' in code):
        return 'cpp'

    # Detect C/C++ function signature (fragment)
    c_func_pattern = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_\s\*]*\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\([^)]*\)\s*\{', re.MULTILINE)
    if c_func_pattern.search(code):
        if 'printf' in code or '#include <stdio.h>' in code:
            return 'c'
        if 'cout' in code or 'cin' in code or 'std::' in code:
            return 'cpp'
        return 'c'

    # Python detection
    if 'def ' in code or 'import ' in code or (code.startswith('class ') and ':' in code):
        return 'python'

    # Generic C detection
    if '#include' in code or 'printf(' in code or 'scanf(' in code:
        return 'c'

    # Java detection more robust: look for class and main or System.out
    if re.search(r'public\s+(class|interface|enum)\s', code) or 'public static void main' in code or 'System.out.println' in code:
        return 'java'

    return 'unknown'


def wrap_code_fragment(code, language):
    code = code.strip()

    def contains_main(code_str):
        return re.search(r'\bmain\s*\(', code_str) is not None

    if language == 'python':
        # No wrapping needed
        return code

    elif language == 'c':
        if contains_main(code):
            return code
        # Add includes only if not present
        includes = ''
        if '#include' not in code:
            includes = '#include <stdio.h>\n'
        return f"{includes}int main() {{\n{code}\nreturn 0;\n}}"

    elif language == 'cpp':
        if contains_main(code):
            return code
        includes = ''
        if '#include' not in code:
            includes = '#include <iostream>\nusing namespace std;\n'
        return f"{includes}int main() {{\n{code}\nreturn 0;\n}}"

    elif language == 'java':
        if 'class' in code and contains_main(code):
            return code
        return f"public class TestFragment {{\n  public static void main(String[] args) {{\n{code}\n  }}\n}}"

    else:
        return code


def analyze_code(code, language):
    if not code.strip():
        return 'No code provided.'

    wrapped_code = wrap_code_fragment(code, language)

    if language == 'python':
        try:
            compile(wrapped_code, '<string>', 'exec')
            return 'No syntax errors detected. (Optimization suggestions coming soon.)\n[Detected: Python]'
        except Exception as e:
            return f'Error detected: {e}\n[Detected: Python]'

    elif language in ('c', 'cpp', 'java'):
        suffix_map = {'c': '.c', 'cpp': '.cpp', 'java': '.java'}
        compiler_map = {'c': 'gcc', 'cpp': 'g++', 'java': 'javac'}
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix_map[language], mode='w', encoding='utf-8') as f:
                f.write(wrapped_code)
                temp_path = f.name

            # Run compiler with syntax check flags
            if language == 'java':
                # javac creates class files, delete afterward
                result = subprocess.run([compiler_map[language], temp_path], capture_output=True, text=True, timeout=5)
            else:
                # for C/C++, use -fsyntax-only to just check syntax
                result = subprocess.run([compiler_map[language], '-fsyntax-only', temp_path], capture_output=True, text=True, timeout=5)

            os.unlink(temp_path)

            if result.returncode == 0:
                return f'No syntax errors detected.\n[Detected: {language.upper()}]'
            else:
                return f'Error detected:\n{result.stderr.strip()}\n[Detected: {language.upper()}]'

        except subprocess.TimeoutExpired:
            return f'Error: Syntax check timed out.\n[Detected: {language.upper()}]'
        except Exception as e:
            return f'{language.upper()} analysis failed: {e}\n[Detected: {language.upper()}]'

    else:
        return 'Language not recognized or not supported yet.'


def main():
    print("Code Analyzer - Command Line Version")
    print("Enter your code below. Press Ctrl+Z to submit:\n")

    code_lines = []
    try:
        while True:
            line = input()
            code_lines.append(line)
    except EOFError:
        pass
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
        sys.exit(0)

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
