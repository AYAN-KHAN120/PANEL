from flask import Flask, render_template_string, request, redirect, url_for, Response
import os
import subprocess
from threading import Thread

mb_conf = {
    'SCRIPT_DIR': 'mb_scripts',
    'INSTANCE_DIR': 'mb_instances'
}

os.makedirs(mb_conf['SCRIPT_DIR'], exist_ok=True)
os.makedirs(mb_conf['INSTANCE_DIR'], exist_ok=True)

app = Flask(__name__)

BASIC_USERNAME = "AYAN"
BASIC_PASSWORD = "MAHABHARAT/@123"

def check_auth(auth):
    return auth and auth.username == BASIC_USERNAME and auth.password == BASIC_PASSWORD

@app.before_request
def require_auth():
    auth = request.authorization
    if not check_auth(auth):
        return Response('Authentication required', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})

processes = {}

template = """
<!DOCTYPE html>
<html>
    <head>
        <title>MAHABHARAT BOTS</title>
        <style>
            body { font-family: Arial; margin: 30px; background: #fafafa; }
            h2 { color: #333; }
            .box { padding: 15px; background: white; border-radius: 5px;
                   box-shadow: 0 0 10px rgba(0,0,0,0.1); margin-bottom: 20px; }
            input, select, button { padding: 8px; margin: 5px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            table, th, td { border: 1px solid #aaa; padding: 8px; }
            th { background: #eee; }
        </style>
    </head>
    <body>
        <h2>MAHABHARAT BOTS - Panel</h2>

        <div class="box">
            <h3>Create New Script</h3>
            <form method="POST" action="/create_script">
                <input type="text" name="script_name" placeholder="script.py" required>
                <br>
                <textarea name="content" rows="6" cols="60" placeholder="Python code here"></textarea>
                <br>
                <button type="submit">Create Script</button>
            </form>
        </div>

        <div class="box">
            <h3>Upload Script</h3>
            <form method="POST" enctype="multipart/form-data" action="/upload_script">
                <input type="file" name="file" required>
                <button type="submit">Upload</button>
            </form>
        </div>

        <div class="box">
            <h3>Existing Scripts</h3>
            <form method="POST" action="/start_script">
                <select name="script">
                    {% for s in scripts %}
                        <option value="{{s}}">{{s}}</option>
                    {% endfor %}
                </select>
                <button type="submit">Start Script</button>
            </form>
        </div>

        <div class="box">
            <h3>Running Instances</h3>
            <table>
                <tr><th>Instance Name</th><th>Script</th><th>Status</th></tr>
                {% for inst, info in instances.items() %}
                <tr>
                    <td>{{inst}}</td>
                    <td>{{info['script']}}</td>
                    <td>{{info['process'].poll()}}</td>
                </tr>
                {% endfor %}
            </table>
        </div>

    </body>
</html>
"""

def run_script(instance_name, script_path):
    log_file = os.path.join(mb_conf['INSTANCE_DIR'], f"{instance_name}.log")
    with open(log_file, "w") as log:
        process = subprocess.Popen(["python", script_path], stdout=log, stderr=log)
        processes[instance_name] = {"process": process, "script": script_path}

@app.route("/")
def index():
    scripts = os.listdir(mb_conf['SCRIPT_DIR'])
    return render_template_string(template, scripts=scripts, instances=processes)

@app.route("/create_script", methods=["POST"])
def create_script():
    name = request.form['script_name']
    content = request.form['content']
    path = os.path.join(mb_conf['SCRIPT_DIR'], name)
    with open(path, "w") as f:
        f.write(content)
    return redirect(url_for('index'))

@app.route("/upload_script", methods=["POST"])
def upload_script():
    file = request.files['file']
    if file:
        path = os.path.join(mb_conf['SCRIPT_DIR'], file.filename)
        file.save(path)
    return redirect(url_for('index'))

@app.route("/start_script", methods=["POST"])
def start_script():
    script = request.form['script']
    instance_name = script.replace(".py", "") + "_instance"
    script_path = os.path.join(mb_conf['SCRIPT_DIR'], script)
    thread = Thread(target=run_script, args=(instance_name, script_path))
    thread.start()
    return redirect(url_for('index'))

if __name__ == "__main__":
    host = "0.0.0.0"
    port = int(os.environ.get("PORT", 8080))
    print(f"Starting panel on http://{host}:{port}")
    app.run(host=host, port=port, threaded=True)
