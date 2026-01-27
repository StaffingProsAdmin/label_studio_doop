/**
 * UserList Component
 * Main user management page with list, search, and actions
 */

import React, { useState, useEffect } from 'react';
import { Table, Button, Space, Tag, Input, Select, Card, message } from 'antd';
import { PlusOutlined, UploadOutlined, SearchOutlined, UserSwitchOutlined } from '@ant-design/icons';
import rbacAPI from '../../services/rbacAPI';
import CreateUserForm from './CreateUserForm';
import BulkUpload from './BulkUpload';

const { Option } = Select;

export const UserList = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showAllUsers, setShowAllUsers] = useState(false); // Toggle for Free Pool vs All Users
  const [filters, setFilters] = useState({
    role: null,
    availability: null
  });
  const [searchText, setSearchText] = useState('');
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [uploadModalVisible, setUploadModalVisible] = useState(false);
  const [selectedUsers, setSelectedUsers] = useState([]);

  useEffect(() => {
    fetchUsers();
  }, [filters, showAllUsers]); // Refresh when showAllUsers toggle changes

  const fetchUsers = async () => {
    setLoading(true);
    try {
      let data;
      
      // Use Free Pool API (available users) by default
      if (showAllUsers) {
        // Show all users (original behavior)
        if (filters.role) {
          data = await rbacAPI.getUsersByRole(filters.role);
        } else {
          data = await rbacAPI.getAllUsers();
        }
      } else {
        // Show Free Pool (available users) by default
        if (filters.role || filters.availability) {
          data = await rbacAPI.getFreePoolUsers(filters);
        } else {
          data = await rbacAPI.getFreePoolUsers();
        }
      }
      
      setUsers(Array.isArray(data) ? data : data.results || []);
    } catch (error) {
      message.error('Failed to load users');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleChangeRole = async (userId, newRole) => {
    try {
      await rbacAPI.changeUserRole(userId, newRole);
      message.success('Role changed successfully');
      fetchUsers();
    } catch (error) {
      message.error(`Failed to change role: ${error.response?.data?.detail || error.message}`);
    }
  };

  const getRoleColor = (role) => {
    const colors = {
      admin: 'red',
      project_manager: 'orange',
      team_lead: 'blue',
      annotator: 'green'
    };
    return colors[role] || 'default';
  };

  const getRoleLabel = (role) => {
    const labels = {
      admin: 'Admin',
      project_manager: 'Project Manager',
      team_lead: 'Team Lead (T1)',
      annotator: 'Annotator'
    };
    return labels[role] || role;
  };

  const columns = [
    {
      title: 'User',
      key: 'user',
      render: (_, record) => (
        <Space direction="vertical" size={0}>
          <strong>{record.first_name} {record.last_name}</strong>
          <span style={{ fontSize: '12px', color: '#888' }}>{record.email}</span>
        </Space>
      )
    },
    {
      title: 'Role',
      dataIndex: 'role',
      key: 'role',
      filters: [
        { text: 'Admin', value: 'admin' },
        { text: 'Project Manager', value: 'project_manager' },
        { text: 'Team Lead', value: 'team_lead' },
        { text: 'Annotator', value: 'annotator' }
      ],
      render: (role, record) => (
        <Select
          value={role}
          onChange={(newRole) => handleChangeRole(record.id, newRole)}
          style={{ width: 180 }}
          size="small"
        >
          <Option value="annotator">Annotator</Option>
          <Option value="team_lead">Team Lead</Option>
          <Option value="project_manager">Project Manager</Option>
          <Option value="admin">Admin</Option>
        </Select>
      )
    },
    {
      title: 'Skills',
      dataIndex: 'skills',
      key: 'skills',
      render: (skills) => (
        <Space wrap>
          {Array.isArray(skills) && skills.map(skill => (
            <Tag key={skill} color="blue">{skill}</Tag>
          ))}
        </Space>
      )
    },
    {
      title: 'Pay Rate',
      key: 'pay_rate',
      render: (_, record) => (
        <Space direction="vertical" size={0}>
          <span>${record.pay_rate}</span>
          <Tag size="small">{record.rate_type}</Tag>
        </Space>
      )
    },
    {
      title: 'Availability',
      dataIndex: 'availability',
      key: 'availability',
      filters: [
        { text: 'Full-time', value: 'full-time' },
        { text: 'Part-time', value: 'part-time' },
        { text: 'Freelance', value: 'freelance' }
      ],
      render: (availability) => {
        const colors = {
          'full-time': 'green',
          'part-time': 'blue',
          'freelance': 'orange'
        };
        return <Tag color={colors[availability]}>{availability}</Tag>;
      }
    },
    {
      title: 'Location',
      dataIndex: 'location',
      key: 'location'
    },
    {
      title: 'Phone',
      dataIndex: 'phone',
      key: 'phone'
    }
  ];

  const filteredUsers = users.filter(user => {
    if (!searchText) return true;
    const searchLower = searchText.toLowerCase();
    return (
      user.first_name?.toLowerCase().includes(searchLower) ||
      user.last_name?.toLowerCase().includes(searchLower) ||
      user.email?.toLowerCase().includes(searchLower)
    );
  });

  const rowSelection = {
    selectedRowKeys: selectedUsers,
    onChange: setSelectedUsers,
    getCheckboxProps: (record) => ({
      disabled: record.role === 'admin' // Prevent selecting admin users
    })
  };

  return (
    <Card
      title={
        <Space>
          <span>User Management</span>
          <span style={{ fontSize: '14px', color: '#666', marginLeft: '8px' }}>
            {showAllUsers ? 'All Users' : 'Free Pool (Available)'}
            <Switch
              checked={!showAllUsers}
              onChange={(checked) => setShowAllUsers(!checked)}
              style={{ marginLeft: '8px' }}
            />
          </span>
        </Space>
      }
      extra={
        <Space>
          <Button
            icon={<UploadOutlined />}
            onClick={() => setUploadModalVisible(true)}
          >
            Bulk Upload
          </Button>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => setCreateModalVisible(true)}
          >
            Create User
          </Button>
        </Space>
      }
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        <Space>
          <Input
            placeholder="Search by name or email"
            prefix={<SearchOutlined />}
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{ width: 300 }}
            allowClear
          />
          <Select
            placeholder="Filter by role"
            value={filters.role}
            onChange={(role) => setFilters({ ...filters, role })}
            style={{ width: 180 }}
            allowClear
          >
            <Option value="annotator">Annotator</Option>
            <Option value="team_lead">Team Lead</Option>
            <Option value="project_manager">Project Manager</Option>
            <Option value="admin">Admin</Option>
          </Select>
          <Select
            placeholder="Filter by availability"
            value={filters.availability}
            onChange={(availability) => setFilters({ ...filters, availability })}
            style={{ width: 180 }}
            allowClear
          >
            <Option value="full-time">Full-time</Option>
            <Option value="part-time">Part-time</Option>
            <Option value="freelance">Freelance</Option>
          </Select>
        </Space>

        <Table
          columns={columns}
          dataSource={filteredUsers}
          rowKey="id"
          loading={loading}
          rowSelection={rowSelection}
          pagination={{
            total: filteredUsers.length,
            pageSize: 10,
            showSizeChanger: true,
            showTotal: (total) => `${total} users`
          }}
          scroll={{ x: 1200 }}
        />
      </Space>

      <CreateUserForm
        visible={createModalVisible}
        onCancel={() => setCreateModalVisible(false)}
        onSuccess={fetchUsers}
      />

      <BulkUpload
        visible={uploadModalVisible}
        onCancel={() => setUploadModalVisible(false)}
        onSuccess={fetchUsers}
      />
    </Card>
  );
};

export default UserList;