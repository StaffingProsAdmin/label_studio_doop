"""
LiDAR URL configuration
URL patterns for LiDAR processing and analysis endpoints
"""

from django.urls import path
from label_studio.lidar import api

urlpatterns = [
    # Point cloud processing
    path('process/', api.process_point_cloud, name='process_point_cloud'),
    
    # Object detection
    path('detect_objects/', api.detect_objects, name='detect_objects'),
    
    # Object classes and attributes
    path('object_classes/', api.get_object_classes, name='get_object_classes'),
    path('attribute_options/', api.get_attribute_options, name='get_attribute_options'),
    
    # Annotation validation
    path('validate/', api.validate_lidar_annotation, name='validate_lidar_annotation'),
    
    # Point cloud information
    path('info/', api.get_point_cloud_info, name='get_point_cloud_info'),
    
    # Voxel conversion
    path('voxel/', api.convert_to_voxel, name='convert_to_voxel'),
]