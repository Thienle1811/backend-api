# Mobile API Usage Guide - Feedback History & Notices

## Current Issue ❌

Your mobile app is currently calling these APIs:
```
GET /api/v1/feedbacks/categories ✅ CORRECT
GET /api/v1/feedbacks/statuses ✅ CORRECT
```

**Problem**: These APIs only return metadata (categories and statuses) for creating new feedbacks, but **NOT** the actual feedback history or notices.

## Correct API Usage ✅

### 1. Get Resident's Feedback History
```http
GET /api/v1/feedbacks/me/history
Authorization: Bearer <token>
```

**Purpose**: Get all feedbacks submitted by the current resident user
**Response**: List of feedbacks with status, category, creation date, etc.

**Query Parameters**:
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 100, max: 1000)

**Example**:
```http
GET /api/v1/feedbacks/me/history?skip=0&limit=20
```

### 2. Get Notices from Building Admin
```http
GET /api/v1/notices/buildings/{building_id}/notices/
Authorization: Bearer <token>
```

**Purpose**: Get all notices sent by admin to residents in the specific building
**Response**: List of notices with title, content, creation date, read status, etc.

**Path Parameters**:
- `building_id`: The building ID (get this from user profile)

**Query Parameters**:
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 100, max: 1000)

**Example**:
```http
GET /api/v1/notices/buildings/1/notices/?skip=0&limit=20
```

### 3. Mark Notice as Read (Optional)
```http
POST /api/v1/notices/buildings/{building_id}/notices/{notice_id}/mark-read
Authorization: Bearer <token>
```

**Purpose**: Mark a specific notice as read by the current user

## Complete Mobile Flow

```javascript
// 1. Get user profile to get building_id
const userProfile = await fetch('/api/v1/users/me', {
  headers: { 'Authorization': `Bearer ${token}` }
});

// 2. Get feedback categories (for creating new feedbacks)
const categories = await fetch('/api/v1/feedbacks/categories');

// 3. Get feedback statuses (for displaying status)
const statuses = await fetch('/api/v1/feedbacks/statuses');

// 4. Get resident's feedback history
const feedbackHistory = await fetch('/api/v1/feedbacks/me/history', {
  headers: { 'Authorization': `Bearer ${token}` }
});

// 5. Get notices from building admin
const buildingId = userProfile.building_id;
const notices = await fetch(`/api/v1/notices/buildings/${buildingId}/notices/`, {
  headers: { 'Authorization': `Bearer ${token}` }
});
```

## Response Formats

### Feedback History Response
```json
{
  "data": [
    {
      "feedback_id": 1,
      "title": "Elevator Issue",
      "description": "Elevator not working",
      "status": "In Progress",
      "category": "Maintenance",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-16T14:20:00Z"
    }
  ],
  "count": 1
}
```

### Notices Response
```json
{
  "data": [
    {
      "notice_id": 1,
      "title": "Building Maintenance Notice",
      "content": "Scheduled maintenance on Saturday",
      "created_at": "2024-01-15T09:00:00Z",
      "is_read": false,
      "priority": "High"
    }
  ],
  "count": 1
}
```

## Authentication Required

All endpoints require authentication via Bearer token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## Error Handling

- **403 Forbidden**: User doesn't have permission (wrong role or building access)
- **404 Not Found**: User has no household linked or building doesn't exist
- **401 Unauthorized**: Invalid or expired token

## Quick Fix

Replace your current API calls with:
1. `GET /api/v1/feedbacks/me/history` - for feedback history
2. `GET /api/v1/notices/buildings/{building_id}/notices/` - for notices

Keep the categories and statuses calls as they're needed for creating new feedbacks.
