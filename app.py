"""
FaceAuth Local - Face Authentication System
Run with: python app.py
Then open: http://localhost:5000
"""

import os
import json
import base64
import anthropic
from flask import Flask, request, jsonify, send_from_directory
from datetime import datetime

app = Flask(__name__, static_folder="static")

# ── Storage ──────────────────────────────────────────────────────────────────
USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return []

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/users", methods=["GET"])
def get_users():
    users = load_users()
    # Return users without photo data for listing (just avatar)
    return jsonify([{
        "id": u["id"],
        "name": u["name"],
        "added_at": u.get("added_at", ""),
        "photo_count": len(u.get("photos", [])),
        "avatar": u["photos"][0] if u.get("photos") else None
    } for u in users])

@app.route("/api/users", methods=["POST"])
def add_user():
    data = request.json
    name = data.get("name", "").strip()
    photos = data.get("photos", [])

    if not name:
        return jsonify({"error": "Name is required"}), 400
    if not photos:
        return jsonify({"error": "At least one photo is required"}), 400

    users = load_users()
    new_user = {
        "id": str(int(datetime.now().timestamp() * 1000)),
        "name": name,
        "photos": photos,  # list of base64 jpeg strings
        "added_at": datetime.now().strftime("%Y-%m-%d")
    }
    users.append(new_user)
    save_users(users)
    return jsonify({"success": True, "user": {"id": new_user["id"], "name": new_user["name"]}})

@app.route("/api/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    users = load_users()
    users = [u for u in users if u["id"] != user_id]
    save_users(users)
    return jsonify({"success": True})

@app.route("/api/authenticate", methods=["POST"])
def authenticate():
    data = request.json
    auth_photo = data.get("photo")  # base64 jpeg

    if not auth_photo:
        return jsonify({"authenticated": False, "error": "No photo provided"}), 400

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        return jsonify({"authenticated": False, "error": "ANTHROPIC_API_KEY not set in environment"}), 500

    users = load_users()
    if not users:
        return jsonify({"authenticated": False, "message": "No users enrolled", "checked": []})

    client = anthropic.Anthropic(api_key=api_key)
    results = []

    for user in users:
        ref_photos = user.get("photos", [])[:3]
        if not ref_photos:
            continue

        try:
            # Build content: reference images + auth image
            content = [
                {
                    "type": "text",
                    "text": f'You are a face verification system. Do these photos show the SAME person?\n\nReference photo(s) of registered user "{user["name"]}":'
                }
            ]
            for photo_b64 in ref_photos:
                content.append({
                    "type": "image",
                    "source": {"type": "base64", "media_type": "image/jpeg", "data": photo_b64}
                })
            content.append({"type": "text", "text": "Live authentication photo:"})
            content.append({
                "type": "image",
                "source": {"type": "base64", "media_type": "image/jpeg", "data": auth_photo}
            })
            content.append({
                "type": "text",
                "text": 'Compare the faces carefully — examine eye shape/distance, nose, jaw, cheekbones, overall face structure. Ignore lighting, angle, and expression differences.\n\nRespond with ONLY valid JSON, nothing else:\n{"match":true,"confidence":"high","reason":"..."}\nor\n{"match":false,"confidence":"high","reason":"..."}'
            })

            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=200,
                messages=[{"role": "user", "content": content}]
            )

            raw = "".join(b.text for b in response.content if hasattr(b, "text")).strip()
            # Extract JSON robustly
            import re
            m = re.search(r'\{[\s\S]*?\}', raw)
            if not m:
                results.append({"user": user["name"], "match": False, "confidence": "low", "reason": f"Parse error: {raw[:80]}"})
                continue

            result = json.loads(m.group(0))
            results.append({
                "user": user["name"],
                "user_id": user["id"],
                "match": result.get("match", False),
                "confidence": result.get("confidence", "low"),
                "reason": result.get("reason", "")
            })

            # Stop at first high/medium confidence match
            if result.get("match") and result.get("confidence") in ("high", "medium"):
                return jsonify({
                    "authenticated": True,
                    "matched_user": user["name"],
                    "confidence": result.get("confidence"),
                    "reason": result.get("reason", ""),
                    "checked": results
                })

        except Exception as e:
            results.append({"user": user["name"], "match": False, "confidence": "low", "reason": str(e)})

    return jsonify({
        "authenticated": False,
        "message": "No matching identity found",
        "checked": results
    })

if __name__ == "__main__":
    print("\n" + "="*52)
    print("  FaceAuth Local - Biometric Access Control")
    print("="*52)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\n⚠  WARNING: ANTHROPIC_API_KEY not set!")
        print("   Set it before running:")
        print("   Windows:  set ANTHROPIC_API_KEY=sk-ant-...")
        print("   Mac/Linux: export ANTHROPIC_API_KEY=sk-ant-...")
    print("\n✓  Server starting at: http://localhost:5000")
    print("   Open that URL in your browser\n")
    app.run(debug=False, port=5000)