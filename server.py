import http.server
import socketserver
import urllib.parse
import subprocess
import json
import os

PORT = 8000

class TerminalUIHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.path = '/index.html'
        return super().do_GET()

    def do_POST(self):
        if self.path == '/run':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                filename = data.get('filename', '').strip()
                
                # If the user accidentally types the full command instead of just filename
                if filename.startswith('python3 predict.py '):
                    filename = filename.replace('python3 predict.py ', '').strip()
                elif filename.startswith('python predict.py '):
                    filename = filename.replace('python predict.py ', '').strip()
                
                import shlex
                try:
                    args = shlex.split(filename)
                except ValueError:
                    args = [filename]
                
                if not args:
                    response = {"output": "Error: Please provide a filename.\n"}
                    self._send_json(response)
                    return
                
                actual_filename = args[0]
                
                # Check if file exists to prevent arbitrary command injection issues
                if not os.path.exists(actual_filename):
                    response = {"output": f"Error: File '{actual_filename}' not found in the current directory.\n"}
                    self._send_json(response)
                    return
                
                valid_flags = [arg for arg in args[1:] if arg == '--self-heal']
                
                # Run the prediction script
                try:
                    result = subprocess.run(
                        ['python3', 'predict.py', actual_filename] + valid_flags,
                        capture_output=True,
                        text=True,
                        check=True
                    )
                    output = result.stdout
                except subprocess.CalledProcessError as e:
                    output = e.stdout + "\n" + e.stderr
                except Exception as e:
                    output = str(e)
                
                response = {"output": output}
                self._send_json(response)
                
            except json.JSONDecodeError:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Invalid JSON")
        else:
            self.send_response(404)
            self.end_headers()

    def _send_json(self, response_dict):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response_dict).encode('utf-8'))

# Allow reusing the address to avoid common Address in use error
socketserver.TCPServer.allow_reuse_address = True

with socketserver.TCPServer(("", PORT), TerminalUIHandler) as httpd:
    print(f"Serving terminal UI at http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
