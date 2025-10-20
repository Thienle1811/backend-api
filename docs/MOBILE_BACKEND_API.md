# 📱 Mobile Backend API Documentation

## 📋 **Overview**

This document outlines the **mobile-specific API endpoints** for the Apartment Management System. These endpoints are designed specifically for mobile applications where residents primarily interact with notices, submit feedback, manage their profiles, and authenticate.

**Focus**: Resident-only functionality for mobile apps (no admin features, no floor plans, no building management)

## 🎯 **Target Users**

- **Primary**: Mobile app users (Residents)
- **Scope**: Resident-only features (authentication, profile, household info, notices, feedback)

## 🔗 **Base URLs**

### **Development**
```
http://localhost:8000/api/v1
```

### **Production**
```
https://apartment-management-backend-api-production.up.railway.app/api/v1
```

## 🔐 **Authentication**

All protected endpoints require JWT Bearer token authentication:

```http
Authorization: Bearer <your_jwt_token>
```

**Token Management**:
- Tokens expire after 8 days
- No refresh mechanism (re-login required)
- Store tokens securely in mobile app

---

## 🔐 **Authentication Endpoints**

### `POST /auth/login/access-token`
**Login and get access token**
- **Description**: Authenticate user and receive JWT token
- **Access**: Public
- **Body**: Form data (`username`, `password`)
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

## 👤 **User Profile Endpoints**

### `GET /users/me`
**Get current user profile**
- **Description**: Retrieve current user's profile information
- **Access**: Authenticated
- **Response**: 
  ```json
  {
    "user_id": 1,
    "username": "cudan0101@hongloan5c.vn",
    "role": "resident",
    "household_id": 1,
    "building_id": 1,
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

## 🏠 **Household Information**

### `GET /households/me/profile`
**Get household profile**
- **Description**: Retrieve current user's household information
- **Access**: Authenticated (Resident only)
- **Response**: 
  ```json
  {
    "household_id": 1,
    "code": "HL5C-01-01",
    "building": "Khu Dân Cư Hồng Loan 5C",
    "building_id": 1,
    "floor": 1,
    "unit": "01",
    "head_name": "Nguyễn Văn An",
    "phone": "0901234567",
    "status": "active",
    "note": null,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
  ```

---

## 📢 **Notices & Announcements**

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
        "title": "Thông báo bảo trì tòa nhà",
        "content": "Scheduled maintenance on...",
        "created_at": "2024-01-01T00:00:00Z",
        "created_by_user_id": 1,
        "delivered_at": "2024-01-01T00:00:00Z",
        "read_at": null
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

### `POST /notices/{notice_id}/mark-read`
**Mark notice as read**
- **Description**: Mark a notice as read by current user's household
- **Access**: Authenticated (Resident only)
- **Path**: `notice_id` (int)
- **Response**: 
  ```json
  {
    "message": "Notice marked as read"
  }
  ```

---

## 📝 **Feedback System**

### `GET /feedbacks/categories`
**Get feedback categories**
- **Description**: Retrieve available feedback categories
- **Access**: Public
- **Response**: 
  ```json
  [
    {
      "category_id": 1,
      "name": "Bảo trì",
      "description": "Các vấn đề bảo trì tòa nhà"
    },
    {
      "category_id": 2,
      "name": "An ninh",
      "description": "Các vấn đề về an ninh"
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
      "name": "Đã gửi",
      "description": "Phản hồi đã được gửi"
    },
    {
      "status_id": 2,
      "name": "Đang xử lý",
      "description": "Phản hồi đang được xử lý"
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
    "title": "Thang máy bị hỏng",
    "description": "Thang máy ở tòa nhà không hoạt động",
    "category_id": 1,
    "priority_level": "high",
    "building_id": 1,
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
        "title": "Thang máy bị hỏng",
        "description": "Thang máy ở tòa nhà không hoạt động",
        "status_id": 1,
        "category_id": 1,
        "priority_level": "high",
        "building_id": 1,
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

## 🚀 **Mobile App Integration Examples**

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
  console.log('User authenticated:', userInfo.username);
} else {
  // Token invalid, redirect to login
  console.log('Token invalid, redirecting to login');
}
```

### **Login Flow**
```javascript
// 1. Login
const formData = new FormData();
formData.append('username', 'cudan0101@hongloan5c.vn');
formData.append('password', 'Password@123');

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
console.log('User profile:', userProfile);
```

### **Fetch Notices**
```javascript
const noticesResponse = await fetch('/api/v1/notices/?skip=0&limit=20', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const notices = await noticesResponse.json();
console.log('Notices:', notices.data);
// Display notices in mobile UI
```

### **Mark Notice as Read**
```javascript
const markReadResponse = await fetch(`/api/v1/notices/${noticeId}/mark-read`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const result = await markReadResponse.json();
console.log('Notice marked as read:', result.message);
```

### **Submit Feedback**
```javascript
const feedbackData = {
  title: "Thang máy bị hỏng",
  description: "Thang máy ở tòa nhà không hoạt động đúng cách",
  category_id: 1,
  priority_level: "high",
  building_id: 1  // Required field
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
console.log('Feedback submitted:', newFeedback);
```

### **Get Household Profile**
```javascript
const householdResponse = await fetch('/api/v1/households/me/profile', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const household = await householdResponse.json();
console.log('Household info:', household);
```

---

## 🔒 **Security Considerations**

### **Token Management**
- Store JWT tokens securely (use secure storage)
- Handle token expiration gracefully (8-day expiry)
- Implement automatic logout on token expiry

### **Error Handling**
- Implement proper error handling for network failures
- Handle authentication errors (401, 403)
- Provide user-friendly error messages in Vietnamese

### **Data Validation**
- Validate user input before sending to API
- Handle API validation errors appropriately
- Implement offline data caching where appropriate

---

## 📊 **Response Formats**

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
  "message": "Success message in Vietnamese"
}
```

---

## 🎯 **Mobile-Specific Considerations**

### **Offline Support**
- Cache notices for offline reading
- Queue feedback submissions for when connection is restored
- Store user profile locally
- Cache feedback categories and statuses

### **Performance**
- Implement pagination for large data sets
- Use appropriate image compression for attachments
- Implement lazy loading for notices and feedback history
- Cache frequently accessed data

### **User Experience**
- Provide loading states for all API calls
- Implement pull-to-refresh for notices
- Show clear feedback on successful submissions
- Handle network timeouts gracefully

### **Building Context**
- All residents belong to a specific building
- Feedback submissions require `building_id`
- Notices are building-scoped
- Household profiles include building information

---

## 📱 **Mobile App Features Summary**

| Feature | Endpoint | Description |
|---------|----------|-------------|
| **Authentication** | `/auth/login/access-token` | Login and get token |
| **Token Validation** | `/auth/login/test-token` | Validate stored token |
| **Profile** | `/users/me` | Get/update user profile |
| **Password Change** | `/users/me/password` | Change password |
| **Household** | `/households/me/profile` | Get household info |
| **Notices** | `/notices/` | Get household notices |
| **Mark Read** | `/notices/{id}/mark-read` | Mark notice as read |
| **Feedback** | `/feedbacks/` | Submit feedback |
| **History** | `/feedbacks/me/history` | View feedback history |
| **Categories** | `/feedbacks/categories` | Get feedback categories |
| **Statuses** | `/feedbacks/statuses` | Get feedback statuses |

---

## 🧪 **Test Credentials**

### **Sample Resident Users**
| Username | Password | Role | Household | Building ID |
|----------|----------|------|-----------|-------------|
| `cudan0101@hongloan5c.vn` | `Password@123` | `resident` | HL5C-01-01 | `1` |
| `cudan0205@hongloan5c.vn` | `Password@123` | `resident` | HL5C-02-05 | `1` |
| `cudan0310@hongloan5c.vn` | `Password@123` | `resident` | HL5C-03-10 | `1` |

### **Sample Data**
- **Building**: "Khu Dân Cư Hồng Loan 5C" (ID: 1)
- **Feedback Categories**: Bảo trì, An ninh, Vệ sinh, Khác
- **Feedback Statuses**: Đã gửi, Đang xử lý, Đã hoàn thành, Đã hủy

---

## 📚 **Related Documentation**

- [API Endpoints](./API_ENDPOINTS.md) - Complete API documentation
- [API Test Guide](./API_TEST.md) - Testing endpoints with sample data
- [Building Management API](./BUILDING_MANAGEMENT_API.md) - Admin features (not for mobile)

---

**This mobile API provides everything needed for a comprehensive resident-focused mobile apartment management application! 📱✨**