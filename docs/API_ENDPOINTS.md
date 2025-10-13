# 🏢 Apartment Management API - Endpoints Documentation

## 📋 **API Overview**

Complete REST API for apartment management system with role-based access control (Admin vs Resident).

**Base URL**: `http://localhost:8000/api/v1`

---

## **🔐 Authentication Endpoints**

### **POST** `/login/access-token`
- **Description**: Login and get access token
- **Access**: Public
- **Body**: `{"username": "string", "password": "string"}`
- **Response**: `{"access_token": "string", "token_type": "bearer"}`

### **POST** `/login/test-token`
- **Description**: Test access token validity
- **Access**: Authenticated
- **Response**: Current user info

### **POST** `/password-recovery/{email}`
- **Description**: Password recovery (returns token directly)
- **Access**: Public
- **Response**: `{"message": "Password reset token: <token>"}`

### **POST** `/reset-password/`
- **Description**: Reset password with token
- **Access**: Public
- **Body**: `{"token": "string", "new_password": "string"}`

---

## **👥 User Management Endpoints**

### **GET** `/users/`
- **Description**: List all users
- **Access**: Admin only
- **Query**: `skip`, `limit`
- **Response**: `{"data": [...], "count": int}`

### **POST** `/users/`
- **Description**: Create new user
- **Access**: Admin only
- **Body**: `{"username": "string", "password": "string", "role": "admin|resident", "household_id": int}`

### **GET** `/users/me`
- **Description**: Get current user profile
- **Access**: Authenticated
- **Response**: User info

### **PATCH** `/users/me`
- **Description**: Update current user profile
- **Access**: Authenticated
- **Body**: `{"username": "string", "email": "string"}`

### **POST** `/users/signup`
- **Description**: Register new user
- **Access**: Public
- **Body**: `{"username": "string", "password": "string", "role": "resident"}`

---

## **🏢 Building Management Endpoints**

### **GET** `/buildings/`
- **Description**: List buildings with filtering
- **Access**: Admin only
- **Query**: `skip`, `limit`, `is_active`
- **Response**: `{"data": [...], "count": int}`

### **POST** `/buildings/`
- **Description**: Create new building
- **Access**: Admin only
- **Body**: `{"name": "string", "address": "string", "description": "string", "total_floors": int, "total_units_per_floor": int, "is_active": bool}`

### **GET** `/buildings/{building_id}`
- **Description**: Get building by ID
- **Access**: Admin only
- **Response**: Building details with household count

### **PATCH** `/buildings/{building_id}`
- **Description**: Update building
- **Access**: Admin only
- **Body**: Partial building data

### **DELETE** `/buildings/{building_id}`
- **Description**: Delete building
- **Access**: Admin only
- **Response**: `{"message": "Tòa nhà đã được xóa thành công"}`

### **PATCH** `/buildings/{building_id}/floor-plan`
- **Description**: Update building floor plan configuration
- **Access**: Admin only
- **Body**: `{"floor_plan_config": {"floors": {...}, "building_layout": {...}}}`

### **GET** `/buildings/{building_id}/floor-plan`
- **Description**: Get building floor plan configuration
- **Access**: Admin only
- **Response**: `{"building_id": int, "building_name": "string", "floor_plan_config": {...}}`

---

## **🏠 Household Management Endpoints**

### **GET** `/households/`
- **Description**: List households with filtering
- **Access**: Admin only
- **Query**: `skip`, `limit`, `building`, `building_id`, `status`
- **Response**: `{"data": [...], "count": int}`

### **POST** `/households/`
- **Description**: Create new household
- **Access**: Admin only
- **Body**: `{"code": "A-01-01", "building": "A", "floor": 1, "unit": "01", "head_name": "string", "phone": "string", "status": "active|vacant", "building_id": int}`

### **GET** `/households/{household_id}`
- **Description**: Get household by ID
- **Access**: Admin only
- **Response**: Household details

### **PATCH** `/households/{household_id}`
- **Description**: Update household
- **Access**: Admin only
- **Body**: Partial household data

### **DELETE** `/households/{household_id}`
- **Description**: Delete household
- **Access**: Admin only
- **Response**: `{"message": "Household deleted successfully"}`

### **GET** `/households/search/code/{code}`
- **Description**: Search household by code
- **Access**: Admin only
- **Response**: Household details

### **GET** `/households/me/profile`
- **Description**: Get current user's household profile
- **Access**: Resident only
- **Response**: Household details

---

## **📝 Feedback System Endpoints**

### **GET** `/feedbacks/categories`
- **Description**: Get all feedback categories
- **Access**: Public
- **Response**: `[{"category_id": int, "name": "string"}]`

### **POST** `/feedbacks/categories`
- **Description**: Create feedback category
- **Access**: Admin only
- **Body**: `{"name": "string"}`

### **GET** `/feedbacks/statuses`
- **Description**: Get all feedback statuses
- **Access**: Public
- **Response**: `[{"status_id": int, "name": "string", "description": "string"}]`

### **POST** `/feedbacks/statuses`
- **Description**: Create feedback status
- **Access**: Admin only
- **Body**: `{"name": "string", "description": "string"}`

### **GET** `/feedbacks/`
- **Description**: List feedbacks with filtering
- **Access**: Admin only
- **Query**: `skip`, `limit`, `household_id`, `status_id`, `category_id`
- **Response**: `{"data": [...], "count": int}`

### **POST** `/feedbacks/`
- **Description**: Create new feedback
- **Access**: Resident only
- **Body**: `{"title": "string", "content": "string", "household_id": int, "category_id": int, "priority": "low|medium|high"}`

### **GET** `/feedbacks/{feedback_id}`
- **Description**: Get feedback by ID
- **Access**: Authenticated (Residents see only their own)
- **Response**: Feedback details

### **PATCH** `/feedbacks/{feedback_id}`
- **Description**: Update feedback
- **Access**: Authenticated (Admins: all fields, Residents: title/content/priority only)
- **Body**: Partial feedback data

### **DELETE** `/feedbacks/{feedback_id}`
- **Description**: Delete feedback
- **Access**: Admin only
- **Response**: `{"message": "Feedback deleted successfully"}`

### **GET** `/feedbacks/me/history`
- **Description**: Get current user's feedback history
- **Access**: Resident only
- **Query**: `skip`, `limit`
- **Response**: `{"data": [...], "count": int}`

### **GET** `/feedbacks/admin/dashboard/stats`
- **Description**: Get feedback statistics for dashboard
- **Access**: Admin only
- **Response**: `{"total_feedbacks": int, "by_status": {...}, "by_category": {...}}`

---

## **📢 Notice System Endpoints**

### **GET** `/notices/admin/`
- **Description**: List all notices for admin management
- **Access**: Admin only
- **Query**: `skip`, `limit`
- **Response**: `{"data": [...], "count": int}`

### **POST** `/notices/admin/`
- **Description**: Create new notice
- **Access**: Admin only
- **Body**: `{"title": "string", "content": "string"}`

### **GET** `/notices/admin/{notice_id}`
- **Description**: Get notice by ID for admin
- **Access**: Admin only
- **Response**: Notice details

### **PATCH** `/notices/admin/{notice_id}`
- **Description**: Update notice
- **Access**: Admin only
- **Body**: Partial notice data

### **DELETE** `/notices/admin/{notice_id}`
- **Description**: Delete notice
- **Access**: Admin only
- **Response**: `{"message": "Notice deleted successfully"}`

### **POST** `/notices/admin/{notice_id}/targets`
- **Description**: Add notification target to notice
- **Access**: Admin only
- **Body**: `{"household_id": int}`

### **GET** `/notices/admin/{notice_id}/targets`
- **Description**: Get notification targets for a notice
- **Access**: Admin only
- **Response**: `[{"notice_id": int, "household_id": int, "delivered_at": datetime, "read_at": datetime}]`

### **POST** `/notices/admin/{notice_id}/broadcast`
- **Description**: Broadcast notice to all active households
- **Access**: Admin only
- **Response**: `{"message": "Notice broadcasted to X households", "targets_created": int}`

### **GET** `/notices/`
- **Description**: Get notices for current user's household
- **Access**: Resident only
- **Query**: `skip`, `limit`
- **Response**: `{"data": [...], "count": int}`

### **GET** `/notices/{notice_id}`
- **Description**: Get notice by ID for resident
- **Access**: Resident only
- **Response**: Notice details

### **POST** `/notices/{notice_id}/mark-read`
- **Description**: Mark notice as read by current user's household
- **Access**: Resident only
- **Response**: `{"message": "Notice marked as read"}`

### **GET** `/notices/admin/{notice_id}/stats`
- **Description**: Get notice delivery and read statistics
- **Access**: Admin only
- **Response**: `{"notice_id": int, "total_targets": int, "delivered": int, "read": int, "delivery_rate": float, "read_rate": float}`

---

## **🔧 Utility Endpoints**

### **GET** `/utils/health-check/`
- **Description**: Health check endpoint
- **Access**: Public
- **Response**: `true`

---

## **📊 Feature Mapping**

### **Desktop Admin Features (D-XX)**
- **D-01 Dashboard**: `/feedbacks/admin/dashboard/stats`
- **D-02 Building Management**: `/buildings/` (CRUD + floor-plan)
- **D-03 Feedback Management**: `/feedbacks/` (GET, PATCH)
- **D-04 Household Management**: `/households/` (CRUD)
- **D-05 Notice Management**: `/notices/admin/` (CRUD)

### **Mobile Resident Features (M-XX)**
- **M-03 Household Profile**: `/households/me/profile`
- **M-04 Send Feedback**: `/feedbacks/` (POST)
- **M-05 Feedback History**: `/feedbacks/me/history`
- **M-06 View Notices**: `/notices/` (GET, mark-read)

---

## **🔒 Security & Access Control**

### **Role-Based Access**
- **Admin**: Full access to all endpoints
- **Resident**: Limited access to own household data
- **Public**: Authentication and health check only

### **Authentication**
- **Method**: JWT Bearer tokens
- **Header**: `Authorization: Bearer <token>`
- **Session**: No persistent sessions (logout on app close)

### **Validation**
- **Input**: Pydantic model validation
- **Business Logic**: Duplicate prevention, ownership checks
- **Error Handling**: HTTP status codes with descriptive messages

---

## **🚀 Usage Examples**

### **Admin Login & Create Building**
```bash
# Login
curl -X POST "http://localhost:8000/api/v1/login/access-token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Create building
curl -X POST "http://localhost:8000/api/v1/buildings/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Tòa A - Chung cư Trung Nguyên", "address": "123 Đường ABC, Quận 1, TP.HCM", "total_floors": 20, "total_units_per_floor": 4, "is_active": true}'

# Update floor plan
curl -X PATCH "http://localhost:8000/api/v1/buildings/1/floor-plan" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"floor_plan_config": {"floors": {"1": {"name": "Tầng 1", "units": {"101": {"type": "apartment", "area": 85.5}}}}}}'
```

### **Admin Create Household with Building**
```bash
# Create household linked to building
curl -X POST "http://localhost:8000/api/v1/households/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"code": "A-01-01", "building": "A", "floor": 1, "unit": "01", "head_name": "John Doe", "phone": "0123456789", "building_id": 1}'
```

### **Resident Login & Send Feedback**
```bash
# Login
curl -X POST "http://localhost:8000/api/v1/login/access-token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=resident1&password=password123"

# Send feedback
curl -X POST "http://localhost:8000/api/v1/feedbacks/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Broken Elevator", "content": "Elevator not working", "household_id": 1, "category_id": 1, "priority": "high"}'
```

### **Admin Create & Broadcast Notice**
```bash
# Create notice
curl -X POST "http://localhost:8000/api/v1/notices/admin/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Maintenance Notice", "content": "Water will be shut off tomorrow"}'

# Broadcast to all households
curl -X POST "http://localhost:8000/api/v1/notices/admin/1/broadcast" \
  -H "Authorization: Bearer <token>"
```

---

## **📈 Next Steps**

1. **Database Migration**: Run `alembic upgrade head` ✅ **COMPLETED**
2. **Building Management**: Multi-building support with floor plans ✅ **COMPLETED**
3. **Initial Data**: Create default buildings, households, categories and statuses ✅ **COMPLETED**
4. **File Upload**: Implement attachment system for feedback
5. **CSV Export**: Add export functionality for reports
6. **Real-time**: WebSocket for live updates
7. **Testing**: Comprehensive API testing
8. **Frontend Integration**: Desktop and Mobile app development

The API now supports **multi-building apartment management** with **floor plan visualization**! 🎉
