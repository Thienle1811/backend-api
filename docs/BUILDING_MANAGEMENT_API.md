# 🏢 Building Management System - API Documentation

## 📋 **Overview**

The Building Management System provides comprehensive multi-building apartment management capabilities with 2D floor plan visualization. This system allows administrators to manage multiple buildings, configure floor plans, and organize households within each building.

## 🚀 **Recent Updates**

### **✅ Multi-Building Support**
- **Database Schema**: Added `building_id` foreign key to households table
- **Building Management**: Full CRUD operations for buildings
- **Household-Building Relationship**: Each household is now linked to a specific building
- **Filtering**: Household queries can be filtered by building ID or building name

### **✅ 2D Floor Plan Configuration**
- **Floor Plan Storage**: JSON-based configuration stored in `floor_plan_config` field
- **Visual Layout**: Support for 2D building layouts with unit positioning
- **Flexible Configuration**: Customizable floor plans per building
- **API Endpoints**: Dedicated endpoints for floor plan management

---

## 🏗️ **Building API Endpoints**

### **Base URL**: `/api/v1/buildings`

### **1. Create Building**
```http
POST /api/v1/buildings/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Tòa A - Chung cư Trung Nguyên",
  "address": "123 Đường ABC, Quận 1, TP.HCM",
  "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
  "total_floors": 20,
  "total_units_per_floor": 4,
  "is_active": true
}
```

**Response:**
```json
{
  "building_id": 1,
  "name": "Tòa A - Chung cư Trung Nguyên",
  "address": "123 Đường ABC, Quận 1, TP.HCM",
  "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
  "total_floors": 20,
  "total_units_per_floor": 4,
  "is_active": true,
  "floor_plan_config": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "total_households": 0
}
```

### **2. List Buildings**
```http
GET /api/v1/buildings/?skip=0&limit=10&is_active=true
Authorization: Bearer <admin_token>
```

**Query Parameters:**
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 100, max: 1000)
- `is_active` (bool): Filter by active status (optional)

**Response:**
```json
{
  "data": [
    {
      "building_id": 1,
      "name": "Tòa A - Chung cư Trung Nguyên",
      "address": "123 Đường ABC, Quận 1, TP.HCM",
      "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
      "total_floors": 20,
      "total_units_per_floor": 4,
      "is_active": true,
      "floor_plan_config": null,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z",
      "total_households": 15
    }
  ],
  "count": 1
}
```

### **3. Get Building by ID**
```http
GET /api/v1/buildings/1
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "building_id": 1,
  "name": "Tòa A - Chung cư Trung Nguyên",
  "address": "123 Đường ABC, Quận 1, TP.HCM",
  "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
  "total_floors": 20,
  "total_units_per_floor": 4,
  "is_active": true,
  "floor_plan_config": {
    "floors": {
      "1": {
        "name": "Tầng 1",
        "units": {
          "101": {
            "type": "apartment",
            "area": 85.5,
            "bedrooms": 2,
            "bathrooms": 1,
            "status": "occupied"
          }
        }
      }
    },
    "building_layout": {
      "width": 100,
      "height": 200,
      "orientation": "north"
    }
  },
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "total_households": 15
}
```

### **4. Update Building**
```http
PATCH /api/v1/buildings/1
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Tòa A - Chung cư Trung Nguyên (Updated)",
  "description": "Tòa nhà cao cấp với đầy đủ tiện ích - Phiên bản mới",
  "is_active": true
}
```

### **5. Delete Building**
```http
DELETE /api/v1/buildings/1
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "message": "Tòa nhà đã được xóa thành công"
}
```

---

## 🗺️ **Floor Plan Management**

### **6. Update Floor Plan Configuration**
```http
PATCH /api/v1/buildings/1/floor-plan
Authorization: Bearer <admin_token>
Content-Type: application/json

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
            "bathrooms": 1,
            "status": "occupied",
            "position": {
              "x": 10,
              "y": 20,
              "width": 15,
              "height": 12
            }
          },
          "102": {
            "type": "apartment",
            "area": 75.0,
            "bedrooms": 1,
            "bathrooms": 1,
            "status": "vacant",
            "position": {
              "x": 30,
              "y": 20,
              "width": 15,
              "height": 12
            }
          }
        }
      },
      "2": {
        "name": "Tầng 2",
        "units": {
          "201": {
            "type": "apartment",
            "area": 90.0,
            "bedrooms": 3,
            "bathrooms": 2,
            "status": "occupied",
            "position": {
              "x": 10,
              "y": 40,
              "width": 15,
              "height": 12
            }
          }
        }
      }
    },
    "building_layout": {
      "width": 100,
      "height": 200,
      "orientation": "north",
      "common_areas": [
        {
          "name": "Lobby",
          "type": "common",
          "position": {
            "x": 0,
            "y": 0,
            "width": 100,
            "height": 20
          }
        },
        {
          "name": "Elevator",
          "type": "elevator",
          "position": {
            "x": 50,
            "y": 0,
            "width": 10,
            "height": 200
          }
        }
      ]
    }
  }
}
```

### **7. Get Floor Plan Configuration**
```http
GET /api/v1/buildings/1/floor-plan
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "building_id": 1,
  "building_name": "Tòa A - Chung cư Trung Nguyên",
  "floor_plan_config": {
    "floors": {
      "1": {
        "name": "Tầng 1",
        "units": {
          "101": {
            "type": "apartment",
            "area": 85.5,
            "bedrooms": 2,
            "bathrooms": 1,
            "status": "occupied",
            "position": {
              "x": 10,
              "y": 20,
              "width": 15,
              "height": 12
            }
          }
        }
      }
    },
    "building_layout": {
      "width": 100,
      "height": 200,
      "orientation": "north",
      "common_areas": [
        {
          "name": "Lobby",
          "type": "common",
          "position": {
            "x": 0,
            "y": 0,
            "width": 100,
            "height": 20
          }
        }
      ]
    }
  }
}
```

---

## 🏠 **Updated Household Management**

### **Household Creation with Building**
```http
POST /api/v1/households/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "code": "A-01-01",
  "building": "A",
  "floor": 1,
  "unit": "01",
  "head_name": "Nguyễn Văn A",
  "phone": "0123456789",
  "cccd": "123456789012",
  "status": "active",
  "note": "Hộ gia đình mới",
  "building_id": 1
}
```

### **Household Filtering by Building**
```http
GET /api/v1/households/?building_id=1&skip=0&limit=10
Authorization: Bearer <admin_token>
```

**Query Parameters:**
- `building_id` (int): Filter by building ID
- `building` (string): Filter by building name/letter
- `status` (string): Filter by household status
- `skip` (int): Pagination offset
- `limit` (int): Pagination limit

---

## 📊 **Data Models**

### **Building Model**
```typescript
interface Building {
  building_id: number;
  name: string;
  address: string;
  description?: string;
  total_floors: number;
  total_units_per_floor: number;
  is_active: boolean;
  floor_plan_config?: FloorPlanConfig;
  created_at: string;
  updated_at: string;
  total_households: number;
}
```

### **Floor Plan Configuration**
```typescript
interface FloorPlanConfig {
  floors: {
    [floorNumber: string]: {
      name: string;
      units: {
        [unitCode: string]: {
          type: "apartment" | "office" | "commercial";
          area: number;
          bedrooms?: number;
          bathrooms?: number;
          status: "occupied" | "vacant" | "maintenance";
          position: {
            x: number;
            y: number;
            width: number;
            height: number;
          };
        };
      };
    };
  };
  building_layout: {
    width: number;
    height: number;
    orientation: "north" | "south" | "east" | "west";
    common_areas?: Array<{
      name: string;
      type: "common" | "elevator" | "stair" | "parking";
      position: {
        x: number;
        y: number;
        width: number;
        height: number;
      };
    }>;
  };
}
```

### **Updated Household Model**
```typescript
interface Household {
  household_id: number;
  code: string;
  building: string;
  floor: number;
  unit: string;
  head_name: string;
  phone: string;
  cccd?: string;
  status: "active" | "vacant";
  note?: string;
  building_id: number; // ✅ NEW: Foreign key to buildings
  building_name?: string; // ✅ NEW: Building name for display
  created_at: string;
  updated_at: string;
}
```

---

## 🔧 **Error Handling**

### **Common Error Responses**

#### **Building Not Found**
```json
{
  "detail": "Không tìm thấy tòa nhà"
}
```

#### **Invalid Floor Plan Configuration**
```json
{
  "detail": "Cấu hình floor plan không hợp lệ"
}
```

#### **Building Creation Failed**
```json
{
  "detail": "Không thể tạo tòa nhà: [error details]"
}
```

---

## 🚀 **Usage Examples**

### **Complete Building Setup Workflow**

```bash
# 1. Create Building
curl -X POST "http://localhost:8000/api/v1/buildings/" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Tòa A - Chung cư Trung Nguyên",
    "address": "123 Đường ABC, Quận 1, TP.HCM",
    "description": "Tòa nhà cao cấp với đầy đủ tiện ích",
    "total_floors": 20,
    "total_units_per_floor": 4,
    "is_active": true
  }'

# 2. Configure Floor Plan
curl -X PATCH "http://localhost:8000/api/v1/buildings/1/floor-plan" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "floor_plan_config": {
      "floors": {
        "1": {
          "name": "Tầng 1",
          "units": {
            "101": {
              "type": "apartment",
              "area": 85.5,
              "bedrooms": 2,
              "bathrooms": 1,
              "status": "vacant",
              "position": {"x": 10, "y": 20, "width": 15, "height": 12}
            }
          }
        }
      },
      "building_layout": {
        "width": 100,
        "height": 200,
        "orientation": "north"
      }
    }
  }'

# 3. Create Household in Building
curl -X POST "http://localhost:8000/api/v1/households/" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "A-01-01",
    "building": "A",
    "floor": 1,
    "unit": "01",
    "head_name": "Nguyễn Văn A",
    "phone": "0123456789",
    "building_id": 1
  }'

# 4. Get Building with Floor Plan
curl -X GET "http://localhost:8000/api/v1/buildings/1/floor-plan" \
  -H "Authorization: Bearer <admin_token>"
```

---

## 🔒 **Security & Access Control**

### **Authentication Requirements**
- **All Building Endpoints**: Admin role required
- **Floor Plan Management**: Admin role required
- **Household Management**: Admin role required (with building filtering)

### **Authorization Header**
```http
Authorization: Bearer <jwt_token>
```

---

## 📈 **Performance Considerations**

### **Database Optimization**
- **Indexes**: `building_id` foreign key is indexed
- **Pagination**: All list endpoints support pagination
- **Filtering**: Efficient filtering by building and status

### **Floor Plan Storage**
- **JSON Storage**: Floor plan configurations stored as JSON strings
- **Size Limit**: Maximum 10,000 characters per floor plan
- **Validation**: Server-side validation of floor plan structure

---

## 🎯 **Next Steps**

1. **Frontend Integration**: Implement 2D floor plan visualization
2. **Real-time Updates**: WebSocket support for live floor plan changes
3. **Export Features**: PDF/Image export of floor plans
4. **Mobile Support**: Touch-friendly floor plan interaction
5. **Analytics**: Building occupancy statistics and reports

---

## 📚 **Related Documentation**

- [Authentication Guide](./AUTHENTICATION_GUIDE.md)
- [API Endpoints](./API_ENDPOINTS.md)
- [Database Design](./README_DATABASE_DESIGN.md)
- [Frontend Integration Guide](./BUILDING_FRONTEND_GUIDE.md)

---

**The Building Management System now supports multi-building apartment management with comprehensive 2D floor plan visualization! 🏢✨**
