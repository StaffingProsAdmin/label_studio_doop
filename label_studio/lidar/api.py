"""
LiDAR API endpoints
API endpoints for processing and analyzing LiDAR point clouds
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import logging

from label_studio.lidar.utils import (
    LiDARFormatReader,
    LiDARProcessor,
    LiDARAttributes,
    convert_to_voxel_grid
)

logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def process_point_cloud(request):
    """
    Process LiDAR point cloud with various transformations
    
    POST /api/lidar/process/
    
    Body:
    {
        "file_path": "/path/to/lidar.pcd",
        "operations": {
            "downsample": true,
            "voxel_size": 0.1,
            "remove_ground": true,
            "color_by": "height",  // "height" or "intensity"
            "colormap": "jet"
        }
    }
    """
    try:
        data = request.data
        file_path = data.get('file_path')
        operations = data.get('operations', {})
        
        if not file_path:
            return Response(
                {'error': 'file_path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Read point cloud
        pcd = LiDARFormatReader.read_autodetect(file_path)
        
        # Apply operations
        if operations.get('downsample'):
            voxel_size = operations.get('voxel_size', 0.1)
            pcd = LiDARProcessor.downsample_point_cloud(pcd, voxel_size)
        
        if operations.get('remove_ground'):
            distance_threshold = operations.get('distance_threshold', 0.2)
            pcd = LiDARProcessor.remove_ground_points(pcd, distance_threshold)
        
        color_by = operations.get('color_by')
        if color_by:
            colormap = operations.get('colormap', 'jet')
            if color_by == 'height':
                pcd = LiDARProcessor.color_by_height(pcd, colormap)
            elif color_by == 'intensity':
                pcd = LiDARProcessor.color_by_intensity(pcd, colormap)
        
        # Convert to format suitable for frontend
        points = pcd.points
        
        result = {
            'success': True,
            'num_points': len(points),
            'processing_applied': operations
        }
        
        return Response(result, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to process point cloud: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def detect_objects(request):
    """
    Detect objects in point cloud using clustering
    
    GET /api/lidar/detect_objects/
    
    Query params:
        - file_path: Path to point cloud file
        - eps: DBSCAN epsilon parameter (default: 0.5)
        - min_points: Minimum points in cluster (default: 10)
    """
    try:
        file_path = request.query_params.get('file_path')
        eps = float(request.query_params.get('eps', 0.5))
        min_points = int(request.query_params.get('min_points', 10))
        
        if not file_path:
            return Response(
                {'error': 'file_path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Read point cloud
        pcd = LiDARFormatReader.read_autodetect(file_path)
        
        # Detect objects
        bboxes = LiDARProcessor.get_bounding_boxes_3d(pcd, eps, min_points)
        
        return Response({
            'success': True,
            'objects_detected': len(bboxes),
            'bounding_boxes': bboxes
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to detect objects: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_object_classes(request):
    """
    Get list of supported LiDAR object classes
    
    GET /api/lidar/object_classes/
    """
    try:
        classes = LiDARAttributes.get_object_classes()
        return Response({
            'success': True,
            'object_classes': classes
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to get object classes: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_attribute_options(request):
    """
    Get available options for LiDAR attributes
    
    GET /api/lidar/attribute_options/
    
    Query params:
        - attribute: Attribute name (e.g., 'occluded', 'truncated')
    """
    try:
        attribute_name = request.query_params.get('attribute')
        
        if not attribute_name:
            # Return all attributes and their options
            return Response({
                'success': True,
                'attributes': LiDARAttributes.ATTRIBUTE_OPTIONS
            }, status=status.HTTP_200_OK)
        
        options = LiDARAttributes.get_attribute_options(attribute_name)
        
        return Response({
            'success': True,
            'attribute': attribute_name,
            'options': options
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to get attribute options: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def validate_lidar_annotation(request):
    """
    Validate LiDAR annotation attributes
    
    POST /api/lidar/validate/
    
    Body:
    {
        "attributes": {
            "occluded": "yes",
            "truncated": "no",
            "moving": "yes",
            "pose": "front"
        },
        "object_class": "Vehicle"
    }
    """
    try:
        data = request.data
        attributes = data.get('attributes', {})
        object_class = data.get('object_class')
        
        # Validate object class
        if object_class and object_class not in LiDARAttributes.get_object_classes():
            return Response({
                'success': False,
                'error': f'Invalid object class: {object_class}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate attributes
        is_valid = LiDARAttributes.validate_attributes(attributes)
        
        if not is_valid:
            return Response({
                'success': False,
                'error': 'Invalid attribute values'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'message': 'Annotation is valid'
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to validate annotation: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_point_cloud_info(request):
    """
    Get information about a point cloud file
    
    GET /api/lidar/info/
    
    Query params:
        - file_path: Path to point cloud file
    """
    try:
        file_path = request.query_params.get('file_path')
        
        if not file_path:
            return Response(
                {'error': 'file_path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Read point cloud
        pcd = LiDARFormatReader.read_autodetect(file_path)
        
        # Get info
        points = pcd.points
        colors = pcd.colors if pcd.has_colors() else None
        normals = pcd.normals if pcd.has_normals() else None
        
        # Compute bounds
        points_array = points
        min_bound = points_array.min(axis=0).tolist()
        max_bound = points_array.max(axis=0).tolist()
        
        info = {
            'success': True,
            'num_points': len(points),
            'has_colors': colors is not None,
            'has_normals': normals is not None,
            'bounds': {
                'min': min_bound,
                'max': max_bound
            }
        }
        
        return Response(info, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to get point cloud info: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def convert_to_voxel(request):
    """
    Convert point cloud to voxel grid
    
    GET /api/lidar/voxel/
    
    Query params:
        - file_path: Path to point cloud file
        - voxel_size: Size of voxels (default: 0.1)
    """
    try:
        file_path = request.query_params.get('file_path')
        voxel_size = float(request.query_params.get('voxel_size', 0.1))
        
        if not file_path:
            return Response(
                {'error': 'file_path is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Read point cloud
        pcd = LiDARFormatReader.read_autodetect(file_path)
        
        # Convert to voxel grid
        voxel_grid = convert_to_voxel_grid(pcd, voxel_size)
        
        return Response({
            'success': True,
            'voxel_size': voxel_size,
            'grid_shape': voxel_grid.shape,
            'grid_data': voxel_grid.tolist()  # Convert to JSON-serializable format
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Failed to convert to voxel: {e}")
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )