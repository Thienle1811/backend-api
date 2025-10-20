# Admin Feedback & Notice API Documentation

This document provides comprehensive API documentation for building management administrators to interact with Feedback and Notice systems in the apartment management platform.

## Table of Contents
- [Authentication](#authentication)
- [Feedback APIs](#feedback-apis)
- [Notice APIs](#notice-apis)
- [Data Models](#data-models)
- [Error Handling](#error-handling)
- [Frontend Integration Examples](#frontend-integration-examples)

---

## Authentication

All admin endpoints require authentication with an admin user token.

```http
Authorization: Bearer <admin_jwt_token>
```

**Admin User Credentials (for testing):**
- Username: `nhattan2409cantho@gmail.com`
- Password: `Abc@12345`

---

## Feedback APIs

### 1. Get All Feedbacks (with filtering)

**Endpoint:** `GET /api/v1/feedbacks/`

**Description:** Retrieve all feedbacks with optional filtering capabilities.

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum number of records to return (default: 100, max: 1000)
- `household_id` (optional): Filter by specific household
- `building_id` (optional): Filter by specific building
- `status_id` (optional): Filter by feedback status
- `category_id` (optional): Filter by feedback category

**Example Request:**
```http
GET /api/v1/feedbacks/?building_id=1&status_id=1&limit=50
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "data": [
    {
      "feedback_id": 1,
      "title": "Thang máy bị hỏng",
      "content": "Thang máy ở tầng 1 không hoạt động từ sáng nay...",
      "priority": "high",
      "status": {
        "status_id": 1,
        "name": "Đã tiếp nhận"
      },
      "category": {
        "category_id": 6,
        "name": "Thang máy"
      },
      "household": {
        "household_id": 1,
        "code": "HL5C-01-01",
        "head_name": "Nguyễn Văn An",
        "phone": "0901234567"
      },
      "building": {
        "building_id": 1,
        "name": "Khu Dân Cư Hồng Loan 5C"
      },
      "created_at": "2024-01-15T08:30:00Z",
      "updated_at": "2024-01-15T08:30:00Z"
    }
  ],
  "count": 15
}
```

### 2. Get Feedbacks by Building

**Endpoint:** `GET /api/v1/feedbacks/buildings/{building_id}/feedbacks`

**Description:** Get all feedbacks for a specific building.

**Path Parameters:**
- `building_id`: ID of the building

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum number of records to return (default: 100)

**Example Request:**
```http
GET /api/v1/feedbacks/buildings/1/feedbacks?limit=20
Authorization: Bearer <admin_token>
```

### 3. Get Feedbacks by Building and Household

**Endpoint:** `GET /api/v1/feedbacks/buildings/{building_id}/households/{household_id}/feedbacks`

**Description:** Get all feedbacks for a specific household within a building.

**Path Parameters:**
- `building_id`: ID of the building
- `household_id`: ID of the household

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum number of records to return (default: 100)

### 4. Get Single Feedback

**Endpoint:** `GET /api/v1/feedbacks/{feedback_id}`

**Description:** Get detailed information about a specific feedback.

**Path Parameters:**
- `feedback_id`: ID of the feedback

**Example Request:**
```http
GET /api/v1/feedbacks/1
Authorization: Bearer <admin_token>
```

### 5. Update Feedback Status

**Endpoint:** `PUT /api/v1/feedbacks/{feedback_id}`

**Description:** Update feedback status, priority, or add admin response.

**Path Parameters:**
- `feedback_id`: ID of the feedback to update

**Request Body:**
```json
{
  "status_id": 2,
  "priority": "medium",
  "admin_response": "Đã tiếp nhận và sẽ xử lý trong ngày"
}
```

**Example Request:**
```http
PUT /api/v1/feedbacks/1
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "status_id": 2,
  "admin_response": "Đã tiếp nhận và sẽ xử lý trong ngày"
}
```

### 6. Delete Feedback

**Endpoint:** `DELETE /api/v1/feedbacks/{feedback_id}`

**Description:** Delete a feedback (use with caution).

**Path Parameters:**
- `feedback_id`: ID of the feedback to delete

---

## Notice APIs

### 1. Get All Notices

**Endpoint:** `GET /api/v1/notices/`

**Description:** Retrieve all notices created by admins.

**Query Parameters:**
- `skip` (optional): Number of records to skip (default: 0)
- `limit` (optional): Maximum number of records to return (default: 100)

**Example Request:**
```http
GET /api/v1/notices/?limit=20
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "data": [
    {
      "notice_id": 1,
      "title": "Thông báo bảo trì thang máy",
      "content": "Kính gửi quý cư dân,\n\nChúng tôi thông báo sẽ tiến hành bảo trì thang máy...",
      "created_by": {
        "user_id": 1,
        "username": "nhattan2409cantho@gmail.com"
      },
      "created_at": "2024-01-15T09:00:00Z",
      "updated_at": "2024-01-15T09:00:00Z",
      "target_households": 10,
      "delivered_count": 8,
      "read_count": 5
    }
  ],
  "count": 5
}
```

### 2. Create New Notice

**Endpoint:** `POST /api/v1/notices/`

**Description:** Create a new notice to send to residents.

**Request Body:**
```json
{
  "title": "Thông báo về dịch vụ internet",
  "content": "Kính gửi quý cư dân,\n\nChúng tôi thông báo về việc nâng cấp hệ thống internet...",
  "target_building_ids": [1],
  "target_household_ids": [1, 2, 3]
}
```

**Example Request:**
```http
POST /api/v1/notices/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "title": "Thông báo về dịch vụ internet",
  "content": "Kính gửi quý cư dân,\n\nChúng tôi thông báo về việc nâng cấp hệ thống internet...",
  "target_building_ids": [1]
}
```

### 3. Get Single Notice

**Endpoint:** `GET /api/v1/notices/{notice_id}`

**Description:** Get detailed information about a specific notice.

**Path Parameters:**
- `notice_id`: ID of the notice

### 4. Update Notice

**Endpoint:** `PUT /api/v1/notices/{notice_id}`

**Description:** Update notice content or title.

**Path Parameters:**
- `notice_id`: ID of the notice to update

**Request Body:**
```json
{
  "title": "Updated Notice Title",
  "content": "Updated notice content..."
}
```

### 5. Delete Notice

**Endpoint:** `DELETE /api/v1/notices/{notice_id}`

**Description:** Delete a notice.

**Path Parameters:**
- `notice_id`: ID of the notice to delete

### 6. Get Notice Delivery Status

**Endpoint:** `GET /api/v1/notices/{notice_id}/delivery-status`

**Description:** Get delivery and read status for a specific notice.

**Path Parameters:**
- `notice_id`: ID of the notice

**Response:**
```json
{
  "notice_id": 1,
  "total_targets": 10,
  "delivered_count": 8,
  "read_count": 5,
  "delivery_details": [
    {
      "household_id": 1,
      "household_code": "HL5C-01-01",
      "delivered_at": "2024-01-15T09:05:00Z",
      "read_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

---

## Data Models

### Feedback Status Options
```json
[
  {"status_id": 1, "name": "Đã tiếp nhận"},
  {"status_id": 2, "name": "Đang xử lý"},
  {"status_id": 3, "name": "Đã hoàn thành"},
  {"status_id": 4, "name": "Đã đóng"}
]
```

### Feedback Category Options
```json
[
  {"category_id": 1, "name": "Bảo trì - Sửa chữa"},
  {"category_id": 2, "name": "An ninh"},
  {"category_id": 3, "name": "Vệ sinh"},
  {"category_id": 4, "name": "Điện nước"},
  {"category_id": 5, "name": "Internet - WiFi"},
  {"category_id": 6, "name": "Thang máy"},
  {"category_id": 7, "name": "Bãi đỗ xe"},
  {"category_id": 8, "name": "Tiếng ồn"},
  {"category_id": 9, "name": "Khác"}
]
```

### Priority Levels
- `"low"`: Low priority
- `"medium"`: Medium priority  
- `"high"`: High priority

---

## Error Handling

### Common HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation errors
- `500 Internal Server Error`: Server error

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

### Example Error Responses

**Authentication Error:**
```json
{
  "detail": "Could not validate credentials"
}
```

**Validation Error:**
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## Frontend Integration Examples

### 1. Feedback Management Dashboard

```javascript
// Get all feedbacks for building 1
const getFeedbacks = async (buildingId = 1) => {
  try {
    const response = await fetch(`/api/v1/feedbacks/?building_id=${buildingId}`, {
      headers: {
        'Authorization': `Bearer ${adminToken}`,
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) throw new Error('Failed to fetch feedbacks');
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error fetching feedbacks:', error);
    throw error;
  }
};

// Update feedback status
const updateFeedbackStatus = async (feedbackId, statusId, adminResponse) => {
  try {
    const response = await fetch(`/api/v1/feedbacks/${feedbackId}`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${adminToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        status_id: statusId,
        admin_response: adminResponse
      })
    });
    
    if (!response.ok) throw new Error('Failed to update feedback');
    
    return await response.json();
  } catch (error) {
    console.error('Error updating feedback:', error);
    throw error;
  }
};
```

### 2. Notice Management System

```javascript
// Create new notice
const createNotice = async (title, content, targetBuildingIds) => {
  try {
    const response = await fetch('/api/v1/notices/', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${adminToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        title: title,
        content: content,
        target_building_ids: targetBuildingIds
      })
    });
    
    if (!response.ok) throw new Error('Failed to create notice');
    
    return await response.json();
  } catch (error) {
    console.error('Error creating notice:', error);
    throw error;
  }
};

// Get notice delivery status
const getNoticeDeliveryStatus = async (noticeId) => {
  try {
    const response = await fetch(`/api/v1/notices/${noticeId}/delivery-status`, {
      headers: {
        'Authorization': `Bearer ${adminToken}`,
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) throw new Error('Failed to fetch delivery status');
    
    return await response.json();
  } catch (error) {
    console.error('Error fetching delivery status:', error);
    throw error;
  }
};
```

### 3. React Component Example

```jsx
import React, { useState, useEffect } from 'react';

const FeedbackManagement = () => {
  const [feedbacks, setFeedbacks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedBuilding, setSelectedBuilding] = useState(1);

  useEffect(() => {
    fetchFeedbacks();
  }, [selectedBuilding]);

  const fetchFeedbacks = async () => {
    setLoading(true);
    try {
      const data = await getFeedbacks(selectedBuilding);
      setFeedbacks(data.data);
    } catch (error) {
      console.error('Failed to fetch feedbacks:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async (feedbackId, newStatusId) => {
    try {
      await updateFeedbackStatus(feedbackId, newStatusId, 'Status updated by admin');
      fetchFeedbacks(); // Refresh the list
    } catch (error) {
      console.error('Failed to update status:', error);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <div className="feedback-management">
      <h2>Feedback Management</h2>
      <div className="building-selector">
        <label>Building:</label>
        <select 
          value={selectedBuilding} 
          onChange={(e) => setSelectedBuilding(Number(e.target.value))}
        >
          <option value={1}>Khu Dân Cư Hồng Loan 5C</option>
        </select>
      </div>
      
      <div className="feedbacks-list">
        {feedbacks.map(feedback => (
          <div key={feedback.feedback_id} className="feedback-card">
            <h3>{feedback.title}</h3>
            <p>{feedback.content}</p>
            <div className="feedback-meta">
              <span className="priority">{feedback.priority}</span>
              <span className="status">{feedback.status.name}</span>
              <span className="category">{feedback.category.name}</span>
            </div>
            <div className="feedback-actions">
              <select 
                value={feedback.status.status_id}
                onChange={(e) => handleStatusUpdate(feedback.feedback_id, Number(e.target.value))}
              >
                <option value={1}>Đã tiếp nhận</option>
                <option value={2}>Đang xử lý</option>
                <option value={3}>Đã hoàn thành</option>
                <option value={4}>Đã đóng</option>
              </select>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default FeedbackManagement;
```

---

## Best Practices

### 1. Error Handling
- Always handle API errors gracefully
- Show user-friendly error messages
- Implement retry logic for network failures

### 2. Performance Optimization
- Use pagination for large datasets
- Implement caching for frequently accessed data
- Use debouncing for search/filter operations

### 3. User Experience
- Show loading states during API calls
- Provide immediate feedback for user actions
- Implement optimistic updates where appropriate

### 4. Security
- Never expose admin tokens in client-side code
- Validate all user inputs before sending to API
- Implement proper authentication checks

---

## Testing

### Sample Data Available
The system comes with pre-populated sample data:
- **Building ID 3**: "Khu Dân Cư Hồng Loan 5C" with 15 sample feedbacks
- **Admin User**: `nhattan2409cantho@gmail.com` / `Abc@12345`
- **Sample Categories**: 9 Vietnamese feedback categories
- **Sample Statuses**: 4 feedback statuses
- **Sample Notices**: 5 sample notices

### Test Endpoints
```bash
# Test feedback retrieval
curl -X GET "http://127.0.0.1:8000/api/v1/feedbacks/?building_id=1" \
  -H "Authorization: Bearer <admin_token>"

# Test notice creation
curl -X POST "http://127.0.0.1:8000/api/v1/notices/" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Notice", "content": "Test content", "target_building_ids": [1]}'
```

---

This documentation provides everything needed to integrate the Feedback and Notice APIs into an admin frontend application. The APIs support full CRUD operations with proper authentication, filtering, and error handling.
