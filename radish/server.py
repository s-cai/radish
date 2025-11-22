"""Basic HTTP server for Radish - a Redis-like key-value store."""

import time
from flask import Flask, request, jsonify

from radish.storage import Storage, NO_SUCH_KEY, NO_EXPIRY_SET

app = Flask(__name__)

# Initialize storage
storage = Storage()


@app.route("/", methods=["GET"])
def get_value():
    """GET endpoint to retrieve a value by key.
    
    Query parameter: ?key=<key>
    """
    key = request.args.get("key")
    
    if key is None:
        return jsonify({"error": "Missing 'key' query parameter"}), 400
    
    value = storage.get(key, now=time.time())
    if value is None:
        return jsonify({"error": "Key not found"}), 404
    
    return jsonify({"key": key, "value": value}), 200


@app.route("/", methods=["POST"])
def set_value():
    """POST endpoint to set a key-value pair.
    
    JSON body: {"key": "...", "value": "...", "ttl": ...} (ttl is optional)
    """
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400
    
    key = data.get("key")
    value = data.get("value")
    ttl = data.get("ttl")
    
    if key is None or value is None:
        return jsonify({"error": "Missing 'key' or 'value' in JSON body"}), 400
    
    storage.set(key, value, ttl=ttl, now=time.time())
    return jsonify({"key": key, "value": value}), 201


@app.route("/", methods=["DELETE"])
def delete_value():
    """DELETE endpoint to remove a key-value pair.
    
    Query parameter: ?key=<key>
    """
    key = request.args.get("key")
    
    if key is None:
        return jsonify({"error": "Missing 'key' query parameter"}), 400
    
    if not storage.delete(key):
        return jsonify({"error": "Key not found"}), 404
    
    return jsonify({"message": f"Key '{key}' deleted"}), 200


@app.route("/ttl", methods=["GET"])
def get_ttl():
    """GET endpoint to retrieve the time-to-live for a key.
    
    Query parameter: ?key=<key>
    
    Returns:
        -2 if key doesn't exist
        -1 if key exists but has no expiry set
        Remaining TTL in seconds (>= 0) if expiry is set
    """
    key = request.args.get("key")
    
    if key is None:
        return jsonify({"error": "Missing 'key' query parameter"}), 400
    
    ttl = storage.get_ttl(key, now=time.time())
    
    # Convert special flag objects to numeric values for JSON serialization
    if ttl is NO_SUCH_KEY:
        ttl_value = -2.0
    elif ttl is NO_EXPIRY_SET:
        ttl_value = -1.0
    else:
        ttl_value = ttl
    
    return jsonify({"key": key, "ttl": ttl_value}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

