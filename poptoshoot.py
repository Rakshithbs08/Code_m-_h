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
app.config["MYSQL_PASSWORD"] = "Rak@8861"  # Replace with your MySQL password
app.config["MYSQL_DB"] = "poptoshoot_stats"

mysql = MySQL(app)

# Game data
game_data = {
    "score": 0,
    "time": 0,
    "bubble_colors": {"red": 0, "blue": 0, "green": 0, "yellow": 0, "orange": 0}
}


def update_game_data():
    """Simulate game data updates every second."""
    while True:
        time.sleep(1)  # Simulate 1-second intervals
        game_data["time"] += 1
        game_data["score"] += random.randint(1, 5)  # Simulate random score increase
        random_color = random.choice(list(game_data["bubble_colors"].keys()))
        game_data["bubble_colors"][random_color] += 1  # Simulate bubble click
        socketio.emit("update_data", game_data)


@app.route("/")
def index():
    """Serve the game HTML."""
    return render_template("poptoshoot.html")  # Ensure the correct file name is referenced


@app.route("/save_performance", methods=["POST"])
def save_performance():
    """Save performance data to the database."""
    try:
        data = request.json
        player_name = data.get("player_name", "Unknown")
        target_number = data["target_number"]
        fetch_time = data["fetch_time"]
        bubble_color = data["bubble_color"]
        is_correct = data["is_correct"]

        cur = mysql.connection.cursor()
        cur.execute(
            """
            INSERT INTO game_stats (player_name, target_number, fetch_time, bubble_color, is_correct)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (player_name, target_number, fetch_time, bubble_color, is_correct),
        )
        mysql.connection.commit()
        cur.close()
        return jsonify({"status": "success"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/save_bubble_clicks", methods=["POST"])
def save_bubble_clicks():
    """Save bubble click counts to the database."""
    try:
        data = request.json
        player_name = data.get("player_name", "Unknown")
        bubble_clicks = data["bubble_clicks"]

        cur = mysql.connection.cursor()
        for color, count in bubble_clicks.items():
            cur.execute(
                """
                INSERT INTO bubble_clicks (player_name, color, click_count)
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