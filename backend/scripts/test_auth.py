import requests

BASE_URL = "http://localhost:8000/api"


def test_register():
    data = {
        "email": "test@lawfirm.com",
        "password": "TestPass123!",
        "firm_name": "Test Law Firm",
        "practice_areas": ["criminal", "family"],
    }
    response = requests.post(f"{BASE_URL}/auth/register", json=data, timeout=10)
    print("Register:", response.status_code, response.json())
    return response.json()


def test_login():
    data = {
        "email": "test@lawfirm.com",
        "password": "TestPass123!",
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=data, timeout=10)
    print("Login:", response.status_code, response.json())
    return response.json()


def test_me(token: str):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=10)
    print("Me:", response.status_code, response.json())


def test_refresh(refresh_token: str):
    response = requests.post(
        f"{BASE_URL}/auth/refresh",
        json={"refresh_token": refresh_token},
        timeout=10,
    )
    print("Refresh:", response.status_code, response.json())


if __name__ == "__main__":
    # Uncomment to test registration once
    # tokens = test_register()
    tokens = test_login()
    test_me(tokens["access_token"])
    test_refresh(tokens["refresh_token"])

