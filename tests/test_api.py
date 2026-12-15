def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_job_analysis(client):
    response = client.post("/api/v1/jobs/analyze", json={
        "job_description": "We are looking for a Python and FastAPI engineer with RAG and Docker experience."
    })
    assert response.status_code == 200
