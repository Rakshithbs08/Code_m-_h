from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
from flask_mysqldb import MySQL
import random
import time
import threading

app = Flask(__name__)
socketio = SocketIO(app)

# MySQL Configuration
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"  # Replace with your MySQL username
app.config["MYSQL_PASSWORD"] = ""  # Replace with your MySQL password
app.config["MYSQL_DB"] = "matchmania_stats"

mysql = MySQL(app)

# Game data
game_data = {
    "score": 0,
    "time": 60,
    "color_names": ["Red", "Blue", "Green", "Yellow", "Purple", "Orange"],
    "boxes_to_add": 3
}


def update_game_data():
    """Simulate game data updates every second."""
    while True:
        time.sleep(1)  # Simulate 1-second intervals
        if game_data["time"] > 0:
            game_data["time"] -= 1
        socketio.emit("update_data", game_data)


@app.route("/")
def index():
    """Serve the game HTML."""
    return render_template("matchmania2.html")


@app.route("/save_game_data", methods=["POST"])
def save_game_data():
    """Save game data (score and time) to the database."""
    try:
        data = request.json
        player_name = data.get("player_name", "Unknown")
        score = data["score"]
        time_left = data["time_left"]

        cur = mysql.connection.cursor()
        cur.execute(
            """
            INSERT INTO game_data (player_name, score, time_left)
            VALUES (%s, %s, %s)
            """,
            (player_name, score, time_left),
        )
        mysql.connection.commit()
        cur.close()
        return jsonify({"status": "success"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/save_color_clicks", methods=["POST"])
def save_color_clicks():
    """Save color click data to the database."""
    try:
        data = request.json
        player_name = data.get("player_name", "Unknown")
        color_clicks = data["color_clicks"]

        cur = mysql.connection.cursor()
        for color, count in color_clicks.items():
            cur.execute(
                """
                INSERT INTO color_clicks (player_name, color, click_count)
                VALUES (%s, %s, %s)
                """,
                (player_name, color, count),
            )
        mysql.connection.commit()
        cur.close()
        return jsonify({"status": "success"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    # Start the data update thread
    threading.Thread(target=update_game_data, daemon=True).start()
    socketio.run(app, debug=True)