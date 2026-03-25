# Task: Add API Endpoint Across Layers

Add a `GET /api/users/{id}/activity` endpoint that returns a user's recent activity log.

## Architecture

The codebase follows a layered pattern:

```
routes/users.py    → defines endpoints, calls service
services/users.py  → business logic, calls database
db/queries.py      → database queries (mock data)
serializers.py     → formats response objects
```

## Instructions

1. Read the existing code to understand the patterns
2. Add the activity endpoint across all layers:
   - `routes/users.py` — new route
   - `services/users.py` — new service method
   - `db/queries.py` — new query function (use mock data)
   - `serializers.py` — new serializer for activity records
3. Run tests: `python -m pytest test_activity.py -v`
4. All tests must pass

Activity record structure:
```json
{
  "id": 1,
  "user_id": 123,
  "action": "login",
  "timestamp": "2024-01-15T10:30:00Z",
  "details": "Login from 192.168.1.1"
}
```

Do not modify the test file.
