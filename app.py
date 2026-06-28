from flask import Flask, jsonify, request

app = Flask(__name__)

# Simulated data
class Event:
    def __init__(self, id, title):
        self.id = id
        self.title = title

    def to_dict(self):
        return {"id": self.id, "title": self.title}

# In-memory "database"
events = [
    Event(1, "Tech Meetup"),
    Event(2, "Python Workshop")
]

def find_event(event_id):
    """Return the event with the matching ID, or None if it does not exist."""
    return next((event for event in events if event.id == event_id), None)


def validate_title(data):
    """Make sure the JSON body includes a non-empty title."""
    title = data.get("title") if isinstance(data, dict) else None

    if not isinstance(title, str) or not title.strip():
        return None, (jsonify({"error": "Event title is required"}), 400)

    return title.strip(), None


@app.route("/")
def welcome():
    return jsonify({"message": "Welcome to the Event Management API"})


@app.route("/events", methods=["GET"])
def get_events():
    return jsonify([event.to_dict() for event in events])


@app.route("/events", methods=["POST"])
def create_event():
    data = request.get_json(silent=True)
    title, error = validate_title(data)

    if error:
        return error

    # New IDs are one greater than the current highest ID in memory.
    next_id = max((event.id for event in events), default=0) + 1
    event = Event(next_id, title)
    events.append(event)

    return jsonify(event.to_dict()), 201


@app.route("/events/<int:event_id>", methods=["PATCH"])
def update_event(event_id):
    event = find_event(event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    data = request.get_json(silent=True)
    title, error = validate_title(data)

    if error:
        return error

    event.title = title

    return jsonify(event.to_dict()), 200


@app.route("/events/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    event = find_event(event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    events.remove(event)

    return "", 204

if __name__ == "__main__":
    app.run(debug=True)
