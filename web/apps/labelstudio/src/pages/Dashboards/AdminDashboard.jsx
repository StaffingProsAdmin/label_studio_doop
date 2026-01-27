/**
 * AdminDashboard Component
 * Dashboard for superuser to manage entire system
 */

import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Button, message, Modal, Form, Input, Select } from 'antd';
import { 
  UserOutlined,
  ProjectOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  LineChartOutlined,
  TeamOutlined,
  TrophyOutlined,
  WarningOutlined
} from '@ant-design/icons';
import analyticsAPI from '../../services/analyticsAPI';
import rbacAPI from '../../services/rbacAPI';

export const AdminDashboard = () => {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [modalVisible, setModalVisible] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const data = await analyticsAPI.getAdminDashboard();
      setDashboard(data);
    } catch (error) {
      message.error('Failed to load dashboard');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateUser = async (values) => {
    try {
      await rbacAPI.createUser({
        email: values.email,
        username: values.username,
        password: values.password,
        role: values.role,
        first_name: values.first_name || '',
        last_name: values.last_name || '',
      });
      message.success('User created successfully');
      setModalVisible(false);
      form.resetFields();
      fetchDashboard();
    } catch (error) {
      message.error('Failed to create user');
      console.error(error);
    }
  };

  const recentUsersColumns = [
    {
      title: 'Username',
      dataIndex: 'username',
      key: 'username',
      render: (username) => (
        <span>
          <UserOutlined /> {username}
        </span>
      )
    },
    {
      title: 'Email',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      render: (role) => {
        const roleColors = {
          'Admin': 'red',
          'Project Manager': 'blue',
          'Team Lead': 'green',
          'Annotator': 'default',
        };
        return <span style={{ color: roleColors[role] || 'default' }}>{role}</span>;
      }
    },
    {
      title: 'Status',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (isActive) => (
        <span style={{ color: isActive ? '#52c41a' : '#ff4d4f' }}>
          {isActive ? 'Active' : 'Inactive'}
        </span>
      )
    },
  ];

  const systemHealthColumns = [
    {
      title: 'Metric',
      dataIndex: 'metric',
      key: 'metric',
    },
    {
      title: 'Value',
      dataIndex: 'value',
      key: 'value',
      render: (value, record) => {
        const color = record.status === 'good' ? '#52c41a' : record.status === 'warning' ? '#fa8c16' : '#ff4d4f';
        return <span style={{ color }}>{value}</span>;
      }
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => {
        const icon = status === 'good' ? <CheckCircleOutlined /> : status === 'warning' ? <WarningOutlined /> : <WarningOutlined />;
        const color = status === 'good' ? '#52c41a' : status === 'warning' ? '#fa8c16' : '#ff4d4f';
        return <span style={{ color }}>{icon} {status.toUpperCase()}</span>;
      }
    },
  ];

  if (loading) return <div>Loading dashboard...</div>;

  const systemHealthData = [
    { key: '1', metric: 'Active Users', value: dashboard?.active_users || 0, status: 'good' },
    { key: '2', metric: 'Total Projects', value: dashboard?.total_projects || 0, status: 'good' },
    { key: '3', metric: 'Tasks Completed', value: dashboard?.tasks_completed || 0, status: 'good' },
    { key: '4', metric: 'Pending Reviews', value: dashboard?.pending_reviews || 0, status: dashboard?.pending_reviews > 100 ? 'warning' : 'good' },
    { key: '5', metric: 'Avg Completion Time', value: `${dashboard?.avg_completion_time || 0} min`, status: dashboard?.avg_completion_time > 30 ? 'warning' : 'good' },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Row gutter={[16, 16]}>
        {/* User Statistics */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Users"
              value={dashboard?.total_users || 0}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Active Users"
              value={dashboard?.active_users || 0}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Total Projects"
              value={dashboard?.total_projects || 0}
              prefix={<ProjectOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="Tasks Completed"
              value={dashboard?.tasks_completed || 0}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Quick Actions */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card title="Quick Actions" extra={<TrophyOutlined />}>
            <Button 
              type="primary" 
              icon={<UserOutlined />}
              onClick={() => setModalVisible(true)}
              style={{ marginRight: '16px' }}
            >
              Create New User
            </Button>
            <Button 
              icon={<LineChartOutlined />}
              onClick={fetchDashboard}
            >
              Refresh Dashboard
            </Button>
          </Card>
        </Col>
      </Row>

      {/* System Health */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card title="System Health" extra={<ClockCircleOutlined />}>
            <Table
              columns={systemHealthColumns}
              dataSource={systemHealthData}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
      </Row>

      {/* Recent Users */}
      <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
        <Col span={24}>
          <Card title="Recent Users" extra={<TeamOutlined />}>
            <Table
              columns={recentUsersColumns}
              dataSource={dashboard?.recent_users || []}
              rowKey="id"
              pagination={{ pageSize: 5 }}
              size="small"
            />
          </Card>
        </Col>
      </Row>

      {/* Create User Modal */}
      <Modal
        title="Create New User"
        visible={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={[
          <Button key="cancel" onClick={() => setModalVisible(false)}>
            Cancel
          </Button>,
          <Button 
            key="submit" 
            type="primary" 
            onClick={() => form.submit()}
          >
            Create User
          </Button>,
        ]}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleCreateUser}
        >
          <Form.Item
            name="username"
            label="Username"
            rules={[{ required: true, message: 'Please enter username' }]}
          >
            <Input placeholder="Username" />
          </Form.Item>
          
          <Form.Item
            name="email"
            label="Email"
            rules={[
              { required: true, message: 'Please enter email' },
              { type: 'email', message: 'Please enter valid email' }
            ]}
          >
            <Input placeholder="Email" />
          </Form.Item>
          
          <Form.Item
            name="password"
            label="Password"
            rules={[
              { required: true, message: 'Please enter password' },
              { min: 8, message: 'Password must be at least 8 characters' }
            ]}
          >
            <Input.Password placeholder="Password" />
          </Form.Item>
          
          <Form.Item
            name="role"
            label="Role"
            rules={[{ required: true, message: 'Please select a role' }]}
          >
            <Select placeholder="Select role">
              <Select.Option value="annotator">Annotator</Select.Option>
              <Select.Option value="team_lead">Team Lead</Select.Option>
              <Select.Option value="project_manager">Project Manager</Select.Option>
              <Select.Option value="admin">Admin</Select.Option>
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default AdminDashboard;