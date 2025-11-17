from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))


######################################################################
# RETURN HEALTH OF THE APP
######################################################################
@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200


######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################
@app.route("/count")
def count():
    """Return length of data"""
    if data:
        return jsonify(length=len(data)), 200
    return {"Message": "Internal server error"}, 500


######################################################################
# GET ALL PICTURES
######################################################################
@app.route("/picture", methods=["GET"])
def get_pictures():
    """Return all pictures as JSON"""
    if data:
        return jsonify(data), 200
    else:
        return jsonify({"Message": "No pictures found"}), 404


######################################################################
# GET A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["GET"])
def get_picture_by_id(id):
    """Return a single picture by its ID"""
    picture = next((item for item in data if item.get("id") == id), None)
    if picture:
        return jsonify(picture), 200
    else:
        return jsonify({"Message": "Picture not found"}), 404


######################################################################
# CREATE A PICTURE
######################################################################
@app.route("/picture", methods=["POST"])
def create_picture():
    """Create a new picture"""
    if not request.is_json:
        return jsonify({"Message": "Request must be JSON"}), 400

    new_picture = request.get_json()
    existing_id = new_picture.get("id")

    # Prevent duplicate IDs
    if any(p["id"] == existing_id for p in data):
        return jsonify({"Message": f"picture with id {existing_id} already present"}), 302

    data.append(new_picture)
    return jsonify(new_picture), 201


######################################################################
# UPDATE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["PUT"])
def update_picture(id):
    """Update an existing picture by ID"""
    picture = next((item for item in data if item.get("id") == id), None)
    if not picture:
        return jsonify({"Message": "Picture not found"}), 404

    updated_data = request.get_json()
    for key, value in updated_data.items():
        picture[key] = value

    return jsonify(picture), 200


######################################################################
# DELETE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    """Delete a picture by ID"""
    global data
    picture = next((item for item in data if item.get("id") == id), None)
    if not picture:
        return jsonify({"Message": "Picture not found"}), 404

    data = [p for p in data if p.get("id") != id]
    return "", 204
