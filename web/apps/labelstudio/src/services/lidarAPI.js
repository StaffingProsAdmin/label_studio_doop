/**
 * LiDAR API Service
 * API calls for LiDAR point cloud processing and analysis
 */

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Get auth token from localStorage
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`,
  };
};

/**
 * Process LiDAR point cloud with various transformations
 */
export const processPointCloud = async (filePath, operations = {}) => {
  try {
    const response = await axios.post(
      `${API_BASE_URL}/api/lidar/process/`,
      {
        file_path: filePath,
        operations: operations
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to process point cloud:', error);
    throw error;
  }
};

/**
 * Detect objects in point cloud using clustering
 */
export const detectObjects = async (filePath, eps = 0.5, minPoints = 10) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/api/lidar/detect_objects/`,
      {
        params: { file_path: filePath, eps, min_points: minPoints },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to detect objects:', error);
    throw error;
  }
};

/**
 * Get list of supported LiDAR object classes
 */
export const getObjectClasses = async () => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/api/lidar/object_classes/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to get object classes:', error);
    throw error;
  }
};

/**
 * Get available options for LiDAR attributes
 */
export const getAttributeOptions = async (attributeName = null) => {
  try {
    const params = attributeName ? { attribute: attributeName } : {};
    const response = await axios.get(
      `${API_BASE_URL}/api/lidar/attribute_options/`,
      {
        params,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to get attribute options:', error);
    throw error;
  }
};

/**
 * Validate LiDAR annotation attributes
 */
export const validateLiDARAnnotation = async (attributes, objectClass) => {
  try {
    const response = await axios.post(
      `${API_BASE_URL}/api/lidar/validate/`,
      {
        attributes,
        object_class: objectClass
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to validate annotation:', error);
    throw error;
  }
};

/**
 * Get information about a point cloud file
 */
export const getPointCloudInfo = async (filePath) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/api/lidar/info/`,
      {
        params: { file_path: filePath },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to get point cloud info:', error);
    throw error;
  }
};

/**
 * Convert point cloud to voxel grid
 */
export const convertToVoxel = async (filePath, voxelSize = 0.1) => {
  try {
    const response = await axios.get(
      `${API_BASE_URL}/api/lidar/voxel/`,
      {
        params: { file_path: filePath, voxel_size: voxelSize },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  } catch (error) {
    console.error('Failed to convert to voxel:', error);
    throw error;
  }
};

export default {
  processPointCloud,
  detectObjects,
  getObjectClasses,
  getAttributeOptions,
  validateLiDARAnnotation,
  getPointCloudInfo,
  convertToVoxel
};