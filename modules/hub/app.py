from flask import Blueprint, render_template, request, jsonify
import time, json, os, requests

BASE = os.path.dirname(__file__)

bp = Blueprint(
    "hub",
    __name__,
    template_folder=os.path.join(BASE, "templates"),
    static_folder=os.path.join(BASE, "static")
)

LIGHT_IP = "192.168.2.173"
STATE_FILE = "state.json"


# -------------------------
# STATE HANDLING
# -------------------------
def load_state():
    if not os.path.exists(STATE_FILE):
        return {
            "pos": 0.5,      # 0-1
            "dir": 1,        # 1 up, -1 down
            "running": True
        }
    with open(STATE_FILE) as f:
        return json.load(f)


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


state = load_state()


# -------------------------
# SHELLY CONTROL
# -------------------------
def shelly_set_brightness(percent):
    # Placeholder: hier würdest du echtes dimming nutzen
    try:
        url = f"http://{LIGHT_IP}/rpc/Light.Set"
        requests.post(url, json={"id": 0, "brightness": percent}, timeout=1)
    except:
        pass


# -------------------------
# PHYSICS ENGINE (Light Cycle)
# -------------------------
def update_cycle():
    global state

    if not state["running"]:
        return

    step = 0.01 * state["dir"]

    state["pos"] += step

    if state["pos"] >= 1:
        state["pos"] = 1
        state["dir"] = -1
    elif state["pos"] <= 0:
        state["pos"] = 0
        state["dir"] = 1

    save_state(state)


# -------------------------
# ROUTES
# -------------------------
@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/api/state")
def get_state():
    update_cycle()
    return jsonify(state)


@bp.route("/api/set_target", methods=["POST"])
def set_target():
    global state
    target = float(request.json["value"])
    state["target"] = target
    save_state(state)
    return ("", 204)


@bp.route("/api/calibrate", methods=["POST"])
def calibrate():
    global state
    state = {
        "pos": 0.5,
        "dir": 1,
        "running": True
    }
    save_state(state)
    return ("OK", 200)


