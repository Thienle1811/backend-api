# 🔄 API Update Notice - Resident Endpoints (Breaking Changes)

**Date**: October 21, 2025  
**Affected**: Frontend Desktop & Mobile Applications  
**Severity**: **BREAKING CHANGES** ⚠️

---

## 📋 Overview

We have updated the resident-facing API endpoints to include `building_id` as a path parameter for better multi-building support and data isolation. This change affects several endpoints used by both desktop and mobile applications.

**Key Changes:**
- Notices endpoints now require `building_id` in the path
- Feedback CRUD endpoints now require `building_id` in the path
- Categories and statuses remain **global** (no building_id needed)
- "Me" endpoints remain unchanged

---

## 🚨 Breaking Changes

### **1. Notices Endpoints**

#### **Get Notices List**
- **Old**: `GET /api/v1/notices/`
- **New**: `GET /api/v1/buildings/{building_id}/notices/`
- **Required**: `building_id` (integer) in path
- **Access**: Resident only
- **Validation**: User's building_id must match the path parameter

#### **Get Single Notice**
- **Old**: `GET /api/v1/notices/{notice_id}`
- **New**: `GET /api/v1/buildings/{building_id}/notices/{notice_id}`
- **Required**: 
  - `building_id` (integer) in path
  - `notice_id` (integer) in path
- **Access**: Resident only
- **Validation**: User's building_id must match the path parameter

#### **Mark Notice as Read**
- **Old**: `POST /api/v1/notices/{notice_id}/mark-read`
- **New**: `POST /api/v1/buildings/{building_id}/notices/{notice_id}/mark-read`
- **Required**: 
  - `building_id` (integer) in path
  - `notice_id` (integer) in path
- **Access**: Resident only
- **Validation**: User's building_id must match the path parameter

---

### **2. Feedback CRUD Endpoints**

#### **Create Feedback**
- **Old**: `POST /api/v1/feedbacks/`
- **New**: `POST /api/v1/buildings/{building_id}/feedbacks/`
- **Required**: `building_id` (integer) in path
- **Access**: Resident only
- **Body**: Same as before (household_id, title, content, category_id, priority)
- **Validation**: User's building_id must match the path parameter

#### **Get Single Feedback**
- **Old**: `GET /api/v1/feedbacks/{feedback_id}`
- **New**: `GET /api/v1/buildings/{building_id}/feedbacks/{feedback_id}`
- **Required**: 
  - `building_id` (integer) in path
  - `feedback_id` (integer) in path
- **Access**: Resident (own feedbacks only)
- **Validation**: User's building_id must match the path parameter

#### **Update Feedback**
- **Old**: `PATCH /api/v1/feedbacks/{feedback_id}`
- **New**: `PATCH /api/v1/buildings/{building_id}/feedbacks/{feedback_id}`
- **Required**: 
  - `building_id` (integer) in path
  - `feedback_id` (integer) in path
- **Access**: Resident (own feedbacks only, limited fields)
- **Validation**: User's building_id must match the path parameter

---

## ✅ Unchanged Endpoints

The following endpoints **do NOT require** any changes:

### **Authentication**
- `POST /api/v1/auth/login/access-token`
- `POST /api/v1/auth/login/test-token`
- `POST /api/v1/auth/password-recovery/{username}`
- `POST /api/v1/auth/reset-password/`

### **User Profile**
- `GET /api/v1/users/me`
- `PATCH /api/v1/users/me`
- `PATCH /api/v1/users/me/password`
- `DELETE /api/v1/users/me`

### **Household**
- `GET /api/v1/households/profile` ✓ (changed from /me/profile due to route conflict)

### **Feedback History**
- `GET /api/v1/feedbacks/me/history`

### **Feedback Categories & Statuses** (Global)
- `GET /api/v1/feedbacks/categories` ✓ **No building_id needed**
- `GET /api/v1/feedbacks/statuses` ✓ **No building_id needed**

---

## 💻 Frontend Migration Guide

### **Step 1: Get User's Building ID**

After login, fetch the user profile to get their `building_id`:

```javascript
// After successful login
const userProfile = await fetch('/api/v1/users/me', {
  headers: {
    'Authorization': `Bearer ${accessToken}`
  }
}).then(res => res.json());

// Store building_id for later use
const buildingId = userProfile.building_id;
```

### **Step 2: Update API Calls**

#### **Before:**
```javascript
// Old notices endpoint
const notices = await fetch('/api/v1/notices/?skip=0&limit=20', {
  headers: { 'Authorization': `Bearer ${token}` }
});

// Old feedback endpoint
const feedback = await fetch('/api/v1/feedbacks/', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(feedbackData)
});
```

#### **After:**
```javascript
// New notices endpoint (with building_id)
const notices = await fetch(`/api/v1/buildings/${buildingId}/notices/?skip=0&limit=20`, {
  headers: { 'Authorization': `Bearer ${token}` }
});

// New feedback endpoint (with building_id)
const feedback = await fetch(`/api/v1/buildings/${buildingId}/feedbacks/`, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(feedbackData)
});
```

### **Step 3: Update Error Handling**

Add handling for new building validation errors:

```javascript
try {
  const response = await fetch(`/api/v1/buildings/${buildingId}/notices/`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });

  if (response.status === 403) {
    // User doesn't have access to this building
    console.error('Access denied to building');
    // Show error message to user
  }

  const data = await response.json();
} catch (error) {
  console.error('API Error:', error);
}
```

### **Step 4: Update State Management**

If you're caching data, make sure it's building-scoped:

```javascript
// Before
const cacheKey = `notices`;

// After
const cacheKey = `notices_building_${buildingId}`;
```

---

## 📝 Complete Endpoint Mapping

| Old Endpoint | New Endpoint | Notes |
|-------------|--------------|-------|
| `GET /notices/` | `GET /buildings/{building_id}/notices/` | Building-scoped |
| `GET /notices/{notice_id}` | `GET /buildings/{building_id}/notices/{notice_id}` | Building-scoped |
| `POST /notices/{notice_id}/mark-read` | `POST /buildings/{building_id}/notices/{notice_id}/mark-read` | Building-scoped |
| `POST /feedbacks/` | `POST /buildings/{building_id}/feedbacks/` | Building-scoped |
| `GET /feedbacks/{feedback_id}` | `GET /buildings/{building_id}/feedbacks/{feedback_id}` | Building-scoped |
| `PATCH /feedbacks/{feedback_id}` | `PATCH /buildings/{building_id}/feedbacks/{feedback_id}` | Building-scoped |
| `GET /feedbacks/categories` | `GET /feedbacks/categories` | ✅ **Unchanged (Global)** |
| `GET /feedbacks/statuses` | `GET /feedbacks/statuses` | ✅ **Unchanged (Global)** |
| `GET /feedbacks/me/history` | `GET /feedbacks/me/history` | ✅ **Unchanged** |
| `GET /users/me` | `GET /users/me` | ✅ **Unchanged** |
| `PATCH /users/me` | `PATCH /users/me` | ✅ **Unchanged** |
| `PATCH /users/me/password` | `PATCH /users/me/password` | ✅ **Unchanged** |
| `GET /households/me/profile` | `GET /households/me/profile` | ✅ **Unchanged** |
| All `/auth/*` endpoints | All `/auth/*` endpoints | ✅ **Unchanged** |

---

## 🔒 New Security Validations

### **Building Access Validation**

All building-scoped endpoints now validate that:
1. The user is authenticated
2. The user's `building_id` matches the path parameter `building_id`
3. The user has the appropriate role (Resident)

**Error Responses:**

```json
// 403 Forbidden - Wrong building
{
  "detail": "Không có quyền truy cập thông báo của tòa nhà này"
}

// 403 Forbidden - Wrong building (feedback)
{
  "detail": "Không có quyền tạo phản hồi cho tòa nhà này"
}
```

---

## 🧪 Testing Checklist

### **For Desktop Frontend Developers:**

- [ ] Update all notices API calls to include `building_id`
- [ ] Update all feedback CRUD API calls to include `building_id`
- [ ] Verify categories and statuses calls remain unchanged
- [ ] Test with multiple building IDs to ensure validation works
- [ ] Update error handling for 403 building access errors
- [ ] Update caching strategies to be building-scoped
- [ ] Test pagination with building-scoped endpoints
- [ ] Verify "me" endpoints still work without building_id

### **For Mobile Frontend Developers:**

- [ ] Same as desktop checklist above
- [ ] Update offline caching to be building-scoped
- [ ] Test network error handling with new endpoints
- [ ] Verify deep links still work with new URL structure

---

## 🐛 Common Issues & Solutions

### **Issue 1: 403 Forbidden Error**
**Problem**: Getting 403 when calling building-scoped endpoints  
**Solution**: Ensure the `building_id` in the path matches the user's `building_id` from their profile

### **Issue 2: 404 Not Found**
**Problem**: Endpoint returns 404  
**Solution**: Check that you've updated the URL path to include `/buildings/{building_id}/`

### **Issue 3: Building ID is null/undefined**
**Problem**: User's building_id is not available  
**Solution**: Fetch user profile (`/users/me`) after login to get building_id

### **Issue 4: Old cached data**
**Problem**: Seeing data from wrong building  
**Solution**: Clear cache or update cache keys to be building-specific

---

## 📚 Additional Resources

- [Mobile Backend API Documentation](./MOBILE_BACKEND_API.md) - Complete mobile API reference
- [API Endpoints Documentation](./API_ENDPOINTS.md) - Complete API documentation
- [Authentication Guide](./AUTHENTICATION_GUIDE.md) - Authentication flow

---

## 🆘 Support

If you encounter issues during migration:

1. Check this document for common issues
2. Verify your building_id is correctly passed in the path
3. Check network requests in browser DevTools
4. Verify user has correct building_id in their profile
5. Contact backend team if issues persist

---

## 📅 Timeline

- **Effective Date**: Immediately
- **Deprecation**: Old endpoints are removed
- **Migration Deadline**: Update as soon as possible

---

## ✅ Summary

**What Changed:**
- Notices and feedback CRUD operations now require `building_id` in the path
- Building validation enforced on all building-scoped endpoints

**What Stayed the Same:**
- Authentication endpoints
- User profile endpoints ("me")
- Household profile endpoint
- Feedback history endpoint
- Feedback categories and statuses (global)

**Action Required:**
1. Get user's `building_id` from profile after login
2. Update all affected API calls to include `building_id` in path
3. Update error handling for building validation
4. Test thoroughly with multiple buildings

---

**Questions?** Contact the backend team or refer to the updated API documentation.

**Happy Coding! 🚀**

