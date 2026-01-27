/**
 * TaskQueue Component
 * Displays tasks in queue based on user role and allows workflow actions
 */

import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Card, Select, Modal, Input, message, Popconfirm } from 'antd';
import { 
  SendOutlined, 
  CheckCircleOutlined, 
  CloseCircleOutlined,
  EyeOutlined,
  ForwardOutlined,
  UserOutlined
} from '@ant-design/icons';
import workflowAPI from '../../services/workflowAPI';
import rbacAPI from '../../services/rbacAPI';

const { Option } = Select;
const { TextArea } = Input;

export const TaskQueue = () => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [userRole, setUserRole] = useState('annotator');
  const [actionModal, setActionModal] = useState({
    visible: false,
    taskId: null,
    action: null
  });
  const [feedback, setFeedback] = useState('');
  const [reassignModal, setReassignModal] = useState({
    visible: false,
    taskId: null,
    assigneeId: null
  });
  const [availableUsers, setAvailableUsers] = useState([]);

  useEffect(() => {
    fetchUserRole();
    fetchTasks();
  }, []);

  const fetchUserRole = async () => {
    try {
      const user = await rbacAPI.getCurrentUser();
      setUserRole(user.role);
      if (user.role === 'project_manager' || user.role === 'admin') {
        fetchAvailableUsers();
      }
    } catch (error) {
      console.error('Failed to fetch user role', error);
    }
  };

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const data = await workflowAPI.getMyQueue();
      setTasks(Array.isArray(data) ? data : data.results || []);
    } catch (error) {
      message.error('Failed to fetch tasks');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAvailableUsers = async () => {
    try {
      const data = await rbacAPI.getAllUsers();
      setAvailableUsers(Array.isArray(data) ? data : data.results || []);
    } catch (error) {
      console.error('Failed to fetch users', error);
    }
  };

  const handleSubmitTask = async (taskId) => {
    try {
      await workflowAPI.submitTask(taskId);
      message.success('Task submitted for review');
      fetchTasks();
    } catch (error) {
      message.error('Failed to submit task');
      console.error(error);
    }
  };

  const handleApproveTask = async (taskId) => {
    try {
      await workflowAPI.approveTask(taskId);
      message.success('Task approved');
      fetchTasks();
    } catch (error) {
      message.error('Failed to approve task');
      console.error(error);
    }
  };

  const handleRejectTask = async () => {
    if (!feedback.trim()) {
      message.warning('Please provide feedback for rejection');
      return;
    }
    try {
      await workflowAPI.rejectTask(actionModal.taskId, feedback);
      message.success('Task rejected with feedback');
      setActionModal({ visible: false, taskId: null, action: null });
      setFeedback('');
      fetchTasks();
    } catch (error) {
      message.error('Failed to reject task');
      console.error(error);
    }
  };

  const handleSkipT1Review = async (taskId) => {
    try {
      await workflowAPI.skipT1Review(taskId);
      message.success('T1 review skipped');
      fetchTasks();
    } catch (error) {
      message.error('Failed to skip review');
      console.error(error);
    }
  };

  const handleReassign = async () => {
    if (!reassignModal.assigneeId) {
      message.warning('Please select a user to reassign to');
      return;
    }
    try {
      await workflowAPI.reassignTask(reassignModal.taskId, reassignModal.assigneeId);
      message.success('Task reassigned successfully');
      setReassignModal({ visible: false, taskId: null, assigneeId: null });
      fetchTasks();
    } catch (error) {
      message.error('Failed to reassign task');
      console.error(error);
    }
  };

  const getStageColor = (stage) => {
    const colors = {
      'assigned_to_annotator': 'blue',
      'submitted_for_t1_review': 'orange',
      't1_approved': 'purple',
      't1_rejected': 'red',
      'submitted_for_t2_review': 'cyan',
      't2_approved': 'green',
      't2_rejected': 'red',
      'delivered': 'success'
    };
    return colors[stage] || 'default';
  };

  const getStageLabel = (stage) => {
    const labels = {
      'assigned_to_annotator': 'In Progress',
      'submitted_for_t1_review': 'T1 Review',
      't1_approved': 'T1 Approved',
      't1_rejected': 'T1 Rejected',
      'submitted_for_t2_review': 'T2 Review',
      't2_approved': 'T2 Approved',
      't2_rejected': 'T2 Rejected',
      'delivered': 'Delivered'
    };
    return labels[stage] || stage;
  };

  const columns = [
    {
      title: 'Task ID',
      dataIndex: 'id',
      key: 'id',
      render: (id) => <strong>#{id}</strong>
    },
    {
      title: 'Project',
      dataIndex: 'project_title',
      key: 'project_title'
    },
    {
      title: 'Stage',
      dataIndex: 'current_stage',
      key: 'current_stage',
      render: (stage) => (
        <Tag color={getStageColor(stage)}>
          {getStageLabel(stage)}
        </Tag>
      )
    },
    {
      title: 'Assigned To',
      dataIndex: 'assigned_to',
      key: 'assigned_to',
      render: (user) => (
        <span>
          <UserOutlined /> {user}
        </span>
      )
    },
    {
      title: 'Created',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => new Date(date).toLocaleDateString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          {userRole === 'annotator' && record.current_stage === 'assigned_to_annotator' && (
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={() => handleSubmitTask(record.id)}
            >
              Submit
            </Button>
          )}
          
          {userRole === 'team_lead' && record.current_stage === 'submitted_for_t1_review' && (
            <>
              <Button
                type="primary"
                icon={<CheckCircleOutlined />}
                onClick={() => handleApproveTask(record.id)}
              >
                Approve
              </Button>
              <Popconfirm
                title="Reject this task?"
                description="You will need to provide feedback"
                onConfirm={() => setActionModal({ visible: true, taskId: record.id, action: 'reject' })}
              >
                <Button danger icon={<CloseCircleOutlined />}>
                  Reject
                </Button>
              </Popconfirm>
            </>
          )}

          {userRole === 'project_manager' && (
            <>
              {record.current_stage === 'submitted_for_t2_review' && (
                <>
                  <Button
                    type="primary"
                    icon={<CheckCircleOutlined />}
                    onClick={() => handleApproveTask(record.id)}
                  >
                    Approve
                  </Button>
                  <Popconfirm
                    title="Reject this task?"
                    description="You will need to provide feedback"
                    onConfirm={() => setActionModal({ visible: true, taskId: record.id, action: 'reject' })}
                  >
                    <Button danger icon={<CloseCircleOutlined />}>
                      Reject
                    </Button>
                  </Popconfirm>
                </>
              )}
              
              {record.current_stage === 'submitted_for_t1_review' && (
                <Popconfirm
                  title="Skip T1 review and directly approve?"
                  description="This will skip the T1 review stage"
                  onConfirm={() => handleSkipT1Review(record.id)}
                >
                  <Button icon={<ForwardOutlined />}>
                    Skip T1
                  </Button>
                </Popconfirm>
              )}
            </>
          )}

          {(userRole === 'project_manager' || userRole === 'admin') && (
            <Popconfirm
              title="Reassign this task?"
              description="Choose a new user to assign this task to"
              onConfirm={() => setReassignModal({ visible: true, taskId: record.id, assigneeId: null })}
            >
              <Button icon={<UserOutlined />}>
                Reassign
              </Button>
            </Popconfirm>
          )}

          <Button icon={<EyeOutlined />}>
            View Details
          </Button>
        </Space>
      )
    }
  ];

  return (
    <Card
      title="My Task Queue"
      extra={
        <Tag color="blue">
          Role: {userRole.replace('_', ' ').toUpperCase()}
        </Tag>
      }
    >
      <Table
        columns={columns}
        dataSource={tasks}
        rowKey="id"
        loading={loading}
        pagination={{
          total: tasks.length,
          pageSize: 10,
          showTotal: (total) => `${total} tasks`
        }}
        scroll={{ x: 1000 }}
      />

      {/* Rejection Feedback Modal */}
      <Modal
        title="Reject Task with Feedback"
        visible={actionModal.visible}
        onOk={handleRejectTask}
        onCancel={() => {
          setActionModal({ visible: false, taskId: null, action: null });
          setFeedback('');
        }}
        okText="Reject Task"
        okButtonProps={{ danger: true }}
      >
        <p>Please provide feedback for the rejection:</p>
        <TextArea
          rows={4}
          value={feedback}
          onChange={(e) => setFeedback(e.target.value)}
          placeholder="Describe what needs to be improved..."
        />
      </Modal>

      {/* Reassign Modal */}
      <Modal
        title="Reassign Task"
        visible={reassignModal.visible}
        onOk={handleReassign}
        onCancel={() => setReassignModal({ visible: false, taskId: null, assigneeId: null })}
        okText="Reassign"
      >
        <p>Select a user to reassign this task to:</p>
        <Select
          style={{ width: '100%' }}
          value={reassignModal.assigneeId}
          onChange={(value) => setReassignModal({ ...reassignModal, assigneeId: value })}
          showSearch
          filterOption={(input, option) =>
            option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
          }
          placeholder="Search users..."
        >
          {availableUsers.map(user => (
            <Option key={user.id} value={user.id}>
              {user.first_name} {user.last_name} ({user.role})
            </Option>
          ))}
        </Select>
      </Modal>
    </Card>
  );
};

export default TaskQueue;