from flask import Flask, jsonify, request

app = Flask(__name__)

# Simulated User Database & Quota Store
users_db = {
    "user_001": {
        "name": "Muhammad Adnan",
        "plan": "Monthly Smart 100GB",
        "total_quota_mb": 102400,  # 100 GB in MBs
        "consumed_mb": 82000,       # 80%+ Data Used
        "saver_mode": True,
        "speed_limit_kbps": 100000  # 100 Mbps Normal Speed
    }
}

@app.route('/api/v1/user/status', methods=['GET'])
def get_user_status():
    user = users_db.get("user_001")
    usage_ratio = user["consumed_mb"] / user["total_quota_mb"]
    
    # Smart Data Throttling Logic
    if usage_ratio >= 0.80 and user["saver_mode"]:
        user["speed_limit_kbps"] = 2048  # Auto Throttle to 2 Mbps
        status = "SMART_SAVER_THROTTLED"
    else:
        status = "FULL_SPEED_NORMAL"

    return jsonify({
        "status": "success",
        "user_name": user["name"],
        "plan": user["plan"],
        "remaining_gb": round((user["total_quota_mb"] - user["consumed_mb"]) / 1024, 2),
        "usage_percentage": round(usage_ratio * 100, 1),
        "current_speed_allocated": f"{user['speed_limit_kbps'] / 1024} Mbps",
        "throttle_state": status
    })

@app.route('/api/v1/sim/activate', methods=['POST'])
def activate_esim():
    return jsonify({
        "status": "success",
        "message": "eSIM Profile Generated Successfully",
        "iccid": "8992100000123456789F",
        "partner": "J.A.G Telecom - Powered by Wholesale Partner"
    })

if __name__ == '__main__':
    print("🚀 J.A.G Telecom Prototype API Engine Running...")
    app.run(host='0.0.0.0', port=5000, debug=True)
