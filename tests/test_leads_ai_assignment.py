def test_lead_creation_triggers_assignment_qualification_whatsapp_and_followups(
    client, auth_headers, agent, project
):
    response = client.post(
        "/api/leads",
        headers=auth_headers,
        json={
            "name": "Priya Buyer",
            "phone": "+919999999999",
            "email": "priya@example.com",
            "source": "WEBSITE",
            "project_id": project["id"],
            "budget": "1 crore",
            "purchase_timeline": "2 months",
        },
    )
    assert response.status_code == 200, response.text
    lead = response.json()
    assert lead["assigned_agent_id"] == agent["id"]
    assert lead["ai_category"] in {"HOT", "WARM", "COLD"}
    assert lead["ai_score"] is not None

    followups = client.get("/api/follow-ups", headers=auth_headers)
    assert followups.status_code == 200
    assert len(followups.json()) == 5

    leads = client.get("/api/leads", headers=auth_headers, params={"search": "Priya"})
    assert leads.status_code == 200
    assert leads.json()["total"] == 1


def test_explicit_mock_qualification_updates_lead(client, auth_headers, agent):
    created = client.post(
        "/api/leads",
        headers=auth_headers,
        json={"name": "Hot Lead", "phone": "+918888888888", "source": "GOOGLE"},
    ).json()
    response = client.post(
        "/api/ai/qualify-lead",
        headers=auth_headers,
        json={
            "lead_id": created["id"],
            "conversation_messages": [
                {
                    "role": "user",
                    "content": "I want to book a site visit and buy within 2 months. Budget 90 lakh.",
                }
            ],
            "project_details": {"name": "Skyline"},
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["category"] == "HOT"

