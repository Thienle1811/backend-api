# 🚀 Deployment Guide - Feedback API Updates

## Current Issue
The database schema is missing the `description` and timestamp columns that were added to the models. This causes the application to fail on startup.

## Solution Steps

### Step 1: Deploy with Temporary Fix (Immediate)
The current code has been modified to work without the missing columns:
- ✅ Description fields are temporarily commented out
- ✅ Timestamp fields are temporarily commented out
- ✅ Initial data script only creates records with `name` field

**This should allow your application to start successfully.**

### Step 2: Apply Database Migrations
Once the application is running, apply the migrations to add the missing columns:

```bash
# Run migrations
python -m alembic upgrade head
```

### Step 3: Restore Full Functionality
After migrations are applied, restore the full functionality:

```bash
# Restore description and timestamp fields
python restore_full_functionality_after_migration.py

# Add Vietnamese descriptions to existing records
python update_descriptions_after_migration.py
```

## Migration Files Created

1. **f4a5b6c7d8e9_add_description_and_timestamps_to_feedback_category.py**
   - Adds `description` column to `feedback_category`
   - Adds `created_at` and `updated_at` columns to `feedback_category`

2. **g5b6c7d8e9f0_add_description_to_feedback_status.py**
   - Adds `description` column to `feedback_status`

## New API Endpoints Available

### 1. Update Feedback Status
```
PATCH /api/v1/feedbacks/{feedback_id}/status
```
**Payload:**
```json
{
  "status_id": 2
}
```

### 2. Update Feedback Category
```
PATCH /api/v1/feedbacks/categories/{category_id}
```
**Payload:**
```json
{
  "name": "Bảo trì chung",
  "description": "Yêu cầu bảo trì và sửa chữa chung"
}
```

## Vietnamese Category Names
- "Bảo trì" - General maintenance
- "Hệ thống nước" - Plumbing system
- "Hệ thống điện" - Electrical system
- "An ninh" - Security
- "Vệ sinh" - Cleaning
- "Tiếng ồn" - Noise complaints
- "Khác" - Other

## Vietnamese Status Descriptions
- Open: "Phản hồi mới được gửi"
- In Progress: "Phản hồi đang được xử lý"
- Pending Review: "Chờ quản trị viên xem xét"
- Resolved: "Phản hồi đã được giải quyết"
- Closed: "Phản hồi đã đóng"

## Verification
After completing all steps, verify:
1. ✅ Application starts without errors
2. ✅ Categories are created with Vietnamese names
3. ✅ PATCH endpoints work for status and category updates
4. ✅ Dashboard shows statistics by category and status
5. ✅ Descriptions are in Vietnamese

## Rollback (If Needed)
If you need to rollback:
1. Revert the model changes
2. Drop the added columns from database
3. Restart the application

## Support
If you encounter issues, check:
1. Database connection is working
2. Migrations ran successfully
3. All scripts executed without errors
4. Application logs for any remaining issues

