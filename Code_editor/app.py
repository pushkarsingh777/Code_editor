from flask import Flask, render_template_string, request, jsonify
import sys
from io import StringIO
import traceback
import subprocess
import os
import tempfile
import shutil

app = Flask(__name__)

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Code Editor</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/theme/monokai.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1e1e1e;
            color: #d4d4d4;
            height: 100vh;
            display: flex;
            flex-direction: column;
        }
        .header {
            background: #2d2d30;
            padding: 15px 20px;
            border-bottom: 1px solid #3e3e42;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 {
            font-size: 20px;
            font-weight: 500;
        }
        .controls {
            display: flex;
            gap: 10px;
            align-items: center;
        }
        select, button {
            padding: 8px 16px;
            border: none;
            border-radius: 4px;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s;
        }
        select {
            background: #3e3e42;
            color: #d4d4d4;
        }
        button {
            background: #0e639c;
            color: white;
            font-weight: 500;
        }
        button:hover {
            background: #1177bb;
        }
        button:active {
            transform: scale(0.98);
        }
        .container {
            display: flex;
            flex: 1;
            overflow: hidden;
        }
        .editor-section {
            flex: 1;
            display: flex;
            flex-direction: column;
            border-right: 1px solid #3e3e42;
        }
        .section-header {
            background: #252526;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 500;
            border-bottom: 1px solid #3e3e42;
        }
        .CodeMirror {
            flex: 1;
            font-size: 14px;
            height: auto;
        }
        .output-section {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: #1e1e1e;
        }
        .output-content {
            flex: 1;
            padding: 20px;
            overflow-y: auto;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 14px;
            line-height: 1.6;
        }
        .output-content pre {
            margin: 0;
            white-space: pre-wrap;
            word-wrap: break-word;
        }
        .error {
            color: #f48771;
        }
        .success {
            color: #4ec9b0;
        }
        .loading {
            color: #dcdcaa;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Code Editor</h1>
        <div class="controls">
            <select id="language">
                <option value="python">Python</option>
                <option value="javascript">JavaScript</option>
                <option value="c">C</option>
                <option value="cpp">C++</option>
                <option value="java">Java</option>
            </select>
            <button id="runBtn">▶ Run Code</button>
            <button id="clearBtn">Clear</button>
        </div>
    </div>
    
    <div class="container">
        <div class="editor-section">
            <div class="section-header">Editor</div>
            <textarea id="code"></textarea>
        </div>
        
        <div class="output-section">
            <div class="section-header">Output</div>
            <div class="output-content" id="output">
                <pre class="success">Ready to run your code...</pre>
            </div>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/codemirror.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/python/python.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/javascript/javascript.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.2/mode/clike/clike.min.js"></script>
    
    <script>
        const editor = CodeMirror.fromTextArea(document.getElementById('code'), {
            mode: 'python',
            theme: 'monokai',
            lineNumbers: true,
            indentUnit: 4,
            indentWithTabs: false,
            lineWrapping: true,
            matchBrackets: true,
            autoCloseBrackets: true
        });

        editor.setValue(`# Welcome to Code Editor!\n# Write your Python code here\n\nprint("Hello, World!")\n\nfor i in range(5):\n    print(f"Number: {i}")`);

        const languageSelect = document.getElementById('language');
        const runBtn = document.getElementById('runBtn');
        const clearBtn = document.getElementById('clearBtn');
        const output = document.getElementById('output');

        languageSelect.addEventListener('change', (e) => {
            const lang = e.target.value;
            
            // Set editor mode
            if (lang === 'python') {
                editor.setOption('mode', 'python');
                editor.setValue(`# Welcome to Code Editor!\n# Write your Python code here\n\nprint("Hello, World!")\n\nfor i in range(5):\n    print(f"Number: {i}")`);
            } else if (lang === 'javascript') {
                editor.setOption('mode', 'javascript');
                editor.setValue(`// Welcome to Code Editor!\n// Write your JavaScript code here\n\nconsole.log("Hello, World!");\n\nfor (let i = 0; i < 5; i++) {\n    console.log(\`Number: \${i}\`);\n}`);
            } else if (lang === 'c') {
                editor.setOption('mode', 'text/x-csrc');
                editor.setValue(`// Welcome to Code Editor!\n// Write your C code here\n\n#include <stdio.h>\n\nint main() {\n    printf("Hello, World!\\n");\n    \n    for (int i = 0; i < 5; i++) {\n        printf("Number: %d\\n", i);\n    }\n    \n    return 0;\n}`);
            } else if (lang === 'cpp') {
                editor.setOption('mode', 'text/x-c++src');
                editor.setValue(`// Welcome to Code Editor!\n// Write your C++ code here\n\n#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, World!" << endl;\n    \n    for (int i = 0; i < 5; i++) {\n        cout << "Number: " << i << endl;\n    }\n    \n    return 0;\n}`);
            } else if (lang === 'java') {
                editor.setOption('mode', 'text/x-java');
                editor.setValue(`// Welcome to Code Editor!\n// Write your Java code here\n\npublic class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n        \n        for (int i = 0; i < 5; i++) {\n            System.out.println("Number: " + i);\n        }\n    }\n}`);
            }
        });

        runBtn.addEventListener('click', async () => {
            const code = editor.getValue();
            const language = languageSelect.value;
            
            output.innerHTML = '<pre class="loading">Running code...</pre>';
            
            if (language === 'javascript') {
                // Execute JavaScript in the browser
                try {
                    // Capture console.log output
                    let logs = [];
                    const originalLog = console.log;
                    console.log = function(...args) {
                        logs.push(args.map(arg => 
                            typeof arg === 'object' ? JSON.stringify(arg, null, 2) : String(arg)
                        ).join(' '));
                        originalLog.apply(console, args);
                    };
                    
                    // Execute the code
                    eval(code);
                    
                    // Restore console.log
                    console.log = originalLog;
                    
                    const outputText = logs.length > 0 ? logs.join('\\n') : 'Code executed successfully (no output)';
                    output.innerHTML = `<pre class="success">${outputText}</pre>`;
                } catch (error) {
                    output.innerHTML = `<pre class="error">Error: ${error.message}\\n${error.stack}</pre>`;
                }
            } else {
                // Execute Python on the server
                try {
                    const response = await fetch('/execute', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ code, language })
                    });
                    
                    const result = await response.json();
                    
                    if (result.error) {
                        output.innerHTML = `<pre class="error">Error:\\n${result.error}</pre>`;
                    } else {
                        output.innerHTML = `<pre class="success">${result.output || 'Code executed successfully (no output)'}</pre>`;
                    }
                } catch (error) {
                    output.innerHTML = `<pre class="error">Error: ${error.message}</pre>`;
                }
            }
        });

        clearBtn.addEventListener('click', () => {
            editor.setValue('');
            output.innerHTML = '<pre class="success">Editor cleared.</pre>';
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/execute', methods=['POST'])
def execute_code():
    data = request.get_json()
    code = data.get('code', '')
    language = data.get('language', 'python')
    
    if language == 'python':
        return execute_python(code)
    elif language == 'c':
        return execute_c(code)
    elif language == 'cpp':
        return execute_cpp(code)
    elif language == 'java':
        return execute_java(code)
    elif language == 'javascript':
        return jsonify({
            'output': None, 
            'error': 'JavaScript execution is handled in the browser.'
        })
    
    return jsonify({'output': None, 'error': 'Unsupported language'})

def execute_python(code):
    old_stdout = sys.stdout
    sys.stdout = captured_output = StringIO()
    
    try:
        exec(code)
        output = captured_output.getvalue()
        sys.stdout = old_stdout
        return jsonify({'output': output, 'error': None})
    except Exception as e:
        sys.stdout = old_stdout
        error_msg = traceback.format_exc()
        return jsonify({'output': None, 'error': error_msg})

def execute_c(code):
    temp_dir = tempfile.mkdtemp()
    try:
        source_file = os.path.join(temp_dir, 'program.c')
        executable = os.path.join(temp_dir, 'program')
        
        with open(source_file, 'w') as f:
            f.write(code)
        
        # Compile
        compile_process = subprocess.run(
            ['gcc', source_file, '-o', executable],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if compile_process.returncode != 0:
            return jsonify({
                'output': None,
                'error': f'Compilation Error:\n{compile_process.stderr}'
            })
        
        # Execute
        run_process = subprocess.run(
            [executable],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        output = run_process.stdout
        if run_process.stderr:
            output += '\nErrors:\n' + run_process.stderr
            
        return jsonify({'output': output, 'error': None})
        
    except subprocess.TimeoutExpired:
        return jsonify({'output': None, 'error': 'Execution timeout (5 seconds)'})
    except FileNotFoundError:
        return jsonify({'output': None, 'error': 'GCC compiler not found. Please install gcc.'})
    except Exception as e:
        return jsonify({'output': None, 'error': str(e)})
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def execute_cpp(code):
    temp_dir = tempfile.mkdtemp()
    try:
        source_file = os.path.join(temp_dir, 'program.cpp')
        executable = os.path.join(temp_dir, 'program')
        
        with open(source_file, 'w') as f:
            f.write(code)
        
        # Compile
        compile_process = subprocess.run(
            ['g++', source_file, '-o', executable],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if compile_process.returncode != 0:
            return jsonify({
                'output': None,
                'error': f'Compilation Error:\n{compile_process.stderr}'
            })
        
        # Execute
        run_process = subprocess.run(
            [executable],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        output = run_process.stdout
        if run_process.stderr:
            output += '\nErrors:\n' + run_process.stderr
            
        return jsonify({'output': output, 'error': None})
        
    except subprocess.TimeoutExpired:
        return jsonify({'output': None, 'error': 'Execution timeout (5 seconds)'})
    except FileNotFoundError:
        return jsonify({'output': None, 'error': 'G++ compiler not found. Please install g++.'})
    except Exception as e:
        return jsonify({'output': None, 'error': str(e)})
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def execute_java(code):
    temp_dir = tempfile.mkdtemp()
    try:
        # Extract class name from code
        import re
        class_match = re.search(r'public\s+class\s+(\w+)', code)
        if not class_match:
            return jsonify({
                'output': None,
                'error': 'No public class found. Java code must contain a public class.'
            })
        
        class_name = class_match.group(1)
        source_file = os.path.join(temp_dir, f'{class_name}.java')
        
        with open(source_file, 'w') as f:
            f.write(code)
        
        # Compile
        compile_process = subprocess.run(
            ['javac', source_file],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=temp_dir
        )
        
        if compile_process.returncode != 0:
            return jsonify({
                'output': None,
                'error': f'Compilation Error:\n{compile_process.stderr}'
            })
        
        # Execute
        run_process = subprocess.run(
            ['java', class_name],
            capture_output=True,
            text=True,
            timeout=5,
            cwd=temp_dir
        )
        
        output = run_process.stdout
        if run_process.stderr:
            output += '\nErrors:\n' + run_process.stderr
            
        return jsonify({'output': output, 'error': None})
        
    except subprocess.TimeoutExpired:
        return jsonify({'output': None, 'error': 'Execution timeout (5 seconds)'})
    except FileNotFoundError:
        return jsonify({'output': None, 'error': 'Java compiler not found. Please install JDK.'})
    except Exception as e:
        return jsonify({'output': None, 'error': str(e)})
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)