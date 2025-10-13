# Apartment Management System - API Documentation

## Overview

The Apartment Management System is a comprehensive backend API built with FastAPI that provides complete management capabilities for apartment complexes, including user management, household administration, feedback systems, and notice broadcasting.

## Features

### 🏠 **Household Management**
- Complete apartment/household lifecycle management
- Building and unit organization
- Status tracking (active/vacant)
- Resident assignment and management

### 👥 **User Management**
- Role-based access control (Admin/Resident)
- Secure authentication with JWT tokens
- Password management and recovery
- User profile management

### 📝 **Feedback System**
- Comprehensive feedback submission and tracking
- Category-based organization
- Status workflow management
- File attachment support
- Admin assignment and resolution tracking

### 📢 **Notice Broadcasting**
- Targeted notice distribution
- Household-specific notifications
- Read status tracking
- Priority-based delivery
- Admin dashboard for notice management

### 🔐 **Security & Authentication**
- JWT-based authentication
- Role-based authorization
- Password recovery system
- Secure token management

### 📊 **Health Monitoring**
- Application health checks
- Database connectivity monitoring
- Service readiness indicators
- Performance metrics

## API Base URL

```
https://apartment-management-backend-api-production.up.railway.app/
```

## Authentication

The API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your_jwt_token>
```

## API Endpoints

### Health Check Endpoints

#### `GET /health/`
Basic health check endpoint
- **Response**: Application status and version information
- **Authentication**: Not required

#### `GET /health/ready`
Readiness check including database connectivity
- **Response**: Service health with database status
- **Authentication**: Not required

#### `GET /health/live`
Liveness check for basic application health
- **Response**: Application status
- **Authentication**: Not required

---

## Authentication Endpoints (`/api/v1/auth`)

### `POST /api/v1/auth/login/access-token`
OAuth2 compatible token login
- **Body**: `username`, `password` (form data)
- **Response**: JWT access token
- **Authentication**: Not required

### `POST /api/v1/auth/login/test-token`
Test access token validity
- **Response**: Current user information
- **Authentication**: Required (Bearer token)

### `POST /api/v1/auth/password-recovery/{username}`
Password recovery request
- **Path**: `username` (string)
- **Response**: Recovery token information
- **Authentication**: Not required

### `POST /api/v1/auth/reset-password/`
Reset password using recovery token
- **Body**: `token`, `new_password`
- **Response**: Success message
- **Authentication**: Not required

---

## User Management Endpoints (`/api/v1/users`)

### `GET /api/v1/users/`
Retrieve all users
- **Query Parameters**: `skip` (int), `limit` (int)
- **Response**: List of users with count
- **Authentication**: Required (Bearer token)

### `POST /api/v1/users/`
Create new user
- **Body**: `username`, `password`, `role`, `household_id`
- **Response**: Created user information
- **Authentication**: Required (Bearer token)

### `GET /api/v1/users/me`
Get current user profile
- **Response**: Current user information
- **Authentication**: Required (Bearer token)

### `PATCH /api/v1/users/me`
Update own user profile
- **Body**: `username`, `password`, `role`, `household_id` (optional fields)
- **Response**: Updated user information
- **Authentication**: Required (Bearer token)

### `PATCH /api/v1/users/me/password`
Update own password
- **Body**: `current_password`, `new_password`
- **Response**: Success message
- **Authentication**: Required (Bearer token)

### `DELETE /api/v1/users/me`
Delete own user account
- **Response**: Success message
- **Authentication**: Required (Bearer token)

### `POST /api/v1/users/signup`
Register new user (public endpoint)
- **Body**: `username`, `password`, `role`, `household_id`
- **Response**: Created user information
- **Authentication**: Not required

### `GET /api/v1/users/{user_id}`
Get specific user by ID
- **Path**: `user_id` (int)
- **Response**: User information
- **Authentication**: Required (Bearer token)
- **Authorization**: Admin only (or own profile)

### `PATCH /api/v1/users/{user_id}`
Update specific user
- **Path**: `user_id` (int)
- **Body**: `username`, `password`, `role`, `household_id` (optional fields)
- **Response**: Updated user information
- **Authentication**: Required (Bearer token)

### `DELETE /api/v1/users/{user_id}`
Delete specific user
- **Path**: `user_id` (int)
- **Response**: Success message
- **Authentication**: Required (Bearer token)

---

## Household Management Endpoints (`/api/v1/households`)

### `GET /api/v1/households/`
Retrieve households with filtering
- **Query Parameters**: 
  - `skip` (int): Pagination offset
  - `limit` (int): Results per page (1-1000)
  - `building` (string): Filter by building/block
  - `status` (string): Filter by status (active/vacant)
- **Response**: List of households with count
- **Authentication**: Required (Admin only)

### `POST /api/v1/households/`
Create new household
- **Body**: `household_code`, `building`, `unit_number`, `floor`, `status`, `description`
- **Response**: Created household information
- **Authentication**: Required (Admin only)

### `GET /api/v1/households/{household_id}`
Get household by ID
- **Path**: `household_id` (int)
- **Response**: Household information
- **Authentication**: Required (Admin only)

### `PATCH /api/v1/households/{household_id}`
Update household
- **Path**: `household_id` (int)
- **Body**: `household_code`, `building`, `unit_number`, `floor`, `status`, `description` (optional fields)
- **Response**: Updated household information
- **Authentication**: Required (Admin only)

### `DELETE /api/v1/households/{household_id}`
Delete household
- **Path**: `household_id` (int)
- **Response**: Success message
- **Authentication**: Required (Admin only)

### `GET /api/v1/households/search/code/{code}`
Search household by code
- **Path**: `code` (string)
- **Response**: Household information
- **Authentication**: Required (Admin only)

### `GET /api/v1/households/me/profile`
Get current user's household profile
- **Response**: User's household information
- **Authentication**: Required (Resident only)

---

## Feedback System Endpoints (`/api/v1/feedbacks`)

### Feedback Categories

#### `GET /api/v1/feedbacks/categories`
Get all feedback categories
- **Response**: List of feedback categories
- **Authentication**: Not required

#### `POST /api/v1/feedbacks/categories`
Create feedback category
- **Body**: `name`, `description`
- **Response**: Created category information
- **Authentication**: Required (Admin only)

#### `PATCH /api/v1/feedbacks/categories/{category_id}`
Update feedback category
- **Path**: `category_id` (int)
- **Body**: `name` (optional), `description` (optional)
- **Response**: Updated category information
- **Authentication**: Required (Admin only)

#### `DELETE /api/v1/feedbacks/categories/{category_id}`
Delete feedback category
- **Path**: `category_id` (int)
- **Response**: Success message
- **Authentication**: Required (Admin only)
- **Note**: Cannot delete categories that are being used by feedbacks

### Feedback Statuses

#### `GET /api/v1/feedbacks/statuses`
Get all feedback statuses
- **Response**: List of feedback statuses
- **Authentication**: Not required

#### `POST /api/v1/feedbacks/statuses`
Create feedback status
- **Body**: `name`, `description`, `color`
- **Response**: Created status information
- **Authentication**: Required (Admin only)

#### `DELETE /api/v1/feedbacks/statuses/{status_id}`
Delete feedback status
- **Path**: `status_id` (int)
- **Response**: Success message
- **Authentication**: Required (Admin only)
- **Note**: Cannot delete statuses that are being used by feedbacks

#### `PATCH /api/v1/feedbacks/{feedback_id}/status`
Update feedback status
- **Path**: `feedback_id` (int)
- **Body**: `status_id` (required)
- **Response**: Updated feedback information
- **Authentication**: Required (Admin only)

### Feedback Management

#### `GET /api/v1/feedbacks/`
Retrieve feedbacks with filtering
- **Query Parameters**:
  - `skip` (int): Pagination offset
  - `limit` (int): Results per page (1-1000)
  - `household_id` (int): Filter by household
  - `status_id` (int): Filter by status
  - `category_id` (int): Filter by category
- **Response**: List of feedbacks with count
- **Authentication**: Required (Admin only)

#### `POST /api/v1/feedbacks/`
Create new feedback
- **Body**: `title`, `description`, `category_id`, `priority_level`, `attachments`
- **Response**: Created feedback information
- **Authentication**: Required (Resident only)

#### `GET /api/v1/feedbacks/{feedback_id}`
Get feedback by ID
- **Path**: `feedback_id` (int)
- **Response**: Feedback information
- **Authentication**: Required (Resident can only see own feedbacks)

#### `PATCH /api/v1/feedbacks/{feedback_id}`
Update feedback
- **Path**: `feedback_id` (int)
- **Body**: `title`, `description`, `status_id`, `assigned_admin_id`, `resolution_notes` (optional fields)
- **Response**: Updated feedback information
- **Authentication**: Required (Admin can update any, Resident can update own)

#### `DELETE /api/v1/feedbacks/{feedback_id}`
Delete feedback
- **Path**: `feedback_id` (int)
- **Response**: Success message
- **Authentication**: Required (Admin only)

### Resident-Specific Endpoints

#### `GET /api/v1/feedbacks/me/history`
Get current user's feedback history
- **Query Parameters**: `skip` (int), `limit` (int)
- **Response**: User's feedback history
- **Authentication**: Required (Resident only)

### Admin Dashboard

#### `GET /api/v1/feedbacks/admin/dashboard/stats`
Get feedback statistics for dashboard
- **Response**: Dashboard statistics
- **Authentication**: Required (Admin only)

### New PATCH Endpoints Examples

#### Update Feedback Status
```bash
curl -X PATCH "http://localhost:8000/api/v1/feedbacks/123/status" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "status_id": 2
  }'
```

**Available Status IDs:**
- `1` - Open: "Phản hồi mới được gửi"
- `2` - In Progress: "Phản hồi đang được xử lý"
- `3` - Pending Review: "Chờ quản trị viên xem xét"
- `4` - Resolved: "Phản hồi đã được giải quyết"
- `5` - Closed: "Phản hồi đã đóng"

#### Update Feedback Category
```bash
curl -X PATCH "http://localhost:8000/api/v1/feedbacks/categories/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "name": "Bảo trì chung",
    "description": "Yêu cầu bảo trì và sửa chữa chung"
  }'
```

#### Delete Feedback Category
```bash
curl -X DELETE "http://localhost:8000/api/v1/feedbacks/categories/1" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN"
```

**Response:**
```json
{
  "message": "Danh mục phản hồi đã được xóa thành công"
}
```

**Error Response (if category is in use):**
```json
{
  "detail": "Không thể xóa danh mục này vì có 5 phản hồi đang sử dụng"
}
```

**Available Categories (Vietnamese):**
- "Bảo trì" - "Yêu cầu bảo trì chung"
- "Hệ thống nước" - "Vấn đề và sửa chữa hệ thống nước"
- "Hệ thống điện" - "Vấn đề và sửa chữa điện"
- "An ninh" - "Vấn đề và mối quan tâm về an ninh"
- "Vệ sinh" - "Yêu cầu vệ sinh và làm sạch"
- "Tiếng ồn" - "Khiếu nại về tiếng ồn"
- "Khác" - "Các vấn đề khác"

#### Partial Updates
Both PATCH endpoints support partial updates - only send the fields you want to change:

```bash
# Update only category name
curl -X PATCH "http://localhost:8000/api/v1/feedbacks/categories/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "name": "Bảo trì mới"
  }'

# Update only category description
curl -X PATCH "http://localhost:8000/api/v1/feedbacks/categories/1" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADMIN_TOKEN" \
  -d '{
    "description": "Mô tả mới cho danh mục"
  }'
```

---

## Notice System Endpoints (`/api/v1/notices`)

### Admin Notice Management

#### `GET /api/v1/notices/admin/`
Retrieve all notices for admin management
- **Query Parameters**: `skip` (int), `limit` (int)
- **Response**: List of notices with count
- **Authentication**: Required (Admin only)

#### `POST /api/v1/notices/admin/`
Create new notice
- **Body**: `title`, `content`, `priority_level`, `expiry_date`
- **Response**: Created notice information
- **Authentication**: Required (Admin only)

#### `GET /api/v1/notices/admin/{notice_id}`
Get notice by ID for admin
- **Path**: `notice_id` (int)
- **Response**: Notice information
- **Authentication**: Required (Admin only)

#### `PATCH /api/v1/notices/admin/{notice_id}`
Update notice
- **Path**: `notice_id` (int)
- **Body**: `title`, `content`, `priority_level`, `expiry_date` (optional fields)
- **Response**: Updated notice information
- **Authentication**: Required (Admin only)

#### `DELETE /api/v1/notices/admin/{notice_id}`
Delete notice
- **Path**: `notice_id` (int)
- **Response**: Success message
- **Authentication**: Required (Admin only)

### Notification Target Management

#### `POST /api/v1/notices/admin/{notice_id}/targets`
Add notification target to notice
- **Path**: `notice_id` (int)
- **Body**: `household_id`, `target_type`
- **Response**: Created target information
- **Authentication**: Required (Admin only)

#### `GET /api/v1/notices/admin/{notice_id}/targets`
Get notification targets for a notice
- **Path**: `notice_id` (int)
- **Response**: List of notification targets
- **Authentication**: Required (Admin only)

#### `POST /api/v1/notices/admin/{notice_id}/broadcast`
Broadcast notice to all active households
- **Path**: `notice_id` (int)
- **Response**: Broadcast results
- **Authentication**: Required (Admin only)

### Resident Notice Viewing

#### `GET /api/v1/notices/`
Retrieve notices for current user's household
- **Query Parameters**: `skip` (int), `limit` (int)
- **Response**: List of notices for user's household
- **Authentication**: Required (Resident only)

#### `GET /api/v1/notices/{notice_id}`
Get notice by ID for resident
- **Path**: `notice_id` (int)
- **Response**: Notice information
- **Authentication**: Required (Resident only)

#### `POST /api/v1/notices/{notice_id}/mark-read`
Mark notice as read by current user's household
- **Path**: `notice_id` (int)
- **Response**: Success message
- **Authentication**: Required (Resident only)

### Notice Statistics

#### `GET /api/v1/notices/admin/{notice_id}/stats`
Get notice delivery and read statistics
- **Path**: `notice_id` (int)
- **Response**: Notice statistics
- **Authentication**: Required (Admin only)

---

## Data Models

### User Model
```json
{
  "user_id": 1,
  "username": "john_doe",
  "role": "resident",
  "household_id": 5,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Household Model
```json
{
  "household_id": 1,
  "household_code": "A-101",
  "building": "Building A",
  "unit_number": "101",
  "floor": 1,
  "status": "active",
  "description": "2-bedroom apartment",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Feedback Model
```json
{
  "feedback_id": 1,
  "title": "Broken Elevator",
  "description": "Elevator in Building A is not working",
  "category_id": 1,
  "status_id": 1,
  "priority_level": "high",
  "household_id": 1,
  "created_by_user_id": 1,
  "assigned_admin_id": 2,
  "resolution_notes": "Technician called",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Notice Model
```json
{
  "notice_id": 1,
  "title": "Maintenance Notice",
  "content": "Scheduled maintenance on Sunday",
  "priority_level": "medium",
  "expiry_date": "2024-01-15T00:00:00Z",
  "created_by_user_id": 2,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

## Error Responses

### Standard Error Format
```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting

Currently, no rate limiting is implemented. Consider implementing rate limiting for production deployments.

## CORS Configuration

The API supports CORS for cross-origin requests. Configure allowed origins in the environment variables.

## Environment Variables

Key environment variables for configuration:

```bash
# Database
POSTGRES_SERVER=localhost
POSTGRES_USER=your_username
POSTGRES_PASSWORD=your_password
POSTGRES_DB=apartment_management

# Security
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Application
PROJECT_NAME=Apartment Management API
PROJECT_VERSION=1.0.0
ENVIRONMENT=development
API_V1_STR=/api/v1

# CORS
BACKEND_CORS_ORIGINS=["http://localhost:3000", "http://localhost:8080"]
```

## Getting Started

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up Database**
   - Ensure PostgreSQL is running
   - Create the database: `apartment_management`
   - Update environment variables

3. **Run the Application**
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

4. **Access API Documentation**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`
   - OpenAPI JSON: `http://localhost:8000/api/v1/openapi.json`

## Testing the API

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/users/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin_user",
    "password": "secure_password",
    "role": "admin"
  }'
```

### 2. Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login/access-token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin_user&password=secure_password"
```

### 3. Use Token for Authenticated Requests
```bash
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Support

For technical support or questions about the API, please refer to the project documentation or contact the development team.

---

**Version**: 1.1.0  
**Last Updated**: December 2024  
**Framework**: FastAPI  
**Database**: PostgreSQL  
**Authentication**: JWT

## Recent Updates (v1.1.0)

### New Features
- ✅ **PATCH /api/v1/feedbacks/{id}/status** - Update feedback status (Admin only)
- ✅ **PATCH /api/v1/feedbacks/categories/{id}** - Update feedback categories (Admin only)
- ✅ **DELETE /api/v1/feedbacks/categories/{id}** - Delete feedback categories (Admin only)
- ✅ **Vietnamese Localization** - All feedback categories and statuses now support Vietnamese names and descriptions
- ✅ **Enhanced Dashboard** - Updated statistics with Vietnamese labels
- ✅ **Safety Checks** - Category deletion prevents removal of categories in use by feedbacks

### Breaking Changes
- None - All existing endpoints remain compatible

### Migration Required
- Database schema updates needed for new description and timestamp fields
- See `DEPLOYMENT_GUIDE.md` for detailed migration instructions
