"""
LiDAR Utilities
Utilities for processing and handling LiDAR point cloud data
"""

import numpy as np
import open3d as o3d
from typing import Tuple, List, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class LiDARFormatReader:
    """Base class for reading various LiDAR formats"""
    
    @staticmethod
    def read_pcd(file_path: str) -> o3d.geometry.PointCloud:
        """
        Read PCD (Point Cloud Data) format
        
        Args:
            file_path: Path to PCD file
            
        Returns:
            Open3D PointCloud object
        """
        try:
            pcd = o3d.io.read_point_cloud(file_path)
            logger.info(f"Successfully read PCD file: {file_path}")
            return pcd
        except Exception as e:
            logger.error(f"Failed to read PCD file: {e}")
            raise
    
    @staticmethod
    def read_ply(file_path: str) -> o3d.geometry.PointCloud:
        """
        Read PLY (Polygon File Format) point cloud
        
        Args:
            file_path: Path to PLY file
            
        Returns:
            Open3D PointCloud object
        """
        try:
            pcd = o3d.io.read_point_cloud(file_path)
            logger.info(f"Successfully read PLY file: {file_path}")
            return pcd
        except Exception as e:
            logger.error(f"Failed to read PLY file: {e}")
            raise
    
    @staticmethod
    def read_las(file_path: str) -> Optional[o3d.geometry.PointCloud]:
        """
        Read LAS/LAZ (LiDAR Exchange Format) files
        Requires laspy or pylas package
        
        Args:
            file_path: Path to LAS/LAZ file
            
        Returns:
            Open3D PointCloud object or None if format not supported
        """
        try:
            # Try to import laspy
            try:
                import laspy
                las = laspy.read(file_path)
                points = np.vstack((las.x, las.y, las.z)).transpose()
                
                pcd = o3d.geometry.PointCloud()
                pcd.points = o3d.utility.Vector3dVector(points)
                
                logger.info(f"Successfully read LAS file: {file_path}")
                return pcd
            except ImportError:
                logger.warning("laspy not installed. LAS/LAZ format not supported.")
                return None
        except Exception as e:
            logger.error(f"Failed to read LAS file: {e}")
            return None
    
    @staticmethod
    def read_bin_kitti(file_path: str, shape: Tuple[int, int] = (64, 512)) -> Optional[o3d.geometry.PointCloud]:
        """
        Read KITTI binary format point cloud
        
        Args:
            file_path: Path to KITTI binary file
            shape: Expected point cloud shape (N, 4) where 4 is (x, y, z, intensity)
            
        Returns:
            Open3D PointCloud object or None if reading fails
        """
        try:
            # Load binary data
            scan = np.fromfile(file_path, dtype=np.float32)
            scan = scan.reshape((-1, 4))  # Reshape to (N, 4)
            
            # Extract points (x, y, z, intensity)
            points = scan[:, :3]  # First 3 columns are x, y, z
            intensity = scan[:, 3]  # Fourth column is intensity
            
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(points)
            
            # Store intensity as custom attribute
            # Note: Open3D doesn't support custom attributes in all versions
            pcd.intensity = intensity
            
            logger.info(f"Successfully read KITTI binary file: {file_path}")
            return pcd
        except Exception as e:
            logger.error(f"Failed to read KITTI binary file: {e}")
            return None
    
    @staticmethod
    def read_autodetect(file_path: str) -> o3d.geometry.PointCloud:
        """
        Automatically detect and read LiDAR file format based on extension
        
        Args:
            file_path: Path to LiDAR file
            
        Returns:
            Open3D PointCloud object
            
        Raises:
            ValueError if format is not supported
        """
        import os
        
        ext = os.path.splitext(file_path)[1].lower()
        
        readers = {
            '.pcd': LiDARFormatReader.read_pcd,
            '.ply': LiDARFormatReader.read_ply,
            '.las': LiDARFormatReader.read_las,
            '.laz': LiDARFormatReader.read_las,
            '.bin': LiDARFormatReader.read_bin_kitti,
        }
        
        if ext not in readers:
            raise ValueError(f"Unsupported file format: {ext}")
        
        return readers[ext](file_path)


class LiDARProcessor:
    """Process and transform LiDAR point clouds"""
    
    @staticmethod
    def downsample_point_cloud(pcd: o3d.geometry.PointCloud, 
                                voxel_size: float = 0.1) -> o3d.geometry.PointCloud:
        """
        Downsample point cloud using voxel grid
        
        Args:
            pcd: Input point cloud
            voxel_size: Size of voxels for downsampling
            
        Returns:
            Downsampled point cloud
        """
        try:
            downsampled = pcd.voxel_down_sample(voxel_size=voxel_size)
            logger.info(f"Downsampled point cloud: {len(pcd.points)} → {len(downsampled.points)}")
            return downsampled
        except Exception as e:
            logger.error(f"Failed to downsample point cloud: {e}")
            return pcd
    
    @staticmethod
    def remove_ground_points(pcd: o3d.geometry.PointCloud,
                             distance_threshold: float = 0.2,
                             ransac_n: int = 3,
                             ransac_num_iterations: int = 1000) -> o3d.geometry.PointCloud:
        """
        Remove ground points using RANSAC plane segmentation
        
        Args:
            pcd: Input point cloud
            distance_threshold: Distance threshold for plane fitting
            ransac_n: Number of points to sample for plane fitting
            ransac_num_iterations: Number of RANSAC iterations
            
        Returns:
            Point cloud with ground points removed
        """
        try:
            # Plane segmentation using RANSAC
            plane_model, inliers = pcd.segment_plane(
                distance_threshold=distance_threshold,
                ransac_n=ransac_n,
                num_iterations=ransac_num_iterations
            )
            
            # Extract inliers (ground points)
            ground_cloud = pcd.select_by_index(inliers)
            
            # Extract outliers (non-ground points)
            non_ground_cloud = pcd.select_by_index(inliers, invert=True)
            
            logger.info(f"Removed {len(inliers)} ground points, kept {len(pcd.points) - len(inliers)}")
            return non_ground_cloud
        except Exception as e:
            logger.error(f"Failed to remove ground points: {e}")
            return pcd
    
    @staticmethod
    def color_by_intensity(pcd: o3d.geometry.PointCloud, 
                         colormap: str = 'jet') -> o3d.geometry.PointCloud:
        """
        Color point cloud by intensity values
        
        Args:
            pcd: Input point cloud (must have intensity attribute)
            colormap: Colormap to use ('jet', 'viridis', 'plasma', etc.)
            
        Returns:
            Colored point cloud
        """
        try:
            if not hasattr(pcd, 'intensity') or pcd.intensity is None:
                logger.warning("Point cloud has no intensity data, applying default colors")
                return pcd
            
            # Normalize intensity to 0-1 range
            intensity = np.array(pcd.intensity)
            intensity_norm = (intensity - intensity.min()) / (intensity.max() - intensity.min())
            
            # Apply colormap
            import matplotlib.cm as cm
            cmap = cm.get_cmap(colormap)
            colors = cmap(intensity_norm)
            colors = colors[:, :3]  # Remove alpha channel
            
            # Convert to 0-255 range
            colors = (colors * 255).astype(np.uint8)
            
            # Assign colors to point cloud
            pcd.colors = o3d.utility.Vector3dVector(colors)
            
            logger.info("Applied intensity-based coloring")
            return pcd
        except Exception as e:
            logger.error(f"Failed to apply intensity coloring: {e}")
            return pcd
    
    @staticmethod
    def color_by_height(pcd: o3d.geometry.PointCloud,
                       colormap: str = 'jet',
                       min_height: float = -2.0,
                       max_height: float = 2.0) -> o3d.geometry.PointCloud:
        """
        Color point cloud by height (z-coordinate)
        
        Args:
            pcd: Input point cloud
            colormap: Colormap to use
            min_height: Minimum height for color mapping
            max_height: Maximum height for color mapping
            
        Returns:
            Colored point cloud
        """
        try:
            # Extract z-coordinates
            points = np.asarray(pcd.points)
            z_values = points[:, 2]
            
            # Normalize z-values to 0-1 range
            z_norm = (z_values - min_height) / (max_height - min_height)
            z_norm = np.clip(z_norm, 0, 1)  # Clamp to valid range
            
            # Apply colormap
            import matplotlib.cm as cm
            cmap = cm.get_cmap(colormap)
            colors = cmap(z_norm)
            colors = colors[:, :3]  # Remove alpha channel
            
            # Convert to 0-255 range
            colors = (colors * 255).astype(np.uint8)
            
            # Assign colors to point cloud
            pcd.colors = o3d.utility.Vector3dVector(colors)
            
            logger.info("Applied height-based coloring")
            return pcd
        except Exception as e:
            logger.error(f"Failed to apply height coloring: {e}")
            return pcd
    
    @staticmethod
    def get_bounding_boxes_3d(pcd: o3d.geometry.PointCloud,
                               eps: float = 0.5,
                               min_points: int = 10) -> List[Dict[str, Any]]:
        """
        Detect objects in point cloud using clustering and generate 3D bounding boxes
        
        Args:
            pcd: Input point cloud
            eps: Maximum distance between two samples for DBSCAN
            min_points: Minimum number of points in a cluster
            
        Returns:
            List of bounding boxes with metadata
        """
        try:
            # DBSCAN clustering
            with o3d.utility.VerbosityContextManager(o3d.utility.VerbosityLevel.Error) as cm:
                labels = np.array(pcd.cluster_dbscan(eps=eps, min_points=min_points)[1])
            
            # Find unique clusters (ignore noise, label=-1)
            unique_labels = np.unique(labels[labels != -1])
            
            bboxes = []
            
            for label in unique_labels:
                # Extract points for this cluster
                cluster_indices = np.where(labels == label)[0]
                cluster_points = np.asarray(pcd.points)[cluster_indices]
                
                # Compute axis-aligned bounding box
                min_bound = np.min(cluster_points, axis=0)
                max_bound = np.max(cluster_points, axis=0)
                
                # Center and size
                center = (min_bound + max_bound) / 2
                size = max_bound - min_bound
                
                bboxes.append({
                    'center': center.tolist(),
                    'size': size.tolist(),
                    'min_bound': min_bound.tolist(),
                    'max_bound': max_bound.tolist(),
                    'num_points': len(cluster_indices),
                    'cluster_id': int(label)
                })
            
            logger.info(f"Detected {len(bboxes)} objects using DBSCAN")
            return bboxes
        except Exception as e:
            logger.error(f"Failed to detect bounding boxes: {e}")
            return []


class LiDARAttributes:
    """LiDAR-specific attributes and object classes"""
    
    # Object classes taxonomy
    OBJECT_CLASSES = [
        'Vehicle',
        'Pedestrian',
        'Cyclist',
        'Truck',
        'Bus',
        'Tram',
        'Car',
        'Van',
        'Person',
        'Bicyclist',
        'Motorcycle',
        'Traffic Sign',
        'Traffic Light',
        'Road',
        'Building',
        'Vegetation',
        'Barrier',
        'Other'
    ]
    
    # Object attributes
    ATTRIBUTE_OPTIONS = {
        'occluded': ['yes', 'no', 'partially'],
        'truncated': ['yes', 'no'],
        'moving': ['yes', 'no'],
        'pose': ['front', 'rear', 'left', 'right', 'front_left', 'front_right', 'rear_left', 'rear_right']
    }
    
    @staticmethod
    def get_object_classes() -> List[str]:
        """Get list of supported object classes"""
        return LiDARAttributes.OBJECT_CLASSES
    
    @staticmethod
    def get_attribute_options(attribute_name: str) -> List[str]:
        """
        Get options for a specific attribute
        
        Args:
            attribute_name: Name of the attribute (e.g., 'occluded', 'truncated')
            
        Returns:
            List of possible values
        """
        return LiDARAttributes.ATTRIBUTE_OPTIONS.get(attribute_name, [])
    
    @staticmethod
    def validate_attributes(attributes: Dict[str, str]) -> bool:
        """
        Validate LiDAR object attributes
        
        Args:
            attributes: Dictionary of attribute-value pairs
            
        Returns:
            True if all attributes are valid, False otherwise
        """
        for attr, value in attributes.items():
            valid_values = LiDARAttributes.ATTRIBUTE_OPTIONS.get(attr, [])
            if valid_values and value not in valid_values:
                logger.warning(f"Invalid value '{value}' for attribute '{attr}'")
                return False
        return True


def convert_to_voxel_grid(pcd: o3d.geometry.PointCloud, 
                         voxel_size: float = 0.1) -> np.ndarray:
    """
    Convert point cloud to voxel grid for processing
    
    Args:
        pcd: Input point cloud
        voxel_size: Size of voxels
        
    Returns:
        Voxel grid as numpy array
    """
    try:
        voxel_grid = np.zeros((10, 10, 10))  # Example size
        
        points = np.asarray(pcd.points)
        
        for point in points:
            x, y, z = point
            # Compute voxel indices
            vx = int((x + 5) / voxel_size)
            vy = int((y + 5) / voxel_size)
            vz = int((z + 2) / voxel_size)
            
            # Clamp to grid bounds
            vx = max(0, min(9, vx))
            vy = max(0, min(9, vy))
            vz = max(0, min(9, vz))
            
            voxel_grid[vz, vy, vx] = 1
        
        logger.info("Converted point cloud to voxel grid")
        return voxel_grid
    except Exception as e:
        logger.error(f"Failed to convert to voxel grid: {e}")
        return np.zeros((10, 10, 10))