/**
 * TeamLeadDashboard Component
 * Dashboard for Team Lead (T1 Reviewers)
 */

import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Progress, Tag, message } from 'antd';
import { 
  EyeOutlined, 
  CloseCircleOutlined, 
  ClockCircleOutlined,
  TrophyOutlined,
  UserOutlined
} from '@ant-design/icons';
import analyticsAPI from '../../services/analyticsAPI';

export const TeamLeadDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const data = await analyticsAPI.getTeamLeadDashboard();
      setDashboard(data);
    } catch (error) {
      message.error('Failed to load dashboard');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const topAnnotatorsColumns = [
    {
      title: 'Annotator',
      dataIndex: 'username',
      key: 'username',
      render: (username) => (
        <span>
          <UserOutlined /> {username}
        </span>
      )
    },
    {
      title: 'Tasks Completed',
      dataIndex: 'tasks_completed',
      key: 'tasks_completed',
      sorter: (a, b) => a.tasks_completed - b.tasks_completed,
      defaultSortOrder: 'descend'
    },
    {
      title: 'Acceptance Rate',
      dataIndex: 'acceptance_rate',
      key: 'acceptance_rate',
      render: (rate) => (
        <div>
          <Progress
            percent={rate || 0}
            status={rate >= 90 ? 'success' : rate >= 70 ? 'normal' : 'exception'}
            size="small"
          />
          <span style={{ marginLeft: 8 }}>{rate?.toFixed(1)}%</span>
        </div>
      ),
      sorter: (a, b) => a.acceptance_rate - b.acceptance_rate,
      defaultSortOrder: 'descend'
    },
    {
      title: 'Avg Time',
      dataIndex: 'avg_time',
      key: 'avg_time',
      render: (time) => `${time?.toFixed(1)} min`,
      sorter: (a, b) => a.avg_time - b.avg_time
    }
  ];

  if (loading) return <div>Loading dashboard...</div>;

  return (
    <div style={{ padding: '24px' }}>
      <Row gutter={[16, 16]}>
        {/* Review Queue Statistics */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Pending Reviews"
              value={dashboard?.pending_reviews || 0}
              prefix={<EyeOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Avg Review Time"
              value={dashboard?.avg_review_time || 0}
              suffix="min"
              prefix={<ClockCircleOutlined />}
              precision={1}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Rejection Rate"
              value={dashboard?.rejection_rate || 0}
              suffix="%"
              prefix={<CloseCircleOutlined />}
              precision={1}
              valueStyle={{ 
                color: (dashboard?.rejection_rate || 0) <= 10 ? '#52c41a' : '#fa8c16' 
              }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Rejections"
              value={dashboard?.tasks_rejected || 0}
              prefix={<CloseCircleOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Top Annotators */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card 
            title="Top Annotators" 
            extra={<Tag color="blue">Your Team</Tag>}
          >
            <Table
              columns={topAnnotatorsColumns}
              dataSource={dashboard?.top_annotators || []}
              rowKey="username"
              pagination={{ pageSize: 5 }}
              size="small"
            />
          </Card>
        </Col>
      </Row>

      {/* Review Metrics */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col xs={24} md={12}>
          <Card title="Review Quality">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Reviews This Week"
                  value={0}
                  // Would need separate API
                  prefix={<EyeOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Avg Rejection Rate"
                  value={dashboard?.rejection_rate || 0}
                  suffix="%"
                  precision={1}
                  prefix={<TrophyOutlined />}
                />
              </Col>
            </Row>
          </Card>
        </Col>

        <Col xs={24} md={12}>
          <Card title="Review Efficiency">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Reviews per Hour"
                  value={(60 / (dashboard?.avg_review_time || 10)).toFixed(1)}
                  prefix={<TrophyOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Queue Backlog"
                  value={dashboard?.pending_reviews || 0}
                  suffix="tasks"
                  prefix={<EyeOutlined />}
                />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default TeamLeadDashboard;