/**
 * Workflow API Service
 * Handles all workflow and task routing API calls
 */

import axios from 'axios';

const WORKFLOW_BASE_URL = '/api/workflow';

// Get auth token from localStorage
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    'Content-Type': 'application/json',
    'Authorization': `Token ${token}`,
  };
};

/**
 * Task Workflow API
 */
export const workflowAPI = {
  /**
   * Get current stage of a task
   */
  getTaskStage: async (taskId) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/stage/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Submit task for review (Annotator)
   */
  submitTask: async (taskId) => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/submit/`,
      {},
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Approve task (Team Lead or Project Manager)
   */
  approveTask: async (taskId) => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/approve/`,
      {},
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Reject task with feedback (Team Lead or Project Manager)
   */
  rejectTask: async (taskId, feedback) => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/reject/`,
      { feedback },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Skip T1 review (Project Manager only)
   */
  skipT1Review: async (taskId) => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/skip_t1_review/`,
      {},
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Reassign task to another user (PM or Admin)
   */
  reassignTask: async (taskId, newAssigneeId, priority = 'normal') => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/${taskId}/reassign/`,
      {
        assignee_id: newAssigneeId,
        priority
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Get my task queue (filtered by role)
   */
  getMyQueue: async (filters = {}) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/tasks/my_queue/`,
      {
        params: filters,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get tasks assigned to project
   */
  getProjectTasks: async (projectId, stage = null) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/tasks/by_project/`,
      {
        params: { project_id: projectId, stage },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get tasks assigned to specific user
   */
  getUserTasks: async (userId, stage = null) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/tasks/by_user/`,
      {
        params: { user_id: userId, stage },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get tasks in specific stage
   */
  getTasksByStage: async (stage, projectId = null) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/tasks/by_stage/`,
      {
        params: { stage, project_id: projectId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Bulk assign tasks to users
   */
  bulkAssignTasks: async (taskIds, userId, priority = 'normal') => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/tasks/bulk_assign/`,
      {
        task_ids: taskIds,
        assignee_id: userId,
        priority
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Task Reviews API
   */
  getTaskReviews: async (taskId) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/reviews/by_task/`,
      {
        params: { task_id: taskId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get my review queue
   */
  getMyReviews: async (filters = {}) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/reviews/my_reviews/`,
      {
        params: filters,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Create task review
   */
  createReview: async (taskId, reviewData) => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/reviews/`,
      {
        task_id: taskId,
        ...reviewData
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Update review
   */
  updateReview: async (reviewId, reviewData) => {
    const response = await axios.patch(
      `${WORKFLOW_BASE_URL}/reviews/${reviewId}/`,
      reviewData,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Delete review
   */
  deleteReview: async (reviewId) => {
    const response = await axios.delete(
      `${WORKFLOW_BASE_URL}/reviews/${reviewId}/`,
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Workflow History API
   */
  getWorkflowHistory: async (taskId) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/history/by_task/`,
      {
        params: { task_id: taskId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Get user's workflow history
   */
  getUserHistory: async (userId, projectId = null) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/history/by_user/`,
      {
        params: { user_id: userId, project_id: projectId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Task Assignments API
   */
  getAssignments: async (taskId) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/assignments/by_task/`,
      {
        params: { task_id: taskId },
        headers: getAuthHeaders()
      }
    );
    return response.data;
  },

  /**
   * Create task assignment
   */
  createAssignment: async (taskId, userId, priority = 'normal') => {
    const response = await axios.post(
      `${WORKFLOW_BASE_URL}/assignments/`,
      {
        task_id: taskId,
        assigned_to: userId,
        priority
      },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Update assignment priority
   */
  updateAssignment: async (assignmentId, priority) => {
    const response = await axios.patch(
      `${WORKFLOW_BASE_URL}/assignments/${assignmentId}/`,
      { priority },
      { headers: getAuthHeaders() }
    );
    return response.data;
  },

  /**
   * Get assignment statistics
   */
  getAssignmentStats: async (filters = {}) => {
    const response = await axios.get(
      `${WORKFLOW_BASE_URL}/assignments/stats/`,
      {
        params: filters,
        headers: getAuthHeaders()
      }
    );
    return response.data;
  }
};

export default workflowAPI;