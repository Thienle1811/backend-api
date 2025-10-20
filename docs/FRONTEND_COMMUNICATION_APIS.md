# Frontend Guide: Communication APIs (Feedback & Notice)

This guide covers the communication system between building management (admin) and residents, including Feedback and Notice APIs.

## Overview

The system has two main communication flows:
1. **Feedback**: Residents → Building Management (complaints, requests, issues)
2. **Notice**: Building Management → Residents (announcements, notifications)

---

## Authentication & Roles

- **Admin**: Full access to all endpoints, can manage categories/statuses
- **Resident**: Limited access to their own data and creating feedback
- **Headers**: `Authorization: Bearer {access_token}`

---

## 1. FEEDBACK API

Base path: `/api/v1/feedbacks`

### Purpose
Residents send feedback (complaints, requests, issues) to building management. Admins can manage, assign, and track feedback status.

### 1.1 Feedback Categories (Admin Management)

#### Get Categories
- **Method**: `GET /api/v1/feedbacks/categories`
- **Access**: Public (no auth required)
- **Response**: List of available categories
```json
[
  {
    "category_id": 1,
    "name": "Maintenance"
  },
  {
    "category_id": 2,
    "name": "Security"
  }
]
```

#### Create Category (Admin)
- **Method**: `POST /api/v1/feedbacks/categories`
- **Access**: Admin only
- **Body**:
```json
{
  "name": "New Category"
}
```

#### Update Category (Admin)
- **Method**: `PATCH /api/v1/feedbacks/categories/{category_id}`
- **Access**: Admin only

#### Delete Category (Admin)
- **Method**: `DELETE /api/v1/feedbacks/categories/{category_id}`
- **Access**: Admin only
- **Note**: Cannot delete categories that are being used by feedbacks

### 1.2 Feedback Statuses (Admin Management)

#### Get Statuses
- **Method**: `GET /api/v1/feedbacks/statuses`
- **Access**: Public (no auth required)
- **Response**: List of available statuses
```json
[
  {
    "status_id": 1,
    "name": "Submitted"
  },
  {
    "status_id": 2,
    "name": "In-Progress"
  },
  {
    "status_id": 3,
    "name": "Resolved"
  },
  {
    "status_id": 4,
    "name": "Closed"
  }
]
```

#### Create Status (Admin)
- **Method**: `POST /api/v1/feedbacks/statuses`
- **Access**: Admin only

#### Delete Status (Admin)
- **Method**: `DELETE /api/v1/feedbacks/statuses/{status_id}`
- **Access**: Admin only

### 1.3 Feedback Management

#### Create Feedback (Resident)
- **Method**: `POST /api/v1/feedbacks`
- **Access**: Resident (creates for their household)
- **Body**:
```json
{
  "title": "Broken elevator",
  "content": "The elevator on floor 3 is not working properly",
  "priority": "high",
  "household_id": 1,
  "category_id": 1,
  "building_id": 1
}
```
- **Priority values**: `low`, `medium`, `high`

#### Get All Feedbacks (Admin)
- **Method**: `GET /api/v1/feedbacks`
- **Access**: Admin only
- **Query params**:
  - `skip`: Pagination offset (default: 0)
  - `limit`: Items per page (default: 100, max: 1000)
  - `household_id`: Filter by household
  - `building_id`: Filter by building
  - `status_id`: Filter by status
  - `category_id`: Filter by category

#### Get Single Feedback
- **Method**: `GET /api/v1/feedbacks/{feedback_id}`
- **Access**: 
  - Admin: Can see any feedback
  - Resident: Can only see their own feedbacks

#### Update Feedback
- **Method**: `PATCH /api/v1/feedbacks/{feedback_id}`
- **Access**:
  - Admin: Can update any field
  - Resident: Can only update limited fields (title, content, category)
- **Body** (partial updates allowed):
```json
{
  "title": "Updated title",
  "content": "Updated content",
  "category_id": 2,
  "status_id": 2,
  "priority": "medium",
  "assigned_admin_id": 5,
  "building_id": 1
}
```

#### Update Feedback Status (Admin)
- **Method**: `PATCH /api/v1/feedbacks/{feedback_id}/status`
- **Access**: Admin only
- **Body**:
```json
{
  "status_id": 3
}
```

#### Delete Feedback (Admin)
- **Method**: `DELETE /api/v1/feedbacks/{feedback_id}`
- **Access**: Admin only

### 1.4 Resident-Specific Endpoints

#### Get My Feedback History
- **Method**: `GET /api/v1/feedbacks/me/history`
- **Access**: Resident only
- **Query params**: `skip`, `limit`
- **Response**: List of feedbacks created by current user's household

### 1.5 Admin-Specific Endpoints

#### Dashboard Statistics
- **Method**: `GET /api/v1/feedbacks/admin/dashboard/stats`
- **Access**: Admin only
- **Response**: Statistics for admin dashboard

#### Get Feedbacks by Building
- **Method**: `GET /api/v1/feedbacks/buildings/{building_id}/feedbacks`
- **Access**: Admin only

#### Get Feedbacks by Building and Household
- **Method**: `GET /api/v1/feedbacks/buildings/{building_id}/households/{household_id}/feedbacks`
- **Access**: Admin only

---

## 2. NOTICE API

Base path: `/api/v1/notices`

### Purpose
Building management sends notices (announcements, notifications) to residents. Admins can target specific households or broadcast to all.

### 2.1 Admin Notice Management

#### Get All Notices (Admin)
- **Method**: `GET /api/v1/notices/admin/`
- **Access**: Admin only
- **Query params**: `skip`, `limit`

#### Create Notice (Admin)
- **Method**: `POST /api/v1/notices/admin/`
- **Access**: Admin only
- **Body**:
```json
{
  "title": "Water maintenance scheduled",
  "content": "Water will be shut off from 9 AM to 5 PM tomorrow for maintenance"
}
```

#### Get Single Notice (Admin)
- **Method**: `GET /api/v1/notices/admin/{notice_id}`
- **Access**: Admin only

#### Update Notice (Admin)
- **Method**: `PATCH /api/v1/notices/admin/{notice_id}`
- **Access**: Admin only
- **Body** (partial updates allowed):
```json
{
  "title": "Updated title",
  "content": "Updated content"
}
```

#### Delete Notice (Admin)
- **Method**: `DELETE /api/v1/notices/admin/{notice_id}`
- **Access**: Admin only

### 2.2 Notification Target Management

#### Add Notification Target
- **Method**: `POST /api/v1/notices/admin/{notice_id}/targets`
- **Access**: Admin only
- **Body**:
```json
{
  "notice_id": 1,
  "household_id": 5,
  "building_id": 1
}
```

#### Get Notification Targets
- **Method**: `GET /api/v1/notices/admin/{notice_id}/targets`
- **Access**: Admin only
- **Response**: List of households targeted by this notice

#### Broadcast to All Households
- **Method**: `POST /api/v1/notices/admin/{notice_id}/broadcast`
- **Access**: Admin only
- **Purpose**: Automatically target all active households with this notice

#### Broadcast to Building
- **Method**: `POST /api/v1/notices/admin/buildings/{building_id}/broadcast`
- **Access**: Admin only
- **Body**:
```json
{
  "title": "Building-specific notice",
  "content": "This notice is only for this building"
}
```

### 2.3 Resident Notice Viewing

#### Get My Notices
- **Method**: `GET /api/v1/notices`
- **Access**: Resident only
- **Query params**: `skip`, `limit`
- **Response**: Notices targeted to current user's household

#### Get Single Notice (Resident)
- **Method**: `GET /api/v1/notices/{notice_id}`
- **Access**: Resident only (can only see notices targeted to their household)

#### Mark Notice as Read
- **Method**: `POST /api/v1/notices/{notice_id}/mark-read`
- **Access**: Resident only
- **Purpose**: Mark notice as read by current user's household

### 2.4 Notice Statistics

#### Get Notice Statistics
- **Method**: `GET /api/v1/notices/admin/{notice_id}/stats`
- **Access**: Admin only
- **Response**: Delivery and read statistics for the notice

#### Get Notices by Building
- **Method**: `GET /api/v1/notices/buildings/{building_id}/notices`
- **Access**: Admin only

---

## 3. Frontend Implementation Patterns

### 3.1 Feedback Flow (Resident → Admin)

#### Resident Creates Feedback
```typescript
async function createFeedback(token: string, feedbackData: any) {
  const response = await fetch('/api/v1/feedbacks', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(feedbackData)
  });
  
  if (!response.ok) throw new Error(`Failed to create feedback: ${response.status}`);
  return response.json();
}
```

#### Admin Updates Feedback Status
```typescript
async function updateFeedbackStatus(token: string, feedbackId: number, statusId: number) {
  const response = await fetch(`/api/v1/feedbacks/${feedbackId}/status`, {
    method: 'PATCH',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ status_id: statusId })
  });
  
  if (!response.ok) throw new Error(`Failed to update status: ${response.status}`);
  return response.json();
}
```

### 3.2 Notice Flow (Admin → Resident)

#### Admin Creates and Broadcasts Notice
```typescript
async function createAndBroadcastNotice(token: string, noticeData: any) {
  // Step 1: Create notice
  const createResponse = await fetch('/api/v1/notices/admin/', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(noticeData)
  });
  
  if (!createResponse.ok) throw new Error(`Failed to create notice: ${createResponse.status}`);
  const notice = await createResponse.json();
  
  // Step 2: Broadcast to all households
  const broadcastResponse = await fetch(`/api/v1/notices/admin/${notice.notice_id}/broadcast`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });
  
  if (!broadcastResponse.ok) throw new Error(`Failed to broadcast notice: ${broadcastResponse.status}`);
  return notice;
}
```

#### Resident Marks Notice as Read
```typescript
async function markNoticeAsRead(token: string, noticeId: number) {
  const response = await fetch(`/api/v1/notices/${noticeId}/mark-read`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });
  
  if (!response.ok) throw new Error(`Failed to mark notice as read: ${response.status}`);
  return response.json();
}
```

### 3.3 Real-time Updates

For real-time updates, consider implementing:
- **WebSocket connections** for live feedback status updates
- **Polling** for new notices (every 30-60 seconds)
- **Push notifications** for urgent notices

---

## 4. UI/UX Recommendations

### 4.1 Feedback Interface

#### Resident Side:
- **Create Form**: Category dropdown, priority selector, title/content fields
- **History View**: List of submitted feedbacks with status indicators
- **Status Tracking**: Visual indicators for each status (Submitted → In-Progress → Resolved → Closed)

#### Admin Side:
- **Dashboard**: Statistics overview, recent feedbacks
- **Management View**: Filterable list with status updates, assignment capabilities
- **Detail View**: Full feedback details with assignment and status change options

### 4.2 Notice Interface

#### Resident Side:
- **Notice List**: Chronological list of received notices
- **Read Status**: Visual indicators for read/unread notices
- **Detail View**: Full notice content with mark-as-read functionality

#### Admin Side:
- **Create Form**: Title/content editor with targeting options
- **Broadcast Options**: All households, specific building, or individual targeting
- **Statistics**: Delivery and read rates for each notice

---

## 5. Error Handling

### Common Error Scenarios:
- **401/403**: Authentication or permission issues
- **404**: Resource not found (feedback/notice doesn't exist)
- **400**: Invalid data (missing required fields, invalid IDs)
- **500**: Server errors

### Frontend Error Handling:
```typescript
try {
  const result = await createFeedback(token, feedbackData);
  // Success handling
} catch (error) {
  if (error.status === 401) {
    // Redirect to login
  } else if (error.status === 403) {
    // Show permission denied message
  } else if (error.status === 400) {
    // Show validation errors
  } else {
    // Show generic error message
  }
}
```

---

## 6. Data Flow Summary

### Feedback Flow:
1. **Resident** creates feedback → **Admin** receives notification
2. **Admin** reviews and updates status → **Resident** sees status change
3. **Admin** can assign to specific admin → **Admin** dashboard shows assignments

### Notice Flow:
1. **Admin** creates notice → **Admin** targets households (individual/broadcast)
2. **Resident** receives notice → **Resident** can mark as read
3. **Admin** can track delivery/read statistics

---

## 7. Testing Checklist

### Feedback Testing:
- [ ] Resident can create feedback with all required fields
- [ ] Admin can view and filter feedbacks
- [ ] Admin can update feedback status
- [ ] Resident can only see their own feedbacks
- [ ] Status changes are reflected in real-time

### Notice Testing:
- [ ] Admin can create and broadcast notices
- [ ] Residents receive targeted notices
- [ ] Read status tracking works correctly
- [ ] Statistics are accurate
- [ ] Building-specific broadcasts work

---

This communication system enables effective two-way communication between building management and residents, with proper role-based access control and comprehensive tracking capabilities.
