/**
 * ReviewQueue Component
 * Displays tasks pending review for reviewers (T1 and T2)
 */

import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Card, Modal, Input, message, Select } from 'antd';
import { 
  CheckCircleOutlined, 
  CloseCircleOutlined,
  EyeOutlined,
  UserOutlined,
  ClockCircleOutlined
} from '@ant-design/icons';
import workflowAPI from '../../services/workflowAPI';

const { Option } = Select;
const { TextArea } = Input;

export const ReviewQueue = () => {
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reviewStage, setReviewStage] = useState('t1'); // 't1' or 't2'
  const [actionModal, setActionModal] = useState({
    visible: false,
    taskId: null,
    action: null
  });
  const [feedback, setFeedback] = useState('');
  const [taskDetails, setTaskDetails] = useState(null);
  const [detailsModal, setDetailsModal] = useState({ visible: false, task: null });

  useEffect(() => {
    fetchReviews();
  }, [reviewStage]);

  const fetchReviews = async () => {
    setLoading(true);
    try {
      const data = await workflowAPI.getMyReviews({ review_stage: reviewStage });
      setReviews(Array.isArray(data) ? data : data.results || []);
    } catch (error) {
      message.error('Failed to fetch reviews');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (taskId) => {
    try {
      await workflowAPI.approveTask(taskId);
      message.success('Task approved successfully');
      setDetailsModal({ visible: false, task: null });
      fetchReviews();
    } catch (error) {
      message.error('Failed to approve task');
      console.error(error);
    }
  };

  const handleReject = async () => {
    if (!feedback.trim()) {
      message.warning('Please provide feedback for rejection');
      return;
    }
    try {
      await workflowAPI.rejectTask(actionModal.taskId, feedback);
      message.success('Task rejected with feedback');
      setActionModal({ visible: false, taskId: null, action: null });
      setFeedback('');
      setDetailsModal({ visible: false, task: null });
      fetchReviews();
    } catch (error) {
      message.error('Failed to reject task');
      console.error(error);
    }
  };

  const handleViewDetails = async (taskId) => {
    try {
      const history = await workflowAPI.getWorkflowHistory(taskId);
      const reviews = await workflowAPI.getTaskReviews(taskId);
      setTaskDetails({
        history: history || [],
        reviews: reviews || []
      });
      setDetailsModal({ visible: true, task: taskId });
    } catch (error) {
      message.error('Failed to fetch task details');
      console.error(error);
    }
  };

  const getPriorityColor = (priority) => {
    const colors = {
      'high': 'red',
      'normal': 'blue',
      'low': 'green'
    };
    return colors[priority] || 'default';
  };

  const getStageLabel = (stage) => {
    const labels = {
      'submitted_for_t1_review': 'T1 Review',
      'submitted_for_t2_review': 'T2 Review'
    };
    return labels[stage] || stage;
  };

  const columns = [
    {
      title: 'Task ID',
      dataIndex: 'task_id',
      key: 'task_id',
      render: (id) => <strong>#{id}</strong>
    },
    {
      title: 'Project',
      dataIndex: 'project_title',
      key: 'project_title'
    },
    {
      title: 'Annotator',
      dataIndex: 'annotator',
      key: 'annotator',
      render: (annotator) => (
        <span>
          <UserOutlined /> {annotator}
        </span>
      )
    },
    {
      title: 'Priority',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority) => (
        <Tag color={getPriorityColor(priority)}>
          {priority?.toUpperCase()}
        </Tag>
      )
    },
    {
      title: 'Submitted At',
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      render: (date) => new Date(date).toLocaleString()
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button
            icon={<EyeOutlined />}
            onClick={() => handleViewDetails(record.task_id)}
          >
            Review
          </Button>
        </Space>
      )
    }
  ];

  const historyColumns = [
    {
      title: 'Stage',
      dataIndex: 'from_stage',
      key: 'from_stage',
      render: (stage) => getStageLabel(stage)
    },
    {
      title: 'Action',
      dataIndex: 'to_stage',
      key: 'to_stage',
      render: (stage) => (
        <Tag color={stage.includes('approved') ? 'green' : stage.includes('rejected') ? 'red' : 'blue'}>
          {getStageLabel(stage)}
        </Tag>
      )
    },
    {
      title: 'By',
      dataIndex: 'changed_by',
      key: 'changed_by'
    },
    {
      title: 'At',
      dataIndex: 'changed_at',
      key: 'changed_at',
      render: (date) => new Date(date).toLocaleString()
    }
  ];

  const previousReviewsColumns = [
    {
      title: 'Reviewer',
      dataIndex: 'reviewer',
      key: 'reviewer'
    },
    {
      title: 'Stage',
      dataIndex: 'review_stage',
      key: 'review_stage'
    },
    {
      title: 'Action',
      dataIndex: 'action',
      key: 'action',
      render: (action) => (
        <Tag color={action === 'approved' ? 'green' : 'red'}>
          {action.toUpperCase()}
        </Tag>
      )
    },
    {
      title: 'Feedback',
      dataIndex: 'feedback',
      key: 'feedback',
      ellipsis: true
    }
  ];

  return (
    <Card
      title={`Review Queue - ${reviewStage.toUpperCase()}`}
      extra={
        <Select
          value={reviewStage}
          onChange={setReviewStage}
          style={{ width: 120 }}
        >
          <Option value="t1">T1 Reviews</Option>
          <Option value="t2">T2 Reviews</Option>
        </Select>
      }
    >
      <Table
        columns={columns}
        dataSource={reviews}
        rowKey="task_id"
        loading={loading}
        pagination={{
          total: reviews.length,
          pageSize: 10,
          showTotal: (total) => `${total} tasks awaiting review`
        }}
        scroll={{ x: 900 }}
      />

      {/* Review Details Modal */}
      <Modal
        title={`Review Task #${detailsModal.task}`}
        visible={detailsModal.visible}
        onCancel={() => setDetailsModal({ visible: false, task: null })}
        footer={[
          <Button
            key="approve"
            type="primary"
            icon={<CheckCircleOutlined />}
            onClick={() => handleApprove(detailsModal.task)}
          >
            Approve Task
          </Button>,
          <Button
            key="reject"
            danger
            icon={<CloseCircleOutlined />}
            onClick={() => {
              setActionModal({ visible: true, taskId: detailsModal.task, action: 'reject' });
            }}
          >
            Reject with Feedback
          </Button>,
          <Button
            key="close"
            onClick={() => setDetailsModal({ visible: false, task: null })}
          >
            Close
          </Button>
        ]}
        width={1000}
      >
        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          {/* Workflow History */}
          <Card title="Workflow History" size="small">
            <Table
              columns={historyColumns}
              dataSource={taskDetails?.history || []}
              rowKey="id"
              pagination={false}
              size="small"
              scroll={{ x: 600 }}
            />
          </Card>

          {/* Previous Reviews */}
          {taskDetails?.reviews && taskDetails.reviews.length > 0 && (
            <Card title="Previous Reviews" size="small">
              <Table
                columns={previousReviewsColumns}
                dataSource={taskDetails.reviews}
                rowKey="id"
                pagination={false}
                size="small"
                scroll={{ x: 600 }}
              />
            </Card>
          )}

          <div style={{ textAlign: 'center', color: '#666', padding: '20px' }}>
            <EyeOutlined style={{ fontSize: '32px', marginBottom: '8px' }} />
            <p>Review the task above and approve or reject with feedback</p>
          </div>
        </Space>
      </Modal>

      {/* Rejection Feedback Modal */}
      <Modal
        title="Reject Task with Feedback"
        visible={actionModal.visible}
        onOk={handleReject}
        onCancel={() => {
          setActionModal({ visible: false, taskId: null, action: null });
          setFeedback('');
        }}
        okText="Reject Task"
        okButtonProps={{ danger: true }}
      >
        <p>Please provide detailed feedback for rejection to help the annotator improve:</p>
        <TextArea
          rows={6}
          value={feedback}
          onChange={(e) => setFeedback(e.target.value)}
          placeholder="Describe what needs to be improved..."
        />
        <div style={{ marginTop: '12px', color: '#666', fontSize: '12px' }}>
          <ClockCircleOutlined /> This feedback will be visible to the annotator and in their performance metrics
        </div>
      </Modal>
    </Card>
  );
};

export default ReviewQueue;