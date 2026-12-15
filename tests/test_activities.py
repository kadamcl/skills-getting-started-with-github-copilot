"""
Tests for the Mergington High School Activities API using AAA (Arrange-Act-Assert) pattern.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint."""
    
    def test_get_all_activities(self, client):
        """Test that GET /activities returns all available activities."""
        # Arrange
        expected_activities = ["Chess Club", "Programming Class", "Gym Class"]
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        for activity in expected_activities:
            assert activity in data
    
    def test_activity_has_required_fields(self, client):
        """Test that each activity has all required fields."""
        # Arrange
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        # Act
        response = client.get("/activities")
        activities = response.json()
        
        # Assert
        for activity_name, activity_data in activities.items():
            for field in required_fields:
                assert field in activity_data, f"Activity '{activity_name}' missing field '{field}'"


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""
    
    def test_successful_signup(self, client, sample_email):
        """Test successful signup for an activity."""
        # Arrange
        activity_name = "Chess Club"
        email = sample_email
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        assert email in response.json()["message"]
    
    def test_signup_adds_participant_to_activity(self, client, sample_email):
        """Test that signup actually adds participant to the activity."""
        # Arrange
        activity_name = "Chess Club"
        email = sample_email
        
        # Act
        client.post(f"/activities/{activity_name}/signup", params={"email": email})
        response = client.get("/activities")
        
        # Assert
        activities = response.json()
        assert email in activities[activity_name]["participants"]
    
    def test_signup_to_nonexistent_activity(self, client, sample_email):
        """Test that signup to non-existent activity returns 404."""
        # Arrange
        activity_name = "Nonexistent Club"
        email = sample_email
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
    
    def test_duplicate_signup_fails(self, client, existing_email):
        """Test that signing up twice for same activity fails."""
        # Arrange
        activity_name = "Chess Club"
        email = existing_email
        
        # Act - First signup should work (already registered)
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - Should fail because already registered
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""
    
    def test_successful_unregister(self, client, existing_email):
        """Test successful unregister from an activity."""
        # Arrange
        activity_name = "Chess Club"
        email = existing_email
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]
        assert email in response.json()["message"]
    
    def test_unregister_removes_participant(self, client, existing_email):
        """Test that unregister actually removes participant from activity."""
        # Arrange
        activity_name = "Chess Club"
        email = existing_email
        
        # Act
        client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        response = client.get("/activities")
        
        # Assert
        activities = response.json()
        assert email not in activities[activity_name]["participants"]
    
    def test_unregister_nonexistent_participant(self, client, sample_email):
        """Test that unregistering non-existent participant returns 400."""
        # Arrange
        activity_name = "Chess Club"
        email = sample_email
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"]
    
    def test_unregister_from_nonexistent_activity(self, client, sample_email):
        """Test that unregistering from non-existent activity returns 404."""
        # Arrange
        activity_name = "Nonexistent Club"
        email = sample_email
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]


class TestParticipantLimit:
    """Tests for participant limit validation."""
    
    def test_participant_count_matches_actual_list(self, client):
        """Test that participant count in GET response is accurate."""
        # Arrange
        activity_name = "Chess Club"
        
        # Act
        response = client.get("/activities")
        activities = response.json()
        activity = activities[activity_name]
        
        # Assert
        assert len(activity["participants"]) <= activity["max_participants"]
        assert activity["max_participants"] > 0


class TestEdgeCasesSignup:
    """Edge case tests for signup functionality."""
    
    def test_signup_with_empty_email(self, client):
        """Test that signup with empty email is rejected."""
        # Arrange
        activity_name = "Chess Club"
        email = ""
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "cannot be empty" in response.json()["detail"]
    
    def test_signup_with_missing_email_param(self, client):
        """Test that signup without email parameter is rejected."""
        # Arrange
        activity_name = "Chess Club"
        
        # Act
        response = client.post(f"/activities/{activity_name}/signup")
        
        # Assert
        assert response.status_code == 422  # Unprocessable Entity
    
    def test_signup_with_missing_activity_name(self, client, sample_email):
        """Test that signup without activity name is rejected."""
        # Arrange
        email = sample_email
        
        # Act
        response = client.post(
            "/activities//signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code != 200
    
    def test_signup_with_special_characters_in_email(self, client):
        """Test that signup with special characters in email works."""
        # Arrange
        activity_name = "Chess Club"
        email = "user+tag@example.com"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert email in response.json()["message"]
    
    def test_signup_with_case_sensitive_emails(self, client):
        """Test that emails are treated case-sensitively."""
        # Arrange
        activity_name = "Programming Class"
        email_lowercase = "newuser@example.com"
        email_uppercase = "NEWUSER@EXAMPLE.COM"
        
        # Act - Signup with lowercase
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email_lowercase}
        )
        
        # Act - Try signup with uppercase (should work since case-sensitive)
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email_uppercase}
        )
        
        # Assert - Both should succeed (treated as different emails)
        assert response1.status_code == 200
        assert response2.status_code == 200
    
    def test_signup_with_very_long_email(self, client):
        """Test that signup works with very long email addresses."""
        # Arrange
        activity_name = "Gym Class"
        email = "a" * 50 + "@" + "b" * 50 + ".com"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        assert email in response.json()["message"]
    
    def test_signup_multiple_different_users_same_activity(self, client):
        """Test that multiple different users can sign up for same activity."""
        # Arrange
        activity_name = "Programming Class"
        emails = ["user1@example.com", "user2@example.com", "user3@example.com"]
        
        # Act & Assert
        for email in emails:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify all added
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        for email in emails:
            assert email in participants


class TestEdgeCasesUnregister:
    """Edge case tests for unregister functionality."""
    
    def test_unregister_with_empty_email(self, client):
        """Test that unregister with empty email is rejected."""
        # Arrange
        activity_name = "Chess Club"
        email = ""
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "cannot be empty" in response.json()["detail"]
    
    def test_unregister_with_missing_email_param(self, client):
        """Test that unregister without email parameter is rejected."""
        # Arrange
        activity_name = "Chess Club"
        
        # Act
        response = client.delete(f"/activities/{activity_name}/unregister")
        
        # Assert
        assert response.status_code == 422  # Unprocessable Entity
    
    def test_unregister_multiple_times_fails_on_second(self, client, existing_email):
        """Test that unregistering same person twice fails on second attempt."""
        # Arrange
        activity_name = "Chess Club"
        email = existing_email
        
        # Act - First unregister should succeed
        response1 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Act - Second unregister should fail
        response2 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 400
        assert "not registered" in response2.json()["detail"]
    
    def test_unregister_then_signup_again(self, client, existing_email):
        """Test that user can re-signup after unregistering."""
        # Arrange
        activity_name = "Chess Club"
        email = existing_email
        
        # Act - Unregister
        response1 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Act - Sign up again
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200
        
        # Verify re-registered
        response = client.get("/activities")
        assert email in response.json()[activity_name]["participants"]


class TestEdgeCasesActivityNames:
    """Edge case tests for activity name handling."""
    
    def test_activity_name_with_spaces(self, client, sample_email):
        """Test that activity names with spaces are handled correctly."""
        # Arrange
        activity_name = "Chess Club"  # Has space
        email = sample_email
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
    
    def test_activity_name_case_sensitive(self, client, sample_email):
        """Test that activity names are case-sensitive."""
        # Arrange
        correct_name = "Chess Club"
        wrong_case = "chess club"
        email = sample_email
        
        # Act
        response = client.post(
            f"/activities/{wrong_case}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
    
    def test_activity_name_with_url_encoding(self, client, sample_email):
        """Test that URL-encoded activity names work correctly."""
        # Arrange
        activity_name = "Chess Club"
        encoded_name = "Chess%20Club"
        email = sample_email
        
        # Act
        response = client.post(
            f"/activities/{encoded_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200


class TestDataIntegrity:
    """Tests to verify data integrity across operations."""
    
    def test_participant_list_consistency(self, client, sample_email):
        """Test that participant list stays consistent after operations."""
        # Arrange
        activity_name = "Chess Club"
        email = sample_email
        
        # Get initial state
        response = client.get("/activities")
        initial_count = len(response.json()[activity_name]["participants"])
        
        # Act - Add participant
        client.post(f"/activities/{activity_name}/signup", params={"email": email})
        response = client.get("/activities")
        after_signup_count = len(response.json()[activity_name]["participants"])
        
        # Assert
        assert after_signup_count == initial_count + 1
        
        # Act - Remove participant
        client.delete(f"/activities/{activity_name}/unregister", params={"email": email})
        response = client.get("/activities")
        after_unregister_count = len(response.json()[activity_name]["participants"])
        
        # Assert
        assert after_unregister_count == initial_count
    
    def test_other_activities_unaffected_by_signup(self, client, sample_email):
        """Test that signing up for one activity doesn't affect others."""
        # Arrange
        activity_name = "Chess Club"
        email = sample_email
        
        # Get initial state of all activities
        response = client.get("/activities")
        initial_state = {name: len(data["participants"]) for name, data in response.json().items()}
        
        # Act - Sign up for one activity
        client.post(f"/activities/{activity_name}/signup", params={"email": email})
        
        # Get final state
        response = client.get("/activities")
        final_state = {name: len(data["participants"]) for name, data in response.json().items()}
        
        # Assert - Only target activity should have changed
        for activity, initial_count in initial_state.items():
            if activity == activity_name:
                assert final_state[activity] == initial_count + 1
            else:
                assert final_state[activity] == initial_count
