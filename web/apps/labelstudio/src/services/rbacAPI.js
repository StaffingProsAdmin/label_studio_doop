/**
 * RBAC API Service
 * Handles all Role-Based Access Control API calls
 */

import axios from 'axios';

const RBAC_BASE_URL = '/api/rbac';

// Get auth token from localStorage
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`,
  };
};

/**
 * Users and Roles API
 */
export const rbacAPI = {
  /**
   * Get all users with their roles
   */
  getAllUsers: async () => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/users/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Get current user with role
   */
  getCurrentUser: async () => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/users/me/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Create a new user with role
   */
  createUser: async (userData) => {
    const response = await axios.post(
      `${RBAC_BASE_URL}/users/`,
      userData,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Update user role
   */
  changeUserRole: async (userId, newRole) => {
    const response = await axios.post(
      `${RBAC_BASE_URL}/users/${userId}/change_role/`,
      { new_role: newRole },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Bulk upload users from CSV
   */
  bulkUploadUsers: async (csvFile) => {
    const formData = new FormData();
    formData.append('csv_file', csvFile);
    const response = await axios.post(
      `${RBAC_BASE_URL}/users/bulk_upload/`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
          'Authorization': `Token ${localStorage.getItem('token')}`
        }
      }
    );
    return response.data;
  },

  /**
   * Get users by role
   */
  getUsersByRole: async (role) => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/users/by_role/`,
      {
        params: { role },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get available roles (for dropdown)
   */
  getRoles: async () => {
    // Returns enum values
    return ['annotator', 'team_lead', 'project_manager', 'admin'];
  },

  /**
   * Project Memberships API
   */
  getProjectMemberships: async (projectId) => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/memberships/by_project/`,
      {
        params: { project_id: projectId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get user's project memberships
   */
  getUserProjects: async (userId) => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/memberships/by_user/`,
      {
        params: { user_id: userId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Add user to project
   */
  addUserToProject: async (projectId, userId, role) => {
    const response = await axios.post(
      `${RBAC_BASE_URL}/memberships/`,
      {
        project_id: projectId,
        user_id: userId,
        role_in_project: role
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Remove user from project
   */
  removeUserFromProject: async (membershipId) => {
    const response = await axios.delete(
      `${RBAC_BASE_URL}/memberships/${membershipId}/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Free Pool API
   */
  getFreePoolUsers: async (filters = {}) => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/free_pool/`,
      {
        params: filters,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Search free pool by skills
   */
  searchFreePool: async (skill, role = null) => {
    const response = await axios.get(
      `${RBAC_BASE_URL}/free_pool/search/`,
      {
        params: { skill, role },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Add free pool user to project
   */
  addFreePoolUserToProject: async (userId, projectId, role) => {
    const response = await axios.post(
      `${RBAC_BASE_URL}/free_pool/${userId}/add_to_project/`,
      {
        project_id: projectId,
        role_in_project: role
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Update user availability in free pool
   */
  updateUserAvailability: async (userId, isAvailable) => {
    const response = await axios.patch(
      `${RBAC_BASE_URL}/free_pool/${userId}/`,
      { is_available: isAvailable },
      { headers: getAuthHeaders() }
    );
    return response.data;
  }
};

export default rbacAPI;