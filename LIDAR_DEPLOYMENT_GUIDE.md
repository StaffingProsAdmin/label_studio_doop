# LiDAR Feature Deployment Guide
## Supplemental Guide for LiDAR Functionality

This guide provides additional deployment steps for the LiDAR point cloud processing and visualization features added to Label Studio.

---

## OVERVIEW

The LiDAR implementation adds:
- **Multi-format LiDAR support** (PCD, PLY, KITTI BIN, LAS/LAZ)
- **Point cloud processing** (downsampling, ground removal, coloring)
- **Object detection** (DBSCAN clustering)
- **3D viewer** with multiple view modes
- **LiDAR annotation tools** with object classes and attributes

---

## PREREQUISITES (ADDITIONAL)

### Python Packages

Install additional packages for LiDAR processing:

```bash
cd label_studio
poetry add open3d numpy matplotlib
poetry add laspy  # Optional, for LAS/LAZ format support
```

### JavaScript Packages

Install Three.js for 3D visualization:

```bash
cd web
yarn add three
```

---

## BACKEND SETUP

### 1. Create LiDAR Module

Create `label_studio/lidar/__init__.py`:

```python
"""
LiDAR Module
Advanced LiDAR point cloud processing and analysis
"""

default_app_config = 'label_studio.lidar.apps.LiDARConfig'
```

### 2. Create App Configuration

Create `label_studio/lidar/apps.py`:

```python
from django.apps import AppConfig

class LiDARConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'label_studio.lidar'
    verbose_name = 'LiDAR'
```

### 3. Register in Django Settings

Add to `label_studio/core/settings/base.py`:

```python
INSTALLED_APPS = [
    # ... existing apps ...
    'label_studio.lidar',
]
```

### 4. Register URL Patterns

Add to `label_studio/core/urls.py`:

```python
from django.urls import path, include

urlpatterns = [
    # ... existing URLs ...
    path('api/lidar/', include('label_studio.lidar.urls')),
]
```

### 5. Apply Database Migrations

```bash
cd label_studio
python manage.py makemigrations lidar
python manage.py migrate
```

Note: LiDAR module may not require database migrations if no models are defined.

---

## FRONTEND SETUP

### 1. Verify API Service

Ensure `web/apps/labelstudio/src/services/lidarAPI.js` exists.

### 2. Verify LiDAR Viewer Component

Ensure `web/apps/labelstudio/src/pages/LiDAR/LiDARViewer.jsx` exists.

### 3. Build Frontend

```bash
cd web
yarn build
```

---

## TESTING LiDAR FEATURES

### 1. Test File Reading

Create a test script to verify LiDAR format readers:

```python
from label_studio.lidar.utils import LiDARFormatReader

# Test PCD
pcd = LiDARFormatReader.read_pcd('/path/to/test.pcd')
print(f"PCD: {len(pcd.points)} points")

# Test PLY
ply = LiDARFormatReader.read_ply('/path/to/test.ply')
print(f"PLY: {len(ply.points)} points")

# Test KITTI
kitti = LiDARFormatReader.read_bin_kitti('/path/to/test.bin')
print(f"KITTI: {len(kitti.points)} points")
```

### 2. Test Processing

Test point cloud processing operations:

```python
from label_studio.lidar.utils import LiDARProcessor

# Test downsampling
downsampled = LiDARProcessor.downsample_point_cloud(pcd, voxel_size=0.1)

# Test ground removal
no_ground = LiDARProcessor.remove_ground_points(pcd)

# Test coloring
colored = LiDARProcessor.color_by_height(pcd, colormap='jet')

# Test object detection
bboxes = LiDARProcessor.get_bounding_boxes_3d(pcd, eps=0.5, min_points=10)
print(f"Detected {len(bboxes)} objects")
```

### 3. Test API Endpoints

Test API endpoints with curl:

```bash
# Get object classes
curl -H "Authorization: Token YOUR_TOKEN" \
  http://localhost:8000/api/lidar/object_classes/

# Process point cloud
curl -X POST \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/path/to/lidar.pcd", "operations": {"downsample": true, "voxel_size": 0.1}}' \
  http://localhost:8000/api/lidar/process/

# Detect objects
curl -H "Authorization: Token YOUR_TOKEN" \
  "http://localhost:8000/api/lidar/detect_objects/?file_path=/path/to/lidar.pcd&eps=0.5&min_points=10"
```

### 4. Test Frontend Viewer

Navigate to LiDAR viewer in browser:

```
http://localhost:3000/lidar?file=/path/to/test.pcd
```

Verify:
- Point cloud loads and displays
- View modes work (3D, BEV, Front, Side)
- Controls respond (point size, opacity, colormap)
- Ground point visibility toggle works
- Object detection generates bounding boxes
- Object classification works

---

## COMMON ISSUES

### Issue: "ModuleNotFoundError: No module named 'open3d'"

**Solution:**
```bash
cd label_studio
poetry add open3d
```

### Issue: "LAS/LAZ format not supported"

**Solution:**
```bash
cd label_studio
poetry add laspy
```

### Issue: Three.js not found in frontend

**Solution:**
```bash
cd web
yarn add three
```

### Issue: Performance issues with large point clouds

**Solution:**
- Increase voxel downsampling size in viewer controls
- Process point cloud with downsampling before loading
- Use smaller test files for development

### Issue: Object detection returns too many/few objects

**Solution:**
- Adjust `eps` parameter in detect_objects() call
- Adjust `min_points` parameter
- Tune parameters based on your data

### Issue: Colormap not applying

**Solution:**
- Verify point cloud has intensity or height data
- Check browser console for errors
- Ensure colormap name is valid (jet, viridis, plasma, rainbow, gray)

---

## INTEGRATION WITH WORKFLOW

To integrate LiDAR annotations with the workflow system:

### 1. Add LiDAR Data to Tasks

When creating tasks with LiDAR data, include file paths:

```python
from label_studio.tasks.models import Task

task = Task.objects.create(
    project=project,
    data={
        'lidar_file': '/path/to/scene.pcd',
        'camera_images': ['/path/to/front.jpg', '/path/to/left.jpg'],
        'calibration': {...}
    }
)
```

### 2. Store LiDAR Annotations

Store LiDAR annotations in task results:

```python
from label_studio.tasks.models import Annotation

annotation = Annotation.objects.create(
    task=task,
    result=[{
        'type': 'lidar_bbox_3d',
        'value': {
            'center': [10.5, 2.3, 0.5],
            'size': [4.0, 2.0, 1.5],
            'rotation': 0.0,
            'class': 'Vehicle',
            'attributes': {
                'occluded': 'no',
                'truncated': 'no',
                'moving': 'yes'
            }
        }
    }]
)
```

### 3. Validate Annotations Before Saving

```python
from label_studio.lidar.utils import LiDARAttributes

# Validate object class
if bbox_class not in LiDARAttributes.get_object_classes():
    raise ValueError(f"Invalid object class: {bbox_class}")

# Validate attributes
if not LiDARAttributes.validate_attributes(attributes):
    raise ValueError("Invalid attribute values")
```

---

## PERFORMANCE OPTIMIZATION

### 1. Point Cloud Downsampling

Always downsample large point clouds before rendering:

```python
from label_studio.lidar.utils import LiDARProcessor

# Downsample to ~50K points for good performance
downsampled = LiDARProcessor.downsample_point_cloud(pcd, voxel_size=0.1)
```

### 2. Lazy Loading

Load point clouds on demand, not all at once:

```javascript
// Load point cloud when user navigates to task
useEffect(() => {
  if (taskId) {
    loadPointCloud(taskId);
  }
}, [taskId]);
```

### 3. Caching

Cache processed point clouds on backend:

```python
from django.core.cache import cache

cache_key = f"processed_{file_path}"
cached = cache.get(cache_key)

if cached:
    return cached
else:
    pcd = process_and_cache(file_path)
    cache.set(cache_key, pcd, timeout=3600)
    return pcd
```

---

## EXPORT FORMATS

### LiDAR Annotation Export

Export LiDAR annotations in standard formats:

```python
def export_lidar_annotations(annotations, format='json'):
    if format == 'json':
        return {
            'annotations': [
                {
                    'id': ann.id,
                    'center': ann['value']['center'],
                    'size': ann['value']['size'],
                    'rotation': ann['value']['rotation'],
                    'class': ann['value']['class'],
                    'attributes': ann['value']['attributes']
                }
                for ann in annotations
            ]
        }
    elif format == 'kitti':
        # Convert to KITTI format
        kitti_lines = []
        for ann in annotations:
            kitti_line = convert_to_kitti_format(ann)
            kitti_lines.append(kitti_line)
        return '\n'.join(kitti_lines)
```

---

## SUPPORT

For LiDAR-specific issues:
1. Review [PHASE_5_LIDAR_SUMMARY.md](./PHASE_5_LIDAR_SUMMARY.md) for detailed documentation
2. Check Open3D documentation: http://www.open3d.org/docs/
3. Check Three.js documentation: https://threejs.org/docs/
4. Review API endpoints and examples in `label_studio/lidar/api.py`

---

**Version:** 1.0.0
**Last Updated:** January 26, 2026
**Compatible with:** Label Studio v1.10.0+