/**
 * ProjectManagerDashboard Component
 * Dashboard for Project Managers (T2 Reviewers)
 */

import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Progress, Tag, Select, message } from 'antd';
import { 
  FolderOutlined, 
  CheckCircleOutlined, 
  ClockCircleOutlined,
  DollarOutlined,
  TrophyOutlined,
  UserOutlined,
  ProjectOutlined
} from '@ant-design/icons';
import analyticsAPI from '../../services/analyticsAPI';

const { Option } = Select;

export const ProjectManagerDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedProject, setSelectedProject] = useState(null);

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const data = await analyticsAPI.getProjectManagerDashboard();
      setDashboard(data);
    } catch (error) {
      message.error('Failed to load dashboard');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const teamPerformanceColumns = [
    {
      title: 'Team Member',
      dataIndex: 'username',
      key: 'username',
      render: (username) => (
        <span>
          <UserOutlined /> {username}
        </span>
      )
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role) => (
        <Tag color={
          role === 'annotator' ? 'green' :
          role === 'team_lead' ? 'blue' :
          role === 'project_manager' ? 'orange' : 'red'
        }>
          {role}
        </Tag>
      )
    },
    {
      title: 'Tasks Completed',
      dataIndex: 'tasks_completed',
      key: 'tasks_completed',
      sorter: (a, b) => a.tasks_completed - b.tasks_completed
    },
    {
      title: 'Acceptance Rate',
      dataIndex: 'acceptance_rate',
      key: 'acceptance_rate',
      render: (rate) => (
        <Progress
          percent={rate || 0}
          status={rate >= 90 ? 'success' : rate >= 70 ? 'normal' : 'exception'}
          size="small"
        />
      ),
      sorter: (a, b) => a.acceptance_rate - b.acceptance_rate
    },
    {
      title: 'Rejections',
      dataIndex: 'rejections',
      key: 'rejections',
      render: (rejections) => (
        <Tag color={rejections > 5 ? 'red' : rejections > 2 ? 'orange' : 'green'}>
          {rejections}
        </Tag>
      ),
      sorter: (a, b) => a.rejections - b.rejections
    }
  ];

  if (loading) return <div>Loading dashboard...</div>;

  return (
    <div style={{ padding: '24px' }}>
      {/* Project Selector */}
      <Row gutter={[16, 16]}>
        <Col span={24}>
          <Card>
            <Select
              style={{ width: '100%', marginBottom: '16px' }}
              placeholder="Select Project"
              value={selectedProject}
              onChange={setSelectedProject}
              showSearch
              filterOption={(input, option) =>
                option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
              }
            >
              {dashboard?.projects?.map(project => (
                <Option key={project.id} value={project.id}>
                  <ProjectOutlined /> {project.title}
                </Option>
              ))}
            </Select>
          </Card>
        </Col>
      </Row>

      {/* Task Statistics */}
      <Row gutter={[16, 16]} style={{ marginTop: '16px' }}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Tasks"
              value={dashboard?.total_tasks || 0}
              prefix={<FolderOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Completed"
              value={dashboard?.completed_tasks || 0}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="In Progress"
              value={dashboard?.tasks_in_progress || 0}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Active Projects"
              value={dashboard?.projects_count || 0}
              prefix={<ProjectOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Quality Metrics */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col xs={24} md={8}>
          <Card title="T1 Acceptance Rate">
            <Progress
              type="circle"
              percent={dashboard?.t1_acceptance_rate || 0}
              status={dashboard?.t1_acceptance_rate >= 90 ? 'success' : 'normal'}
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
          </Card>
        </Col>

        <Col xs={24} md={8}>
          <Card title="T2 Acceptance Rate">
            <Progress
              type="circle"
              percent={dashboard?.t2_acceptance_rate || 0}
              status={dashboard?.t2_acceptance_rate >= 90 ? 'success' : 'normal'}
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
          </Card>
        </Col>

        <Col xs={24} md={8}>
          <Card title="Overall Acceptance">
            <Progress
              type="circle"
              percent={dashboard?.overall_acceptance_rate || 0}
              status={dashboard?.overall_acceptance_rate >= 90 ? 'success' : 'normal'}
              strokeColor={{
                '0%': '#108ee9',
                '100%': '#87d068',
              }}
            />
          </Card>
        </Col>
      </Row>

      {/* Velocity Metrics */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col xs={24} md={12}>
          <Card title="Velocity">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Tasks per Day"
                  value={dashboard?.tasks_per_day || 0}
                  precision={1}
                  prefix={<TrophyOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Avg Turnaround"
                  value={dashboard?.avg_turnaround_time || 0}
                  suffix="hrs"
                  precision={1}
                  prefix={<ClockCircleOutlined />}
                />
              </Col>
            </Row>
          </Card>
        </Col>

        <Col xs={24} md={12}>
          <Card title="Cost Tracking">
            <Row gutter={16}>
              <Col span={12}>
                <Statistic
                  title="Total Hours"
                  value={dashboard?.total_hours || 0}
                  precision={1}
                  prefix={<ClockCircleOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Total Cost"
                  value={dashboard?.total_cost || 0}
                  precision={2}
                  prefix={<DollarOutlined />}
                  valueStyle={{ color: '#52c41a' }}
                />
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>

      {/* Team Performance */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card 
            title="Team Performance" 
            extra={<Tag color="blue">All Members</Tag>}
          >
            <Table
              columns={teamPerformanceColumns}
              dataSource={dashboard?.team_performance || []}
              rowKey="username"
              pagination={{ pageSize: 10 }}
              size="small"
              scroll={{ x: 800 }}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default ProjectManagerDashboard;