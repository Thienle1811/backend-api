# 🧪 API Testing Guide - Swagger UI Ready

## 📋 **Introduction**

This document provides ready-to-use test data for testing all API endpoints in Swagger UI. All JSON payloads are copy-paste ready and based on the initial sample data from `initial_data_simple.py`.

### **Prerequisites**
- ✅ Server running on `http://localhost:8000`
- ✅ Initial data loaded (run `python app/initial_data_simple.py`)
- ✅ Swagger UI accessible at `http://localhost:8000/docs`

### **How to Use**
1. Copy the JSON payloads from this document
2. Paste into Swagger UI request bodies
3. Adjust IDs based on your actual database values
4. Use the "Authorize" button in Swagger to set Bearer tokens

### **Important Notes**
- **IDs may vary**: Check your database for actual IDs
- **Building ID**: Likely `1` (first building)
- **Token Expiration**: Tokens expire after 24 hours
- **Authorization**: Click "Authorize" in Swagger and enter `Bearer <your_token>`

---

## 🔐 **Test Credentials**

### **Admin User**
| Field | Value |
|-------|-------|
| **Username** | `nhattan2409cantho@gmail.com` |
| **Password** | `Abc@12345` |
| **Role** | `admin` |
| **Building ID** | `null` |

### **Resident Users** (10 sample users)
| Username | Password | Role | Household | Building ID |
|----------|----------|------|-----------|-------------|
| `cudan0101@hongloan5c.vn` | `Password@123` | `resident` | HL5C-01-01 | `1` |
| `cudan0205@hongloan5c.vn` | `Password@123` | `resident` | HL5C-02-05 | `1` |
| `cudan0310@hongloan5c.vn` | `Password@123` | `resident` | HL5C-03-10 | `1` |
| `cudan0415@hongloan5c.vn` | `Password@123` | `resident` | HL5C-04-15 | `1` |
| `cudan0502@hongloan5c.vn` | `Password@123` | `resident` | HL5C-05-02 | `1` |
| `cudan0608@hongloan5c.vn` | `Password@123` | `resident` | HL5C-06-08 | `1` |
| `cudan0712@hongloan5c.vn` | `Password@123` | `resident` | HL5C-07-12 | `1` |
| `cudan0818@hongloan5c.vn` | `Password@123` | `resident` | HL5C-08-18 | `1` |
| `cudan0906@hongloan5c.vn` | `Password@123` | `resident` | HL5C-09-06 | `1` |
| `cudan1020@hongloan5c.vn` | `Password@123` | `resident` | HL5C-10-20 | `1` |

---

## 🔑 **Authentication Tests**

### **Login as Admin** 📋 Copy-Paste Ready
```json
{
  "username": "nhattan2409cantho@gmail.com",
  "password": "Abc@12345"
}
```
**Expected Response**: `{"access_token": "eyJ...", "token_type": "bearer"}`

### **Login as Resident** 📋 Copy-Paste Ready
```json
{
  "username": "cudan0101@hongloan5c.vn",
  "password": "Password@123"
}
```

### **Test Token** 
- **Method**: POST `/login/test-token`
- **Headers**: `Authorization: Bearer <your_token>`
- **Expected**: Current user info

### **Password Recovery**
- **Method**: POST `/password-recovery/{email}`
- **Path**: `nhattan2409cantho@gmail.com`
- **Expected**: Password reset token message

---

## 👥 **User Management Tests**

### **List All Users** (Admin Only)
- **Method**: GET `/users/`
- **Query Parameters**: 
  - `skip`: `0`
  - `limit`: `100`
  - `building_id`: `1` (optional filter)

### **Create New User** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "username": "testuser@example.com",
  "password": "TestPassword123",
  "role": "resident",
  "household_id": 1,
  "building_id": 1
}
```

### **Get User by ID**
- **Method**: GET `/users/{user_id}`
- **Path Parameter**: `user_id`: `2` (first resident user)

### **Update User** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "username": "updateduser@example.com",
  "role": "resident",
  "building_id": 1
}
```

### **Get Users by Building** (Admin Only)
- **Method**: GET `/users/buildings/{building_id}/users`
- **Path Parameter**: `building_id`: `1`
- **Query**: `skip=0&limit=100`

### **Get Users by Building and Household** (Admin Only)
- **Method**: GET `/users/buildings/{building_id}/households/{household_id}/users`
- **Path Parameters**: 
  - `building_id`: `1`
  - `household_id`: `1`

---

## 🏢 **Building Management Tests**

### **List Buildings** (Admin Only)
- **Method**: GET `/buildings/`
- **Query Parameters**: `skip=0&limit=100&is_active=true`

### **Create New Building** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "name": "Tòa B - Chung cư Hồng Loan",
  "address": "123 Đường ABC, Phường XYZ, Quận 1, TP.HCM",
  "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
  "total_floors": 15,
  "total_units_per_floor": 8,
  "is_active": true
}
```

### **Get Building by ID**
- **Method**: GET `/buildings/{building_id}`
- **Path Parameter**: `building_id`: `1`

### **Update Building** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "name": "Khu Dân Cư Hồng Loan 5C - Updated",
  "description": "Khu dân cư hiện đại với đầy đủ tiện ích và dịch vụ cao cấp"
}
```

### **Update Floor Plan** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "floor_plan_config": {
    "floors": {
      "1": {
        "name": "Tầng 1",
        "units": {
          "101": {
            "type": "apartment",
            "area": 85.5,
            "bedrooms": 2,
            "bathrooms": 2
          },
          "102": {
            "type": "apartment", 
            "area": 75.0,
            "bedrooms": 2,
            "bathrooms": 1
          }
        }
      },
      "2": {
        "name": "Tầng 2",
        "units": {
          "201": {
            "type": "apartment",
            "area": 95.0,
            "bedrooms": 3,
            "bathrooms": 2
          }
        }
      }
    },
    "building_layout": {
      "total_floors": 10,
      "units_per_floor": 20,
      "elevator_count": 2,
      "parking_floors": 2
    }
  }
}
```

### **Get Floor Plan**
- **Method**: GET `/buildings/{building_id}/floor-plan`
- **Path Parameter**: `building_id`: `1`

---

## 🏠 **Household Management Tests**

### **List Households** (Admin Only)
- **Method**: GET `/households/`
- **Query Parameters**: 
  - `skip`: `0`
  - `limit`: `100`
  - `building_id`: `1`
  - `status`: `active`

### **Create New Household** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "code": "HL5C-11-01",
  "building": "Khu Dân Cư Hồng Loan 5C",
  "floor": 11,
  "unit": "01",
  "head_name": "Nguyễn Văn Test",
  "phone": "0909999999",
  "cccd": "079999999999",
  "status": "active",
  "note": "Hộ gia đình mới",
  "building_id": 1
}
```

### **Get Household** (Nested Resource Pattern)
- **Method**: GET `/households/{building_id}/{household_id}`
- **Path Parameters**: 
  - `building_id`: `1`
  - `household_id`: `1`

### **Update Household** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "head_name": "Nguyễn Văn An - Updated",
  "phone": "0901234568",
  "note": "Thông tin đã được cập nhật"
}
```

### **Search Household by Code**
- **Method**: GET `/households/search/code/{code}`
- **Path Parameter**: `code`: `HL5C-01-01`

### **Get My Household Profile** (Resident Only)
- **Method**: GET `/households/me/profile`
- **Note**: Use resident token

---

## 📝 **Feedback System Tests**

### **List Feedback Categories** (Public)
- **Method**: GET `/feedbacks/categories`
- **Expected**: Array of categories with IDs

### **Create Feedback Category** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "name": "Điện nước"
}
```

### **List Feedback Statuses** (Public)
- **Method**: GET `/feedbacks/statuses`
- **Expected**: Array of statuses with IDs

### **Create Feedback Status** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "name": "Tạm dừng"
}
```

### **List Feedbacks** (Admin Only)
- **Method**: GET `/feedbacks/`
- **Query Parameters**: 
  - `skip`: `0`
  - `limit`: `100`
  - `building_id`: `1`
  - `household_id`: `1`
  - `status_id`: `1`
  - `category_id`: `1`

### **Create Feedback** (Resident Only) 📋 Copy-Paste Ready
```json
{
  "title": "Thang máy bị hỏng",
  "content": "Thang máy ở tầng 1 không hoạt động, cần sửa chữa ngay",
  "household_id": 1,
  "building_id": 1,
  "category_id": 1,
  "priority": "high"
}
```

### **Get Feedback by ID**
- **Method**: GET `/feedbacks/{feedback_id}`
- **Path Parameter**: `feedback_id`: `1`

### **Update Feedback** (Admin/Resident) 📋 Copy-Paste Ready
```json
{
  "title": "Thang máy đã được sửa chữa",
  "content": "Thang máy đã hoạt động bình thường",
  "priority": "medium"
}
```

### **Update Feedback Status** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "status_id": 2
}
```

### **Get My Feedback History** (Resident Only)
- **Method**: GET `/feedbacks/me/history`
- **Query**: `skip=0&limit=100`

### **Get Dashboard Stats** (Admin Only)
- **Method**: GET `/feedbacks/admin/dashboard/stats`

### **Get Feedbacks by Building** (Admin Only)
- **Method**: GET `/feedbacks/buildings/{building_id}/feedbacks`
- **Path Parameter**: `building_id`: `1`

### **Get Feedbacks by Building and Household** (Admin Only)
- **Method**: GET `/feedbacks/buildings/{building_id}/households/{household_id}/feedbacks`
- **Path Parameters**: 
  - `building_id`: `1`
  - `household_id`: `1`

---

## 📢 **Notice System Tests**

### **List Notices** (Admin Only)
- **Method**: GET `/notices/admin/`
- **Query**: `skip=0&limit=100`

### **Create Notice** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "title": "Thông báo bảo trì hệ thống",
  "content": "Hệ thống điện sẽ được bảo trì từ 8h-12h ngày mai. Xin cảm ơn!"
}
```

### **Get Notice by ID** (Admin Only)
- **Method**: GET `/notices/admin/{notice_id}`
- **Path Parameter**: `notice_id`: `1`

### **Update Notice** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "title": "Thông báo bảo trì hệ thống - Cập nhật",
  "content": "Hệ thống điện sẽ được bảo trì từ 8h-12h ngày mai. Thời gian có thể thay đổi."
}
```

### **Add Notification Target** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "household_id": 1,
  "building_id": 1
}
```

### **Get Notification Targets** (Admin Only)
- **Method**: GET `/notices/admin/{notice_id}/targets`
- **Path Parameter**: `notice_id`: `1`

### **Broadcast Notice to All** (Admin Only)
- **Method**: POST `/notices/admin/{notice_id}/broadcast`
- **Path Parameter**: `notice_id`: `1`

### **Broadcast Notice to Building** (Admin Only) 📋 Copy-Paste Ready
```json
{
  "title": "Thông báo riêng cho tòa nhà",
  "content": "Thông báo này chỉ dành cho tòa nhà này"
}
```

### **List Notices** (Resident Only)
- **Method**: GET `/notices/`
- **Query**: `skip=0&limit=100`

### **Get Notice** (Resident Only)
- **Method**: GET `/notices/{notice_id}`
- **Path Parameter**: `notice_id`: `1`

### **Mark Notice as Read** (Resident Only)
- **Method**: POST `/notices/{notice_id}/mark-read`
- **Path Parameter**: `notice_id`: `1`

### **Get Notice Statistics** (Admin Only)
- **Method**: GET `/notices/admin/{notice_id}/stats`
- **Path Parameter**: `notice_id`: `1`

### **Get Notices by Building**
- **Method**: GET `/notices/buildings/{building_id}/notices`
- **Path Parameter**: `building_id`: `1`

---

## 🔄 **Testing Workflows**

### **Complete Admin Workflow**
1. **Login** → Get admin token
2. **Create Building** → Use building creation JSON
3. **Create Household** → Use household creation JSON
4. **Create User** → Use user creation JSON
5. **Create Notice** → Use notice creation JSON
6. **Broadcast Notice** → Use broadcast endpoint

### **Complete Resident Workflow**
1. **Login** → Get resident token (use `cudan0101@hongloan5c.vn`)
2. **View Profile** → GET `/households/me/profile`
3. **Create Feedback** → Use feedback creation JSON
4. **View History** → GET `/feedbacks/me/history`
5. **View Notices** → GET `/notices/`
6. **Mark Notice Read** → POST `/notices/{notice_id}/mark-read`

### **Building-Scoped Workflow**
1. **Login as Admin** → Get admin token
2. **Get Users by Building** → GET `/users/buildings/1/users`
3. **Get Feedbacks by Building** → GET `/feedbacks/buildings/1/feedbacks`
4. **Broadcast Notice to Building** → POST `/notices/admin/buildings/1/broadcast`

---

## 🎯 **Common Test Scenarios**

### **Scenario 1: Admin Feedback Management**
1. Login as admin
2. Create feedback category: "Điện nước"
3. List all feedbacks with building_id filter
4. Update feedback status to "Đang xử lý"
5. Get dashboard statistics

### **Scenario 2: Resident Feedback Lifecycle**
1. Login as resident (`cudan0101@hongloan5c.vn`)
2. Create feedback about elevator issue
3. View feedback history
4. Update feedback content
5. Check for admin responses

### **Scenario 3: Building-Specific Notices**
1. Login as admin
2. Create notice for specific building
3. Broadcast to building only
4. Login as resident in that building
5. View notices and mark as read

### **Scenario 4: Multi-Building Management**
1. Login as admin
2. Create second building
3. Create household in new building
4. Create user for new household
5. Filter users by building_id

### **Scenario 5: Nested Resource Testing**
1. Test all `/buildings/{building_id}/...` endpoints
2. Test all `/households/{building_id}/{household_id}/...` endpoints
3. Verify data isolation between buildings

---

## ⚠️ **Troubleshooting**

### **Common Errors**

#### **401 Unauthorized**
- **Cause**: Invalid or expired token
- **Solution**: Re-login and get new token

#### **403 Forbidden**
- **Cause**: Insufficient permissions
- **Solution**: Use admin token for admin-only endpoints

#### **404 Not Found**
- **Cause**: Invalid ID or resource doesn't exist
- **Solution**: Check actual IDs in your database

#### **422 Validation Error**
- **Cause**: Invalid request body
- **Solution**: Check JSON format and required fields

### **How to Refresh Test Data**
```bash
# Run initial data script
python app/initial_data_simple.py
```

### **Swagger Authorization Setup**
1. Click "Authorize" button in Swagger UI
2. Enter: `Bearer <your_access_token>`
3. Click "Authorize"
4. All requests will now include the token

---

## 📊 **Quick Reference Tables**

### **Expected IDs** (Adjust based on your database)
| Resource | Expected ID | Description |
|----------|-------------|-------------|
| **Building** | `1` | Khu Dân Cư Hồng Loan 5C |
| **Admin User** | `1` | nhattan2409cantho@gmail.com |
| **Resident Users** | `2-11` | cudan0101@hongloan5c.vn, etc. |
| **Households** | `1-10` | HL5C-01-01 to HL5C-10-20 |
| **Categories** | `1-3` | Bảo trì, An ninh, Vệ sinh |
| **Statuses** | `1-4` | Đã tiếp nhận, Đang xử lý, etc. |

### **Sample Household Data**
| household_id | Code | Head Name | Phone | Floor | Unit |
|--------------|------|-----------|-------|-------|------|
| `1` | HL5C-01-01 | Nguyễn Văn An | 0901234567 | 1 | 01 |
| `2` | HL5C-02-05 | Trần Thị Bình | 0912345678 | 2 | 05 |
| `3` | HL5C-03-10 | Lê Văn Cường | 0923456789 | 3 | 10 |
| `4` | HL5C-04-15 | Phạm Thị Dung | 0934567890 | 4 | 15 |
| `5` | HL5C-05-02 | Hoàng Văn Em | 0945678901 | 5 | 02 |

### **Feedback Categories & Statuses**
| ID | Category | ID | Status |
|----|----------|----|---------| 
| `1` | Bảo trì - Sửa chữa | `1` | Đã tiếp nhận |
| `2` | An ninh | `2` | Đang xử lý |
| `3` | Vệ sinh | `3` | Đã hoàn thành |
| | | `4` | Đã đóng |

---

## 🚀 **Ready to Test!**

All JSON payloads above are copy-paste ready for Swagger UI. Remember to:
1. ✅ Get your access token first
2. ✅ Set authorization in Swagger
3. ✅ Adjust IDs based on your database
4. ✅ Test both admin and resident workflows

**Happy Testing!** 🎉
