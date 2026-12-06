"""REST API tests against restful-booker.herokuapp.com."""

import allure
import pytest

from common.utils import ConfigLoader

API_DATA = ConfigLoader.load_test_data("api_data")


@allure.feature("Booking API")
@pytest.mark.api
@pytest.mark.regression
class TestBookingAPI:
    """CRUD and health checks for the booking API."""

    @allure.title("API - Health check returns 201 Created")
    @pytest.mark.sanity
    def test_health_check(self, api_client):
        resp = api_client.get("/ping")
        assert resp.status_code == 201

    @allure.title("API - Create and retrieve booking")
    @pytest.mark.sanity
    def test_create_and_get_booking(self, api_client):
        payload = API_DATA["booking_payload"]
        create_resp = api_client.post("/booking", json=payload)
        assert create_resp.status_code == 200

        body = create_resp.json()
        booking_id = body.get("bookingid")
        assert booking_id is not None
        assert body["booking"]["firstname"] == payload["firstname"]
        assert body["booking"]["lastname"] == payload["lastname"]

        get_resp = api_client.get(f"/booking/{booking_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["totalprice"] == payload["totalprice"]

    @allure.title("API - Update and delete booking with auth token")
    def test_update_and_delete_booking(self, api_client, auth_token):
        assert auth_token
        create_resp = api_client.post("/booking", json=API_DATA["booking_payload"])
        assert create_resp.status_code == 200
        booking_id = create_resp.json()["bookingid"]

        updated = API_DATA["updated_payload"]
        put_resp = api_client.put(f"/booking/{booking_id}", json=updated)
        assert put_resp.status_code == 200
        assert put_resp.json()["lastname"] == updated["lastname"]

        del_resp = api_client.delete(f"/booking/{booking_id}")
        assert del_resp.status_code == 201
