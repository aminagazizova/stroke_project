from locust import HttpUser, task


class StrokeUser(HttpUser):

    @task
    def health(self):
        self.client.get("/health")

    @task
    def login(self):
        self.client.post(
            "/api/auth/login",
            json={
                "email": "admin@test.com",
                "password": "admin"
            }
        )