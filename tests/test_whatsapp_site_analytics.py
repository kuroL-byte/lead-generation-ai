from datetime import datetime, timedelta, timezone


def test_whatsapp_webhook_stores_reply_and_updates_lead(client, auth_headers, agent):
    lead = client.post(
        "/api/leads",
        headers=auth_headers,
        json={"name": "Webhook User", "phone": "919777777777", "source": "FACEBOOK"},
    ).json()
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "from": "919777777777",
                                    "id": "wamid.1",
                                    "text": {"body": "Budget 85 lakh, want to buy in 2 months and visit."},
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }
    response = client.post("/api/webhooks/whatsapp", json=payload)
    assert response.status_code == 200, response.text
    assert response.json()["stored"] == 1

    refreshed = client.get(f"/api/leads/{lead['id']}", headers=auth_headers).json()
    assert refreshed["ai_category"] == "HOT"


def test_site_visit_creation_and_analytics_overview(client, auth_headers, agent, project):
    lead = client.post(
        "/api/leads",
        headers=auth_headers,
        json={
            "name": "Visit User",
            "phone": "+916666666666",
            "source": "INSTAGRAM",
            "project_id": project["id"],
        },
    ).json()
    visit_time = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    visit = client.post(
        "/api/site-visits",
        headers=auth_headers,
        json={"lead_id": lead["id"], "visit_datetime": visit_time, "notes": "Prefers evening"},
    )
    assert visit.status_code == 200, visit.text
    assert visit.json()["google_calendar_event_id"].startswith("mock-calendar-")

    overview = client.get("/api/analytics/overview", headers=auth_headers)
    assert overview.status_code == 200
    data = overview.json()
    assert data["total_leads"] == 1
    assert data["site_visits_scheduled"] == 1

