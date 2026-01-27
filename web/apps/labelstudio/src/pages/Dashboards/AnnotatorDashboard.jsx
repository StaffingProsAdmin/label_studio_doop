/**
 * AnnotatorDashboard Component
 * Personal dashboard for annotators
 */

import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Tag, List, Avatar, message } from 'antd';
import { 
  CheckCircleOutlined, 
  ClockCircleOutlined, 
  SendOutlined,
  TrophyOutlined 
} from '@ant-design/icons';
import analyticsAPI from '../../services/analyticsAPI';

export const AnnotatorDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const data = await analyticsAPI.getAnnotatorDashboard();
      setDashboard(data);
    } catch (error) {
      message.error('Failed to load dashboard data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const feedbackColumns = [
    {
      title: 'Task',
      dataIndex: 'task_id',
      key: 'task_id',
      render: (taskId) => `Task #${taskId}`
    },
    {
      title: 'Stage',
      dataIndex: 'stage',
      key: 'stage',
      render: (stage) => (
        <Tag color={stage === 't1' ? 'blue' : 'orange'}>
          {stage === 't1' ? 'T1 Review' : 'T2 Review'}
        </Tag>
      )
    },
    {
      title: 'Reviewer',
      dataIndex: 'reviewer',
      key: 'reviewer'
    },
    {
      title: 'Feedback',
      dataIndex: 'feedback',
      key: 'feedback',
      ellipsis: true
    },
    {
      title: 'Date',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => new Date(date).toLocaleDateString()
    }
  ];

  if (loading) return <div>Loading dashboard...</div>;

  return (
    <div style={{ padding: '24px' }}>
      <Row gutter={[16, 16]}>
        {/* Task Statistics */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Tasks Completed"
              value={dashboard?.tasks_completed || 0}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Tasks In Queue"
              value={dashboard?.tasks_in_queue || 0}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Submitted for Review"
              value={dashboard?.tasks_submitted || 0}
              prefix={<SendOutlined />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Acceptance Rate"
              value={dashboard?.acceptance_rate || 0}
              suffix="%"
              prefix={<TrophyOutlined />}
              valueStyle={{ 
                color: (dashboard?.acceptance_rate || 0) >= 90 ? '#52c41a' : '#fa8c16' 
              }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        {/* Performance Metrics */}
        <Col xs={24} md={12}>
          <Card title="Performance Metrics" extra={<Tag color="blue">Personal</Tag>}>
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Avg Time per Task"
                  value={dashboard?.avg_time_per_task || 0}
                  suffix="min"
                  precision={1}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Tasks This Week"
                  value={0}
                  // Would need separate API for weekly stats
                  prefix={<CheckCircleOutlined />}
                />
              </Col>
            </Row>
          </Card>
        </Col>

        {/* Skills to Improve */}
        <Col xs={24} md={12}>
          <Card title="Skills to Improve">
            {dashboard?.skills_to_improve && dashboard.skills_to_improve.length > 0 ? (
              <List
                dataSource={dashboard.skills_to_improve}
                renderItem={(skill, index) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={<Avatar style={{ backgroundColor: '#f56a00' }}>{index + 1}</Avatar>}
                      title={skill}
                      description="Based on recent rejection feedback"
                    />
                  </List.Item>
                )}
              />
            ) : (
              <div style={{ textAlign: 'center', color: '#999', padding: '20px' }}>
                <TrophyOutlined style={{ fontSize: '32px', marginBottom: '8px' }} />
                <p>Great job! No skills need improvement</p>
              </div>
            )}
          </Card>
        </Col>
      </Row>

      {/* Recent Feedback */}
      <Row style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card title="Recent Rejection Feedback">
            {dashboard?.recent_feedback && dashboard.recent_feedback.length > 0 ? (
              <Table
                columns={feedbackColumns}
                dataSource={dashboard.recent_feedback}
                rowKey="task_id"
                pagination={{ pageSize: 5 }}
                size="small"
              />
            ) : (
              <div style={{ textAlign: 'center', color: '#999', padding: '40px' }}>
                <CheckCircleOutlined style={{ fontSize: '48px', marginBottom: '16px', color: '#52c41a' }} />
                <p style={{ fontSize: '16px' }}>No recent rejections - keep up the great work!</p>
              </div>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default AnnotatorDashboard;