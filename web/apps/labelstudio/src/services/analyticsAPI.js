/**
 * Analytics API Service
 * Handles all analytics and dashboard API calls
 */

import axios from 'axios';

const ANALYTICS_BASE_URL = '/api/analytics';

// Get auth token from localStorage
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`,
  };
};

/**
 * Dashboard API
 */
export const analyticsAPI = {
  /**
   * Annotator Dashboard
   */
  getAnnotatorDashboard: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/annotator/my_dashboard/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Team Lead Dashboard
   */
  getTeamLeadDashboard: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/team_lead/my_dashboard/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Project Manager Dashboard
   */
  getProjectManagerDashboard: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/project_manager/my_dashboard/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Admin Platform Dashboard
   */
  getAdminDashboard: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/admin/platform_dashboard/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Recalculate system metrics (Admin only)
   */
  recalculateMetrics: async () => {
    const response = await axios.post(
      `${ANALYTICS_BASE_URL}/admin/recalculate_metrics/`,
      {},
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * User Performance Metrics
   */
  getUserPerformance: async (userId = null, projectId = null) => {
    const params = {};
    if (userId) params.user_id = userId;
    if (projectId) params.project_id = projectId;

    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/user_performance/`,
      {
        params,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get performance metrics for a specific user
   */
  getUserMetricsById: async (userId) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/user_performance/by_user/`,
      {
        params: { user_id: userId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get performance metrics for a specific project
   */
  getProjectMetricsByProject: async (projectId) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/user_performance/by_project/`,
      {
        params: { project_id: projectId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Project Metrics
   */
  getProjectMetrics: async (projectId = null) => {
    const params = {};
    if (projectId) params.project_id = projectId;

    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/project_metrics/`,
      {
        params,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get metrics for a specific project
   */
  getProjectMetricsById: async (projectId) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/project_metrics/`,
      {
        params: { project_id: projectId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * System Metrics (Admin only)
   */
  getSystemMetrics: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/system_metrics/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Skill Performance
   */
  getSkillPerformance: async (userId = null, skillName = null) => {
    const params = {};
    if (userId) params.user_id = userId;
    if (skillName) params.skill_name = skillName;

    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/skill_performance/`,
      {
        params,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get performance for a specific user
   */
  getSkillPerformanceByUser: async (userId) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/skill_performance/by_user/`,
      {
        params: { user_id: userId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get performance for a specific skill
   */
  getSkillPerformanceByName: async (skillName) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/skill_performance/by_skill/`,
      {
        params: { skill_name: skillName },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Activity Log
   */
  getActivityLog: async (userId = null, projectId = null, limit = 100) => {
    const params = { limit };
    if (userId) params.user_id = userId;
    if (projectId) params.project_id = projectId;

    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/activity/`,
      {
        params,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get activity for a specific user
   */
  getUserActivity: async (userId) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/activity/by_user/`,
      {
        params: { user_id: userId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get recent activity
   */
  getRecentActivity: async (hours = 24, limit = 50) => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/activity/recent/`,
      {
        params: { hours, limit },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get all available skills
   */
  getAvailableSkills: async () => {
    const response = await axios.get(
      `${ANALYTICS_BASE_URL}/skill_performance/`,
      { headers: getAuthHeaders() }
    );
    // Extract unique skill names
    const skills = [...new Set(response.data.map(item => item.skill_name))];
    return skills;
  }
};

export default analyticsAPI;