# 📱 Mobile Backend API Documentation

## 📋 **Overview**

This document outlines the **mobile-specific API endpoints** for the Apartment Management System. These endpoints are designed specifically for mobile applications where residents primarily interact with notices, submit feedback, manage their profiles, and authenticate.

**Focus**: Resident-only functionality for mobile apps (no admin features, no floor plans, no building management)

**Key Concept**: All resident operations are **building-scoped** - residents can only access data from their own building, ensuring proper data isolation and security.

## 🎯 **Target Users**

- **Primary**: Mobile app users (Residents)
- **Scope**: Resident-only features (authentication, profile, household info, notices, feedback)
- **Building Context**: Each resident belongs to a specific building and can only access building-specific data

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

**Important**: After login, always fetch the user profile to get their `building_id` - this is required for most API calls.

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

### `GET /households/profile`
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

### `GET /buildings/{building_id}/notices/`
**Get notices for current household in a specific building**
- **Description**: Retrieve notices targeted to current user's household within a specific building
- **Access**: Authenticated (Resident only)
- **Path Parameters**: `building_id` (int) - Must match user's building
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

### `GET /buildings/{building_id}/notices/{notice_id}`
**Get specific notice details**
- **Description**: Retrieve detailed information about a specific notice
- **Access**: Authenticated (Resident only)
- **Path Parameters**: 
  - `building_id` (int) - Must match user's building
  - `notice_id` (int)
- **Response**: Detailed notice information

### `POST /buildings/{building_id}/notices/{notice_id}/mark-read`
**Mark notice as read**
- **Description**: Mark a notice as read by current user's household
- **Access**: Authenticated (Resident only)
- **Path Parameters**: 
  - `building_id` (int) - Must match user's building
  - `notice_id` (int)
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
- **Description**: Retrieve available feedback categories (global across all buildings)
- **Access**: Public
- **Response**: 
  ```json
  [
    {
      "category_id": 1,
      "name": "Bảo trì"
    },
    {
      "category_id": 2,
      "name": "An ninh"
    }
  ]
  ```

### `GET /feedbacks/statuses`
**Get feedback statuses**
- **Description**: Retrieve available feedback statuses (global across all buildings)
- **Access**: Public
- **Response**: 
  ```json
  [
    {
      "status_id": 1,
      "name": "Đã gửi"
    },
    {
      "status_id": 2,
      "name": "Đang xử lý"
    }
  ]
  ```

### `POST /buildings/{building_id}/feedbacks/`
**Submit new feedback**
- **Description**: Create new feedback submission for a specific building
- **Access**: Authenticated (Resident only)
- **Path Parameters**: `building_id` (int) - Must match user's building
- **Body**: 
  ```json
  {
    "title": "Thang máy bị hỏng",
    "content": "Thang máy ở tòa nhà không hoạt động",
    "category_id": 1,
    "priority": "high",
    "household_id": 1,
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
        "content": "Thang máy ở tòa nhà không hoạt động",
        "status_id": 1,
        "category_id": 1,
        "priority": "high",
        "building_id": 1,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      }
    ],
    "count": 5
  }
  ```

### `GET /buildings/{building_id}/feedbacks/{feedback_id}`
**Get specific feedback details**
- **Description**: Retrieve detailed information about a specific feedback
- **Access**: Authenticated (Resident can only see own feedbacks)
- **Path Parameters**: 
  - `building_id` (int) - Must match user's building
  - `feedback_id` (int)
- **Response**: Detailed feedback information

### `PATCH /buildings/{building_id}/feedbacks/{feedback_id}`
**Update feedback**
- **Description**: Update feedback (limited fields for residents)
- **Access**: Authenticated (Resident can only update own feedbacks)
- **Path Parameters**: 
  - `building_id` (int) - Must match user's building
  - `feedback_id` (int)
- **Body**: 
  ```json
  {
    "title": "Updated title",
    "content": "Updated description"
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
  console.log('User building ID:', userInfo.building_id);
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
console.log('Building ID:', userProfile.building_id);
```

### **Fetch Notices**
```javascript
const buildingId = userProfile.building_id;
const noticesResponse = await fetch(`/api/v1/buildings/${buildingId}/notices/?skip=0&limit=20`, {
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
const markReadResponse = await fetch(`/api/v1/buildings/${buildingId}/notices/${noticeId}/mark-read`, {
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
  content: "Thang máy ở tòa nhà không hoạt động đúng cách",
  category_id: 1,
  priority: "high",
  household_id: userProfile.household_id
};

const feedbackResponse = await fetch(`/api/v1/buildings/${buildingId}/feedbacks/`, {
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

### **Get Feedback Categories**
```javascript
const categoriesResponse = await fetch('/api/v1/feedbacks/categories', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

const categories = await categoriesResponse.json();
console.log('Available categories:', categories);
```

### **Get Household Profile**
```javascript
const householdResponse = await fetch('/api/v1/households/profile', {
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
- All building-scoped endpoints require `building_id` in the path
- Notices are building-scoped
- Household profiles include building information
- Feedback categories and statuses are building-specific

---

## 📱 **Mobile App Features Summary**

| Feature | Endpoint | Description |
|---------|----------|-------------|
| **Authentication** | `/auth/login/access-token` | Login and get token |
| **Token Validation** | `/auth/login/test-token` | Validate stored token |
| **Profile** | `/users/me` | Get/update user profile |
| **Password Change** | `/users/me/password` | Change password |
| **Household** | `/households/profile` | Get household info |
| **Notices** | `/buildings/{building_id}/notices/` | Get household notices |
| **Mark Read** | `/buildings/{building_id}/notices/{id}/mark-read` | Mark notice as read |
| **Feedback** | `/buildings/{building_id}/feedbacks/` | Submit feedback |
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
- **Feedback Categories**: Global across all buildings (see detailed list below)
- **Feedback Statuses**: Global across all buildings (see detailed list below)

---

## 📋 **Pre-loaded Feedback Data**

### **Feedback Categories** (Global)
The following feedback categories are automatically created when the system initializes:

| Category ID | Category Name | Description |
|-------------|---------------|-------------|
| 1 | `Bảo trì - Sửa chữa` | Maintenance and repair issues |
| 2 | `An ninh` | Security-related concerns |
| 3 | `Vệ sinh` | Cleaning and hygiene issues |
| 4 | `Điện nước` | Electrical and water problems |
| 5 | `Internet - WiFi` | Internet and WiFi connectivity |
| 6 | `Thang máy` | Elevator issues |
| 7 | `Bãi đỗ xe` | Parking lot problems |
| 8 | `Tiếng ồn` | Noise complaints |
| 9 | `Khác` | Other miscellaneous issues |

**API Response Example:**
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

### **Feedback Statuses** (Global)
The following feedback statuses are automatically created when the system initializes:

| Status ID | Status Name | Description |
|-----------|-------------|-------------|
| 1 | `Đã tiếp nhận` | Feedback has been received |
| 2 | `Đang xử lý` | Feedback is being processed |
| 3 | `Đã hoàn thành` | Feedback has been completed |
| 4 | `Đã đóng` | Feedback has been closed |

**API Response Example:**
```json
[
  {"status_id": 1, "name": "Đã tiếp nhận"},
  {"status_id": 2, "name": "Đang xử lý"},
  {"status_id": 3, "name": "Đã hoàn thành"},
  {"status_id": 4, "name": "Đã đóng"}
]
```

### **Mobile App Integration Notes**

**For Categories:**
- Use these exact category names in your mobile app UI
- Categories are global - same across all buildings
- Cache these categories for offline feedback creation
- Display category names in Vietnamese as shown above

**For Statuses:**
- Use these exact status names in your mobile app UI
- Statuses are global - same across all buildings
- Show status badges with appropriate colors:
  - `Đã tiếp nhận` - Blue (received)
  - `Đang xử lý` - Orange (in progress)
  - `Đã hoàn thành` - Green (completed)
  - `Đã đóng` - Gray (closed)

**Sample Mobile UI Implementation:**
```javascript
// Category dropdown options
const categoryOptions = [
  { id: 1, name: "Bảo trì - Sửa chữa" },
  { id: 2, name: "An ninh" },
  { id: 3, name: "Vệ sinh" },
  { id: 4, name: "Điện nước" },
  { id: 5, name: "Internet - WiFi" },
  { id: 6, name: "Thang máy" },
  { id: 7, name: "Bãi đỗ xe" },
  { id: 8, name: "Tiếng ồn" },
  { id: 9, name: "Khác" }
];

// Status badge colors
const statusColors = {
  "Đã tiếp nhận": "#007bff", // Blue
  "Đang xử lý": "#fd7e14",   // Orange
  "Đã hoàn thành": "#28a745", // Green
  "Đã đóng": "#6c757d"       // Gray
};
```

---

## 🔄 **Migration Notes**

### **Breaking Changes**
The following endpoints have been updated to include `building_id` in the path:

**Before:**
- `GET /notices/` → `GET /buildings/{building_id}/notices/`
- `GET /notices/{notice_id}` → `GET /buildings/{building_id}/notices/{notice_id}`
- `POST /notices/{notice_id}/mark-read` → `POST /buildings/{building_id}/notices/{notice_id}/mark-read`
- `POST /feedbacks/` → `POST /buildings/{building_id}/feedbacks/`
- `GET /feedbacks/{feedback_id}` → `GET /buildings/{building_id}/feedbacks/{feedback_id}`
- `PATCH /feedbacks/{feedback_id}` → `PATCH /buildings/{building_id}/feedbacks/{feedback_id}`

**Unchanged Endpoints:**
- `GET /users/me` ✓
- `PATCH /users/me` ✓
- `PATCH /users/me/password` ✓
- `GET /households/profile` ✓ (changed from /me/profile due to route conflict)
- `GET /feedbacks/me/history` ✓
- `GET /feedbacks/categories` ✓ (global)
- `GET /feedbacks/statuses` ✓ (global)
- All `/auth/*` endpoints ✓

### **Frontend Migration Steps**
1. **Update API calls** to include `building_id` from user profile
2. **Update error handling** for building access validation
3. **Update caching** to be building-specific
4. **Test all endpoints** with the new building-scoped structure

---

## 📚 **Related Documentation**

- [API Endpoints](./API_ENDPOINTS.md) - Complete API documentation
- [API Test Guide](./API_TEST.md) - Testing endpoints with sample data
- [Building Management API](./BUILDING_MANAGEMENT_API.md) - Admin features (not for mobile)

---

**This mobile API provides everything needed for a comprehensive resident-focused mobile apartment management application with proper building-scoped operations! 📱✨**