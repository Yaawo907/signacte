"""Tests des actes — création, liste, signification, audit."""
import pytest


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_create_act_as_huissier(client, huissier_token, partie_user):
    resp = client.post("/acts/", json={
        "type": "commandement_payer",
        "subject": "Commandement de payer loyers impayés",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token))
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "brouillon"
    assert data["reference"].startswith("SIG-")
    assert data["type"] == "commandement_payer"


def test_create_act_partie_forbidden(client, partie_token, partie_user):
    resp = client.post("/acts/", json={
        "type": "assignation",
        "subject": "Test assignation",
        "partie_id": str(partie_user.id),
    }, headers=_auth(partie_token))
    assert resp.status_code == 403


def test_create_act_unknown_partie(client, huissier_token):
    import uuid
    resp = client.post("/acts/", json={
        "type": "assignation",
        "subject": "Assignation test",
        "partie_id": str(uuid.uuid4()),
    }, headers=_auth(huissier_token))
    assert resp.status_code == 404


def test_list_acts_huissier(client, huissier_token, partie_user):
    # Créer un acte
    client.post("/acts/", json={
        "type": "mise_en_demeure",
        "subject": "Mise en demeure test liste",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token))
    resp = client.get("/acts/", headers=_auth(huissier_token))
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


def test_get_act_detail(client, huissier_token, partie_user):
    create = client.post("/acts/", json={
        "type": "saisie",
        "subject": "Saisie sur compte bancaire",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token)).json()
    act_id = create["id"]

    resp = client.get(f"/acts/{act_id}", headers=_auth(huissier_token))
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == act_id
    assert "huissier" in data
    assert "partie" in data
    assert "audit_logs" in data


def test_partie_can_view_own_act(client, huissier_token, partie_token, partie_user):
    create = client.post("/acts/", json={
        "type": "assignation",
        "subject": "Assignation visible par la partie",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token)).json()

    resp = client.get(f"/acts/{create['id']}", headers=_auth(partie_token))
    assert resp.status_code == 200


def test_signify_without_documents_fails(client, huissier_token, partie_user):
    act = client.post("/acts/", json={
        "type": "commandement_payer",
        "subject": "Acte sans document",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token)).json()

    resp = client.post(f"/acts/{act['id']}/signify", headers=_auth(huissier_token))
    assert resp.status_code == 422


def test_signify_twice_fails(client, huissier_token, partie_user, tmp_path):
    act = client.post("/acts/", json={
        "type": "commandement_payer",
        "subject": "Double signification",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token)).json()
    act_id = act["id"]

    # Upload document
    pdf = tmp_path / "test.pdf"
    pdf.write_bytes(b"%PDF-1.4 test document content here")
    with open(pdf, "rb") as f:
        client.post("/documents/upload", data={"act_id": act_id, "is_main": "true"},
                    files={"file": ("test.pdf", f, "application/pdf")},
                    headers=_auth(huissier_token))

    client.post(f"/acts/{act_id}/signify", headers=_auth(huissier_token))
    resp = client.post(f"/acts/{act_id}/signify", headers=_auth(huissier_token))
    assert resp.status_code == 409


def test_audit_trail_exists_after_creation(client, huissier_token, partie_user):
    act = client.post("/acts/", json={
        "type": "autre",
        "subject": "Acte pour vérification audit",
        "partie_id": str(partie_user.id),
    }, headers=_auth(huissier_token)).json()

    resp = client.get(f"/acts/{act['id']}/audit", headers=_auth(huissier_token))
    assert resp.status_code == 200
    logs = resp.json()
    assert len(logs) >= 1
    assert logs[0]["action"] == "ACT_CREATED"
    assert logs[0]["entry_hash"] is not None


def test_user_search(client, huissier_token, partie_user):
    resp = client.get("/users/search?q=Partie", headers=_auth(huissier_token))
    assert resp.status_code == 200
    results = resp.json()
    assert any(u["email"] == "partie@test.fr" for u in results)


def test_user_search_by_role(client, huissier_token, partie_user):
    resp = client.get("/users/search?role=partie", headers=_auth(huissier_token))
    assert resp.status_code == 200
    for u in resp.json():
        assert u["role"] == "partie"
