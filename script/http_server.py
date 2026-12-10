from flask import Flask, request, jsonify

app = Flask(__name__)
@app.route("/")
def home ():
	return "IoT HTTP Server OK"

@app.route ("/api/sensor/http", methods=["POST"])
def sensor_http():
	data = request.get_json(silent=True) or request.form.to_dict() or request.data.decode(errors="ignore")
	print("Data dari ESP:", data)
	return jsonify({"status": "ok"}), 200

app.run(host="0.0.0.0", port=80)
aaa
