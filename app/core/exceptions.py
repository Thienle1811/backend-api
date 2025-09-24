"""
Custom Exceptions
"""

from fastapi import HTTPException


class ApartmentManagementException(HTTPException):
    """Base exception for apartment management system"""

    pass


class UserNotFoundError(ApartmentManagementException):
    """User not found exception"""

    def __init__(self, user_id: int):
        super().__init__(status_code=404, detail=f"User with ID {user_id} not found")


class HouseholdNotFoundError(ApartmentManagementException):
    """Household not found exception"""

    def __init__(self, household_id: int):
        super().__init__(
            status_code=404, detail=f"Household with ID {household_id} not found"
        )


class FeedbackNotFoundError(ApartmentManagementException):
    """Feedback not found exception"""

    def __init__(self, feedback_id: int):
        super().__init__(
            status_code=404, detail=f"Feedback with ID {feedback_id} not found"
        )


class NoticeNotFoundError(ApartmentManagementException):
    """Notice not found exception"""

    def __init__(self, notice_id: int):
        super().__init__(
            status_code=404, detail=f"Notice with ID {notice_id} not found"
        )


class InsufficientPermissionsError(ApartmentManagementException):
    """Insufficient permissions exception"""

    def __init__(self, action: str):
        super().__init__(
            status_code=403, detail=f"Insufficient permissions to {action}"
        )


class ResourceConflictError(ApartmentManagementException):
    """Resource conflict exception"""

    def __init__(self, resource: str, value: str):
        super().__init__(
            status_code=409, detail=f"{resource} with value '{value}' already exists"
        )
