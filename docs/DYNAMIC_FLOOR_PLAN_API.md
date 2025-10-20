# 🏢 Dynamic Floor Plan API Documentation

## 📋 **Overview**

The Dynamic Floor Plan API provides a new endpoint that automatically generates floor plan data by combining building structure information with household data. This eliminates the need for manual floor plan configuration and ensures accurate representation of building occupancy.

## 🎯 **Purpose and Benefits**

### **Why Use Dynamic Floor Plan API?**
- **Automatic Generation**: No need to manually configure floor plans
- **Real-time Accuracy**: Always reflects current household occupancy
- **Consistent Layout**: Uses standardized 2x2 grid layout algorithm
- **Complete Data**: Includes both building structure and household information
- **Fallback Support**: Can be used alongside existing manual floor plans

### **When to Use**
- **New Buildings**: Buildings without pre-configured floor plans
- **Dynamic Updates**: When household data changes frequently
- **Consistent Layout**: When you want standardized unit positioning
- **Development/Testing**: For rapid prototyping and testing

## 🔧 **API Endpoint Specification**

### **Endpoint**
```http
GET /api/v1/buildings/{building_id}/floor-plan-dynamic
```

### **Authentication**
- **Required**: Yes (Bearer Token)
- **Access Level**: Admin only
- **Header**: `Authorization: Bearer {access_token}`

### **Path Parameters**
- `building_id` (integer, required): ID of the building

### **Response Format**
```json
{
  "building_id": 1,
  "building_name": "Khu Dân Cư Hồng Loan 5C",
  "total_floors": 5,
  "total_units_per_floor": 4,
  "floors": {
    "1": {
      "floor_number": 1,
      "floor_name": "Tầng 1",
      "units": [
        {
          "unit_id": "101",
          "unit_name": "Căn hộ 101",
          "unit_type": "apartment",
          "position": {
            "x": 20,
            "y": 20,
            "width": 80,
            "height": 60
          },
          "household": {
            "household_id": 1,
            "code": "HL5C-01-01",
            "head_name": "Nguyễn Văn An",
            "status": "active",
            "phone": "0901234567"
          },
          "status": "occupied"
        },
        {
          "unit_id": "102",
          "unit_name": "Căn hộ 102",
          "unit_type": "apartment",
          "position": {
            "x": 120,
            "y": 20,
            "width": 80,
            "height": 60
          },
          "household": null,
          "status": "vacant"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 220,
    "canvas_height": 180,
    "grid_size": 10
  }
}
```

## 📊 **Data Structure Details**

### **Building Information**
- `building_id`: Unique identifier for the building
- `building_name`: Display name of the building
- `total_floors`: Number of floors in the building
- `total_units_per_floor`: Number of units per floor

### **Floor Data**
- `floor_number`: Numeric floor identifier (1, 2, 3, etc.)
- `floor_name`: Display name (e.g., "Tầng 1", "Tầng 2")
- `units`: Array of unit objects for this floor

### **Unit Data**
- `unit_id`: Unique unit identifier (e.g., "101", "102")
- `unit_name`: Display name (e.g., "Căn hộ 101")
- `unit_type`: Type of unit (always "apartment" for now)
- `position`: Pixel coordinates and dimensions
- `household`: Household data if occupied, null if vacant
- `status`: "occupied" or "vacant"

### **Position Data**
- `x`: Left edge X coordinate in pixels
- `y`: Top edge Y coordinate in pixels
- `width`: Unit width in pixels
- `height`: Unit height in pixels

### **Household Data** (when occupied)
- `household_id`: Unique household identifier
- `code`: Household code (e.g., "HL5C-01-01")
- `head_name`: Name of household head
- `status`: Household status ("active", "inactive", etc.)
- `phone`: Contact phone number

### **Building Layout**
- `canvas_width`: Total canvas width in pixels
- `canvas_height`: Total canvas height in pixels
- `grid_size`: Grid size for alignment (always 10)

## 🎨 **Grid Layout Algorithm**

### **Layout Parameters**
- **Grid**: 2 columns × 2 rows (for 4 units per floor)
- **Unit Size**: 80px width × 60px height
- **Padding**: 20px between units
- **Canvas**: Calculated based on unit count

### **Position Calculation**
```javascript
// Grid layout algorithm
const cols = 2;
const unitWidth = 80;
const unitHeight = 60;
const padding = 20;

function calculatePosition(unitIndex) {
  const col = (unitIndex - 1) % cols;
  const row = Math.floor((unitIndex - 1) / cols);
  
  return {
    x: padding + col * (unitWidth + padding),
    y: padding + row * (unitHeight + padding),
    width: unitWidth,
    height: unitHeight
  };
}
```

### **Canvas Dimensions**
```javascript
// Canvas size calculation
const canvasWidth = padding + cols * (unitWidth + padding);
const canvasHeight = padding + Math.ceil(totalUnitsPerFloor / cols) * (unitHeight + padding);
```

## 🔗 **Frontend Integration**

### **API Service Method**
```typescript
class ApiService {
  async getDynamicFloorPlan(buildingId: number) {
    const response = await fetch(`/api/v1/buildings/${buildingId}/floor-plan-dynamic`, {
      headers: {
        'Authorization': `Bearer ${this.getToken()}`,
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) {
      throw new Error(`Failed to fetch dynamic floor plan: ${response.status}`);
    }
    
    return response.json();
  }
}
```

### **React Component Example**
```tsx
import React, { useState, useEffect } from 'react';

interface FloorPlanData {
  building_id: number;
  building_name: string;
  total_floors: number;
  total_units_per_floor: number;
  floors: Record<string, FloorData>;
  building_layout: {
    canvas_width: number;
    canvas_height: number;
    grid_size: number;
  };
}

const DynamicFloorPlan: React.FC<{ buildingId: number }> = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState<FloorPlanData | null>(null);
  const [currentFloor, setCurrentFloor] = useState<string>('1');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadFloorPlan = async () => {
      try {
        setLoading(true);
        const data = await apiService.getDynamicFloorPlan(buildingId);
        setFloorPlanData(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load floor plan');
      } finally {
        setLoading(false);
      }
    };

    loadFloorPlan();
  }, [buildingId]);

  if (loading) return <div>Loading floor plan...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!floorPlanData) return <div>No floor plan data available</div>;

  const currentFloorData = floorPlanData.floors[currentFloor];

  return (
    <div className="dynamic-floor-plan">
      <div className="floor-selector">
        {Object.keys(floorPlanData.floors).map(floorNum => (
          <button
            key={floorNum}
            onClick={() => setCurrentFloor(floorNum)}
            className={currentFloor === floorNum ? 'active' : ''}
          >
            {floorPlanData.floors[floorNum].floor_name}
          </button>
        ))}
      </div>
      
      <div 
        className="floor-canvas"
        style={{
          width: floorPlanData.building_layout.canvas_width,
          height: floorPlanData.building_layout.canvas_height,
          position: 'relative',
          border: '1px solid #ccc',
          backgroundColor: '#f9f9f9'
        }}
      >
        {currentFloorData.units.map(unit => (
          <div
            key={unit.unit_id}
            className={`unit ${unit.status}`}
            style={{
              position: 'absolute',
              left: unit.position.x,
              top: unit.position.y,
              width: unit.position.width,
              height: unit.position.height,
              border: '2px solid #333',
              backgroundColor: unit.status === 'occupied' ? '#ffcccc' : '#ccffcc',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '12px',
              fontWeight: 'bold',
              cursor: 'pointer'
            }}
            onClick={() => handleUnitClick(unit)}
          >
            {unit.unit_name}
          </div>
        ))}
      </div>
    </div>
  );
};
```

### **Vue.js Component Example**
```vue
<template>
  <div class="dynamic-floor-plan">
    <div class="floor-selector">
      <button
        v-for="(floor, floorNum) in floorPlanData.floors"
        :key="floorNum"
        @click="currentFloor = floorNum"
        :class="{ active: currentFloor === floorNum }"
      >
        {{ floor.floor_name }}
      </button>
    </div>
    
    <div 
      class="floor-canvas"
      :style="canvasStyle"
    >
      <div
        v-for="unit in currentFloorData.units"
        :key="unit.unit_id"
        :class="['unit', unit.status]"
        :style="getUnitStyle(unit)"
        @click="handleUnitClick(unit)"
      >
        {{ unit.unit_name }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';

const props = defineProps<{
  buildingId: number;
}>();

const floorPlanData = ref(null);
const currentFloor = ref('1');
const loading = ref(true);
const error = ref(null);

const currentFloorData = computed(() => 
  floorPlanData.value?.floors[currentFloor.value] || null
);

const canvasStyle = computed(() => ({
  width: `${floorPlanData.value?.building_layout.canvas_width}px`,
  height: `${floorPlanData.value?.building_layout.canvas_height}px`,
  position: 'relative',
  border: '1px solid #ccc',
  backgroundColor: '#f9f9f9'
}));

const getUnitStyle = (unit) => ({
  position: 'absolute',
  left: `${unit.position.x}px`,
  top: `${unit.position.y}px`,
  width: `${unit.position.width}px`,
  height: `${unit.position.height}px`,
  border: '2px solid #333',
  backgroundColor: unit.status === 'occupied' ? '#ffcccc' : '#ccffcc',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  fontSize: '12px',
  fontWeight: 'bold',
  cursor: 'pointer'
});

const loadFloorPlan = async () => {
  try {
    loading.value = true;
    const data = await apiService.getDynamicFloorPlan(props.buildingId);
    floorPlanData.value = data;
    error.value = null;
  } catch (err) {
    error.value = err.message || 'Failed to load floor plan';
  } finally {
    loading.value = false;
  }
};

const handleUnitClick = (unit) => {
  console.log('Unit clicked:', unit);
  // Handle unit click logic
};

onMounted(() => {
  loadFloorPlan();
});
</script>
```

## 🔄 **Fallback Strategy**

### **Implementation Pattern**
```typescript
const loadFloorPlan = async () => {
  try {
    // Try dynamic endpoint first
    const dynamicData = await apiService.getDynamicFloorPlan(buildingId);
    setFloorPlanData(dynamicData);
  } catch (error) {
    console.log('Dynamic floor plan not available, using fallback');
    
    // Fallback to auto-generation
    const fallbackData = generateFloorPlanFromData();
    setFloorPlanData(fallbackData);
  }
};

const generateFloorPlanFromData = () => {
  // Auto-generate floor plan using building data
  // This is your existing implementation
  return {
    floors: generateFloorsFromBuildingData(),
    building_layout: calculateLayoutDimensions()
  };
};
```

### **When to Use Fallback**
- **API Unavailable**: When the dynamic endpoint returns an error
- **No Household Data**: When building has no households yet
- **Development Mode**: During development when data is incomplete
- **Performance**: When you need faster loading for simple layouts

## ⚡ **Performance Considerations**

### **Caching Strategy**
```typescript
class FloorPlanCache {
  private cache = new Map();
  private cacheTimeout = 5 * 60 * 1000; // 5 minutes

  async getDynamicFloorPlan(buildingId: number) {
    const cached = this.cache.get(buildingId);
    if (cached && Date.now() - cached.timestamp < this.cacheTimeout) {
      return cached.data;
    }

    const data = await apiService.getDynamicFloorPlan(buildingId);
    this.cache.set(buildingId, {
      data,
      timestamp: Date.now()
    });

    return data;
  }

  invalidate(buildingId: number) {
    this.cache.delete(buildingId);
  }
}
```

### **Optimization Tips**
- **Cache Results**: Cache floor plan data for 5-10 minutes
- **Lazy Loading**: Load floor data only when floor is selected
- **Debounce Updates**: Debounce rapid building changes
- **Background Refresh**: Refresh data in background when possible

## 🚨 **Error Handling**

### **Common Error Scenarios**
```typescript
try {
  const data = await apiService.getDynamicFloorPlan(buildingId);
} catch (error) {
  switch (error.status) {
    case 401:
      // Authentication required
      redirectToLogin();
      break;
    case 403:
      // Insufficient permissions
      showError('Bạn không có quyền truy cập sơ đồ tầng');
      break;
    case 404:
      // Building not found
      showError('Không tìm thấy tòa nhà');
      break;
    case 500:
      // Server error
      showError('Lỗi hệ thống, vui lòng thử lại sau');
      break;
    default:
      showError('Có lỗi xảy ra khi tải sơ đồ tầng');
  }
}
```

### **Graceful Degradation**
```typescript
const FloorPlanComponent = ({ buildingId }) => {
  const [floorPlanData, setFloorPlanData] = useState(null);
  const [useFallback, setUseFallback] = useState(false);

  useEffect(() => {
    const loadData = async () => {
      try {
        const data = await apiService.getDynamicFloorPlan(buildingId);
        setFloorPlanData(data);
        setUseFallback(false);
      } catch (error) {
        console.warn('Using fallback floor plan generation');
        const fallbackData = generateFallbackFloorPlan();
        setFloorPlanData(fallbackData);
        setUseFallback(true);
      }
    };

    loadData();
  }, [buildingId]);

  return (
    <div>
      {useFallback && (
        <div className="warning-banner">
          ⚠️ Đang sử dụng sơ đồ tầng tự động
        </div>
      )}
      {/* Floor plan rendering */}
    </div>
  );
};
```

## 📱 **Mobile Responsive Design**

### **Responsive Canvas**
```css
.floor-canvas {
  width: 100%;
  max-width: 800px;
  height: auto;
  aspect-ratio: 4/3;
}

@media (max-width: 768px) {
  .unit {
    font-size: 10px;
  }
  
  .floor-selector button {
    padding: 8px 12px;
    font-size: 14px;
  }
}
```

### **Touch Interactions**
```typescript
const handleUnitTouch = (unit, event) => {
  event.preventDefault();
  
  // Show unit details on touch
  showUnitModal(unit);
};

const handleCanvasTouch = (event) => {
  // Handle pan/zoom on mobile
  if (event.touches.length === 2) {
    handlePinchZoom(event);
  }
};
```

## 🔧 **Migration Guide**

### **From Manual Floor Plans**
```typescript
// Old approach
const loadFloorPlan = async () => {
  const data = await apiService.getFloorPlan(buildingId);
  if (data.floor_plan_config) {
    setFloorPlanData(data.floor_plan_config);
  } else {
    // Generate fallback
    generateFallbackFloorPlan();
  }
};

// New approach
const loadFloorPlan = async () => {
  try {
    // Try dynamic first
    const dynamicData = await apiService.getDynamicFloorPlan(buildingId);
    setFloorPlanData(dynamicData);
  } catch (error) {
    // Fallback to manual or auto-generation
    const manualData = await apiService.getFloorPlan(buildingId);
    if (manualData.floor_plan_config) {
      setFloorPlanData(manualData.floor_plan_config);
    } else {
      generateFallbackFloorPlan();
    }
  }
};
```

### **Updating Existing Components**
1. **Add Dynamic API Call**: Include dynamic endpoint in your API service
2. **Update Data Structure**: Handle the new response format
3. **Implement Fallback**: Keep existing logic as fallback
4. **Test Both Paths**: Ensure both dynamic and fallback work correctly

## 📊 **Testing Examples**

### **Test Data**
```json
{
  "building_id": 1,
  "building_name": "Khu Dân Cư Hồng Loan 5C",
  "total_floors": 3,
  "total_units_per_floor": 4,
  "floors": {
    "1": {
      "floor_number": 1,
      "floor_name": "Tầng 1",
      "units": [
        {
          "unit_id": "101",
          "unit_name": "Căn hộ 101",
          "unit_type": "apartment",
          "position": { "x": 20, "y": 20, "width": 80, "height": 60 },
          "household": {
            "household_id": 1,
            "code": "HL5C-01-01",
            "head_name": "Nguyễn Văn An",
            "status": "active",
            "phone": "0901234567"
          },
          "status": "occupied"
        },
        {
          "unit_id": "102",
          "unit_name": "Căn hộ 102",
          "unit_type": "apartment",
          "position": { "x": 120, "y": 20, "width": 80, "height": 60 },
          "household": null,
          "status": "vacant"
        }
      ]
    }
  },
  "building_layout": {
    "canvas_width": 220,
    "canvas_height": 180,
    "grid_size": 10
  }
}
```

### **Unit Test Example**
```typescript
describe('Dynamic Floor Plan API', () => {
  it('should generate correct unit positions', () => {
    const mockBuilding = {
      total_floors: 2,
      total_units_per_floor: 4
    };
    
    const mockHouseholds = [
      { floor: 1, unit: '01', code: 'HL5C-01-01' },
      { floor: 1, unit: '02', code: 'HL5C-01-02' }
    ];
    
    const result = generateFloorPlanData(mockBuilding, mockHouseholds);
    
    expect(result.floors['1'].units[0].position).toEqual({
      x: 20, y: 20, width: 80, height: 60
    });
    
    expect(result.floors['1'].units[1].position).toEqual({
      x: 120, y: 20, width: 80, height: 60
    });
  });
});
```

## 🎯 **Best Practices**

### **API Usage**
1. **Always Use Fallback**: Implement fallback for reliability
2. **Cache Results**: Cache floor plan data appropriately
3. **Handle Errors**: Implement comprehensive error handling
4. **Validate Data**: Validate response data before rendering

### **Frontend Implementation**
1. **Progressive Enhancement**: Start with basic functionality
2. **Responsive Design**: Ensure mobile compatibility
3. **Performance**: Optimize for large buildings
4. **Accessibility**: Include proper ARIA labels

### **Data Management**
1. **Real-time Updates**: Refresh data when household changes
2. **State Management**: Use proper state management for complex apps
3. **Memory Management**: Clean up unused data and listeners

## 📚 **Related Documentation**

- [Building Management API](./BUILDING_MANAGEMENT_API.md)
- [Floor Plan 2D Design](./FLOOR_PLAN_2D_DESIGN.md)
- [API Endpoints](./API_ENDPOINTS.md)
- [API Test Guide](./API_TEST.md)

---

**This dynamic floor plan API provides a powerful, automated solution for generating accurate floor plan visualizations! 🏢✨**
