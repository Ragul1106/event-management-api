from flask import Flask, request
from flask_restful import Resource, Api
from datetime import datetime

app = Flask(__name__)
api = Api(app)

events = {}
event_id_counter = 1


def validate_date(date_str):
    """Validate date format as YYYY-MM-DD"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


class EventListAPI(Resource):
    def get(self):
        return {"events": list(events.values())}, 200

    def post(self):
        global event_id_counter
        data = request.get_json()

        # Validation
        if not data or "name" not in data or "date" not in data or "location" not in data:
            return {"message": "Name, Date, and Location are required"}, 400

        if not validate_date(data["date"]):
            return {"message": "Date must be in YYYY-MM-DD format"}, 400

        event = {
            "id": event_id_counter,
            "name": data["name"],
            "date": data["date"],
            "location": data["location"]
        }
        events[event_id_counter] = event
        event_id_counter += 1

        return {"message": "Event created successfully", "event": event}, 201


class EventAPI(Resource):
    def get(self, id):
        event = events.get(id)
        if not event:
            return {"message": "Event not found"}, 404
        return event, 200

    def put(self, id):
        data = request.get_json()
        event = events.get(id)
        if not event:
            return {"message": "Event not found"}, 404

        if "date" in data and not validate_date(data["date"]):
            return {"message": "Date must be in YYYY-MM-DD format"}, 400

        event["name"] = data.get("name", event["name"])
        event["date"] = data.get("date", event["date"])
        event["location"] = data.get("location", event["location"])
        events[id] = event

        return {"message": "Event updated", "event": event}, 200

    def delete(self, id):
        if id not in events:
            return {"message": "Event not found"}, 404

        del events[id]
        return {"message": "Event deleted"}, 200


api.add_resource(EventListAPI, "/events")
api.add_resource(EventAPI, "/events/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)
