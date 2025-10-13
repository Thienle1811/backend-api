# 📱 Mobile Backend API Documentation

## Overview

This document outlines the **mobile-specific API endpoints** for the Apartment Management System. These endpoints are designed specifically for mobile applications where residents primarily interact with notices, submit feedback, manage their profiles, and authenticate.

## 🎯 Target Users

- **Primary**: Mobile app users (Residents)
- **Secondary**: Mobile admin users (limited functionality)

## 🔗 Base URL

```
https://apartment-management-backend-api-production.up.railway.app/api/v1
```

## 🔐 Authentication

All protected endpoints require JWT Bearer token authentication:

```http
Authorization: Bearer <your_jwt_token>
```

---

## 📋 Core Mobile Features

### 1. **Authentication & User Management**
### 2. **Notices & Announcements**
### 3. **Feedback System**
### 4. **Profile Management**

---

## 🔐 Authentication Endpoints

### `POST /auth/login/access-token`
**Login and get access token**
- **Description**: Authenticate user and receive JWT token
- **Access**: Public
- **Body**: `username`, `password` (form data)
- **Response**: 
  ```json
  {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer"
  }
  ```

### `POST /auth/login/test-token`
**Validate current token**
- **Description**: Test if current token is valid and get user info
- **Access**: Authenticated
- **Response**: Current user information
- **Use Case**: App startup token validation

### `POST /auth/password-recovery/{username}`
**Request password reset**
- **Description**: Generate password reset token
- **Access**: Public
- **Path**: `username` (string)
- **Response**: Reset token information

### `POST /auth/reset-password/`
**Reset password with token**
- **Description**: Reset password using recovery token
- **Access**: Public
- **Body**: 
  ```json
  {
    "token": "reset_token_here",
    "new_password": "new_password123"
  }
  ```

---

## 👤 User Profile Endpoints

### `GET /users/me`
**Get current user profile**
- **Description**: Retrieve current user's profile information
- **Access**: Authenticated
- **Response**: 
  ```json
  {
    "user_id": 1,
    "username": "resident1",
    "role": "resident",
    "household_id": 5,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
  ```

### `PATCH /users/me`
**Update own profile**
- **Description**: Update current user's profile information
- **Access**: Authenticated
- **Body**: 
  ```json
  {
    "username": "new_username"  // Optional fields
  }
  ```

### `PATCH /users/me/password`
**Change password**
- **Description**: Update current user's password
- **Access**: Authenticated
- **Body**: 
  ```json
  {
    "current_password": "old_password123",
    "new_password": "new_password123"
  }
  ```

---

## 🏠 Household Information

### `GET /households/me/profile`
**Get household profile**
- **Description**: Retrieve current user's household information
- **Access**: Authenticated (Resident only)
- **Response**: 
  ```json
  {
    "household_id": 5,
    "household_code": "A-01-01",
    "building": "A",
    "unit_number": "01",
    "floor": 1,
    "status": "active",
    "description": "Apartment description"
  }
  ```

---

## 📢 Notices & Announcements

### `GET /notices/`
**Get notices for current household**
- **Description**: Retrieve notices targeted to current user's household
- **Access**: Authenticated (Resident only)
- **Query Parameters**:
  - `skip` (int): Pagination offset (default: 0)
  - `limit` (int): Results per page (default: 100, max: 1000)
- **Response**: 
  ```json
  {
    "data": [
      {
        "notice_id": 1,
        "title": "Building Maintenance Notice",
        "content": "Scheduled maintenance on...",
        "created_at": "2024-01-01T00:00:00Z",
        "created_by_user_id": 1
      }
    ],
    "count": 25
  }
  ```

### `GET /notices/{notice_id}`
**Get specific notice details**
- **Description**: Retrieve detailed information about a specific notice
- **Access**: Authenticated (Resident only)
- **Path**: `notice_id` (int)
- **Response**: Detailed notice information

---

## 📝 Feedback System

### `GET /feedbacks/categories`
**Get feedback categories**
- **Description**: Retrieve available feedback categories
- **Access**: Public
- **Response**: 
  ```json
  [
    {
      "category_id": 1,
      "name": "Maintenance",
      "description": "Building maintenance issues"
    }
  ]
  ```

### `GET /feedbacks/statuses`
**Get feedback statuses**
- **Description**: Retrieve available feedback statuses
- **Access**: Public
- **Response**: 
  ```json
  [
    {
      "status_id": 1,
      "name": "Submitted",
      "description": "Feedback has been submitted"
    }
  ]
  ```

### `POST /feedbacks/`
**Submit new feedback**
- **Description**: Create new feedback submission
- **Access**: Authenticated (Resident only)
- **Body**: 
  ```json
  {
    "title": "Broken Elevator",
    "description": "The elevator in building A is not working",
    "category_id": 1,
    "priority_level": "high",
    "attachments": ["file1.jpg", "file2.pdf"]  // Optional
  }
  ```

### `GET /feedbacks/me/history`
**Get personal feedback history**
- **Description**: Retrieve current user's feedback submissions
- **Access**: Authenticated (Resident only)
- **Query Parameters**:
  - `skip` (int): Pagination offset (default: 0)
  - `limit` (int): Results per page (default: 100, max: 1000)
- **Response**: 
  ```json
  {
    "data": [
      {
        "feedback_id": 1,
        "title": "Broken Elevator",
        "description": "The elevator in building A is not working",
        "status_id": 1,
        "category_id": 1,
        "priority_level": "high",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      }
    ],
    "count": 5
  }
  ```

### `GET /feedbacks/{feedback_id}`
**Get specific feedback details**
- **Description**: Retrieve detailed information about a specific feedback
- **Access**: Authenticated (Resident can only see own feedbacks)
- **Path**: `feedback_id` (int)
- **Response**: Detailed feedback information

### `PATCH /feedbacks/{feedback_id}`
**Update feedback**
- **Description**: Update feedback (limited fields for residents)
- **Access**: Authenticated (Resident can only update own feedbacks)
- **Path**: `feedback_id` (int)
- **Body**: 
  ```json
  {
    "title": "Updated title",
    "description": "Updated description"
  }
  ```

---

## 🚀 Mobile App Integration Examples

### **App Startup Flow**
```javascript
// 1. Check if token exists and validate it
const response = await fetch('/api/v1/auth/login/test-token', {
  headers: {
    'Authorization': `Bearer ${storedToken}`
  }
});

if (response.ok) {
  const userInfo = await response.json();
  // User is authenticated, proceed to main app
} else {
  // Token invalid, redirect to login
}
```

### **Login Flow**
```javascript
// 1. Login
const formData = new FormData();
formData.append('username', 'resident1');
formData.append('password', 'password123');

const loginResponse = await fetch('/api/v1/auth/login/access-token', {
  method: 'POST',
  body: formData
});

const { access_token } = await loginResponse.json();

// 2. Store token securely
await secureStore.setItemAsync('authToken', access_token);

// 3. Get user profile
const profileResponse = await fetch('/api/v1/users/me', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});

const userProfile = await profileResponse.json();
```

### **Fetch Notices**
```javascript
const noticesResponse = await fetch('/api/v1/notices/?skip=0&limit=20', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const notices = await noticesResponse.json();
// Display notices in mobile UI
```

### **Submit Feedback**
```javascript
const feedbackData = {
  title: "Broken Elevator",
  description: "The elevator in building A is not working properly",
  category_id: 1,
  priority_level: "high"
};

const feedbackResponse = await fetch('/api/v1/feedbacks/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(feedbackData)
});

const newFeedback = await feedbackResponse.json();
```

---

## 🔒 Security Considerations

### **Token Management**
- Store JWT tokens securely (use secure storage)
- Implement token refresh logic
- Handle token expiration gracefully

### **Error Handling**
- Implement proper error handling for network failures
- Handle authentication errors (401, 403)
- Provide user-friendly error messages

### **Data Validation**
- Validate user input before sending to API
- Handle API validation errors appropriately
- Implement offline data caching where appropriate

---

## 📊 Response Formats

### **Success Response**
```json
{
  "data": [...],
  "count": 25
}
```

### **Error Response**
```json
{
  "detail": "Error message in Vietnamese"
}
```

### **Message Response**
```json
{
  "message": "Success message"
}
```

---

## 🎯 Mobile-Specific Considerations

### **Offline Support**
- Cache notices for offline reading
- Queue feedback submissions for when connection is restored
- Store user profile locally

### **Performance**
- Implement pagination for large data sets
- Use appropriate image compression for attachments
- Implement lazy loading for notices and feedback history

### **User Experience**
- Provide loading states for all API calls
- Implement pull-to-refresh for notices
- Show clear feedback on successful submissions

---

## 📱 Mobile App Features Summary

| Feature | Endpoint | Description |
|---------|----------|-------------|
| **Authentication** | `/auth/login/access-token` | Login and get token |
| **Profile** | `/users/me` | Get/update user profile |
| **Household** | `/households/me/profile` | Get household info |
| **Notices** | `/notices/` | Get household notices |
| **Feedback** | `/feedbacks/` | Submit feedback |
| **History** | `/feedbacks/me/history` | View feedback history |
| **Categories** | `/feedbacks/categories` | Get feedback categories |
| **Statuses** | `/feedbacks/statuses` | Get feedback statuses |

This API provides everything needed for a comprehensive mobile apartment management application focused on resident needs.
