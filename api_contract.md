cat << 'EOF' > api_contract.md
# Tutoring Manager API Contract

## Status Codes
- `200 OK`: Successful GET or PUT
- `201 Created`: Successful POST
- `204 No Content`: Successful DELETE
- `400 Bad Request`: Domain/logic validation error (e.g., `score > max_score`)
- `404 Not Found`: Student, session, or mark ID does not exist
- `422 Unprocessable Entity`: Pydantic request schema validation failure

## Endpoints

### Students
- `POST /students` -> `201` (Create student)
- `GET /students` -> `200` (List all students)
- `GET /students/{student_id}` -> `200` / `404` (Get single student)
- `PUT /students/{student_id}` -> `200` / `404` (Update student)
- `DELETE /students/{student_id}` -> `204` / `404` (Delete student and cascade sessions/marks)

### Sessions
- `POST /students/{student_id}/sessions` -> `201` / `404` (Log tutoring session)
- `GET /students/{student_id}/sessions` -> `200` / `404` (List sessions for student)
- `DELETE /sessions/{session_id}` -> `204` / `404` (Delete session)

### Marks
- `POST /students/{student_id}/marks` -> `201` / `400` / `404` (Record test/assignment mark)
- `GET /students/{student_id}/marks` -> `200` / `404` (List marks for student)
- `DELETE /marks/{mark_id}` -> `204` / `404` (Delete mark)

### Analytics & Dashboard
- `GET /students/{student_id}/progress` -> `200` / `404` (Average percentage, trend, session hours)
- `GET /dashboard` -> `200` (Total students, total hours, total revenue, recent sessions)

## Score Trend Edge Cases
- **0 marks:** `average_percentage = None`, `trend = "insufficient_data"`
- **1 mark:** `average_percentage = round((score / max_score) * 100, 2)`, `trend = "insufficient_data"`
- **2+ marks (ordered chronologically):** Compare latest percentage against previous:
  - Delta `> +2.0%` -> `"improving"`
  - Delta `< -2.0%` -> `"declining"`
  - Otherwise -> `"stable"`
EOF

git add api_contract.md
git commit -m "Add REST API contract"