from flask import Flask, render_template, jsonify, request
import random
import time

app = Flask(__name__)

# Game state
game_state = {
    "score": 0,
    "clicks": 0,
    "hint_color": None,
    "color_names": ["Red", "Orange", "Green", "Blue", "Purple", "Pink"],
    "start_time": 0,
    "click_timings": {color: {"total_time": 0, "count": 0} for color in ["Red", "Orange", "Green", "Blue", "Purple", "Pink"]}
}

@app.route("/")
def index():
    return render_template("matchmania1.html")

@app.route("/get_hint", methods=["GET"])
def get_hint():
    # Select a new hint color and start timer
    game_state["hint_color"] = random.choice(game_state["color_names"])
    game_state["start_time"] = time.time()
    return jsonify({"hint_color": game_state["hint_color"]})

@app.route("/process_click", methods=["POST"])
def process_click():
    data = request.json
    clicked_color = data.get("clicked_color")
    end_time = time.time()
    time_taken = end_time - game_state["start_time"]

    # Update game state based on click
    if clicked_color == game_state["hint_color"]:
        game_state["score"] += 1
    else:
        game_state["score"] = max(0, game_state["score"] - 1)

    game_state["clicks"] += 1

    # Track click timing
    if clicked_color in game_state["click_timings"]:
        game_state["click_timings"][clicked_color]["total_time"] += time_taken
        game_state["click_timings"][clicked_color]["count"] += 1

    # Calculate average time per color
    average_times = {
        color: (data["total_time"] / data["count"]) if data["count"] > 0 else 0
        for color, data in game_state["click_timings"].items()
    }

    # Return updated game state
    return jsonify({
        "score": game_state["score"],
        "clicks": game_state["clicks"],
        "time_taken": time_taken,
        "click_timings": {
            color: {
                "total_time": game_state["click_timings"][color]["total_time"],
                "average_time": average_times[color]
            }
            for color in game_state["click_timings"]
        }
    })

if __name__ == "__main__":
    app.run(debug=True)