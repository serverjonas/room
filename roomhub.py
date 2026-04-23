# main app.py
from flask import Flask, request, redirect, send_from_directory, render_template, abort
import os
import json
import importlib.util

BASE_DIR = os.path.dirname(__file__)

TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

MODULE_DIR = os.path.join(BASE_DIR, "modules")




app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=os.path.join(BASE_DIR, "static"))



app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024 * 1024  # 50GB

ALLOWED_EXTENSIONS = {'.html', '.css', '.js', '.png', '.jpg', '.ico', '.svg', '.txt'}







def load_modules():

    config_path = os.path.join(BASE_DIR, "modules.json")

    if not os.path.isfile(config_path):

        print("❌ modules.json fehlt")

        return



    with open(config_path) as f:

        modules = json.load(f)



    for name, cfg in modules.items():

        try:

            module_path = os.path.join(MODULE_DIR, cfg["pfad"], "app.py")

            spec = importlib.util.spec_from_file_location(f"modules.{name}", module_path)

            module = importlib.util.module_from_spec(spec)

            spec.loader.exec_module(module)

            app.register_blueprint(module.bp, url_prefix=cfg["url"])

            print(f"✅ Modul geladen: {name} -> {cfg['url']}")

        except Exception as e:

            print(f"❌ Modul {name} konnte nicht geladen werden:", e)



load_modules()




@app.errorhandler(404)

def page_not_found(e):
    return render_template("404.html"), 404



@app.errorhandler(403)
def forbidden(e):
    return render_template("403.html"), 403



@app.errorhandler(401)
def not_logged_in(e):
    return render_template("not_logged_in.html"), 401



@app.errorhandler(418)
def tea(e):
    return render_template("418.html"), 418







@app.route("/", defaults={"path": ""})

@app.route("/<path:path>")

def hub(path):

    ua = request.headers.get("User-Agent", "")




    if path == "" :
        return redirect("/hub")

    # NUR static files erlauben

    ext = os.path.splitext(path)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        return abort(404)



    file_path = os.path.join(BASE_DIR, path)

    if os.path.isfile(file_path):

        return send_from_directory(BASE_DIR, path)



    return abort(404)







if __name__ == "__main__":

    print("Debug mode:")

    app.run(host="0.0.0.0", port=5000, debug=True)