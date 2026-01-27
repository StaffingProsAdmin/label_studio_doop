/**
 * CreateUserForm Component
 * Form to create a new user with role
 */

import React, { useState } from 'react';
import { Modal, Form, Input, Select, Button, Space, message } from 'antd';
import { UserOutlined, MailOutlined, PhoneOutlined } from '@ant-design/icons';
import rbacAPI from '../../services/rbacAPI';

const { Option } = Select;

export const CreateUserForm = ({ visible, onCancel, onSuccess }) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (values) => {
    setLoading(true);
    try {
      await rbacAPI.createUser(values);
      message.success('User created successfully');
      form.resetFields();
      onSuccess();
      onCancel();
    } catch (error) {
      message.error(`Failed to create user: ${error.response?.data?.detail || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      title="Create New User"
      visible={visible}
      onCancel={onCancel}
      footer={null}
      width={600}
    >
      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
        initialValues={{
          role: 'annotator',
          rate_type: 'hourly',
          availability: 'full-time'
        }}
      >
        <Form.Item
          name="first_name"
          label="First Name"
          rules={[{ required: true, message: 'Please enter first name' }]}
        >
          <Input prefix={<UserOutlined />} placeholder="Enter first name" />
        </Form.Item>

        <Form.Item
          name="last_name"
          label="Last Name"
          rules={[{ required: true, message: 'Please enter last name' }]}
        >
          <Input placeholder="Enter last name" />
        </Form.Item>

        <Form.Item
          name="email"
          label="Email"
          rules={[
            { required: true, message: 'Please enter email' },
            { type: 'email', message: 'Invalid email format' }
          ]}
        >
          <Input prefix={<MailOutlined />} placeholder="Enter email address" />
        </Form.Item>

        <Form.Item
          name="password"
          label="Password"
          rules={[{ required: true, message: 'Please enter password' }]}
        >
          <Input.Password placeholder="Enter password" />
        </Form.Item>

        <Form.Item
          name="role"
          label="Role"
          rules={[{ required: true, message: 'Please select a role' }]}
        >
          <Select placeholder="Select role">
            <Option value="annotator">Annotator</Option>
            <Option value="team_lead">Team Lead (T1 Reviewer)</Option>
            <Option value="project_manager">Project Manager (T2 Reviewer)</Option>
            <Option value="admin">Admin</Option>
          </Select>
        </Form.Item>

        <Form.Item
          name="skills"
          label="Skills"
          help="Select skills (multi-select)"
        >
          <Select mode="tags" placeholder="Add skills (e.g., LiDAR, Tracking)">
            <Option value="LiDAR">LiDAR</Option>
            <Option value="3D Annotation">3D Annotation</Option>
            <Option value="Tracking">Tracking</Option>
            <Option value="Segmentation">Segmentation</Option>
            <Option value="Classification">Classification</Option>
            <Option value="Detection">Detection</Option>
          </Select>
        </Form.Item>

        <Form.Item
          name="pay_rate"
          label="Pay Rate"
          rules={[{ required: true, message: 'Please enter pay rate' }]}
        >
          <Input type="number" placeholder="Enter pay rate (e.g., 25)" addonAfter="$" />
        </Form.Item>

        <Form.Item
          name="rate_type"
          label="Rate Type"
          rules={[{ required: true, message: 'Please select rate type' }]}
        >
          <Select>
            <Option value="hourly">Hourly Rate</Option>
            <Option value="fixed">Fixed Rate</Option>
          </Select>
        </Form.Item>

        <Form.Item
          name="availability"
          label="Availability"
          rules={[{ required: true, message: 'Please select availability' }]}
        >
          <Select>
            <Option value="full-time">Full-time</Option>
            <Option value="part-time">Part-time</Option>
            <Option value="freelance">Freelance</Option>
          </Select>
        </Form.Item>

        <Form.Item name="phone" label="Phone Number">
          <Input prefix={<PhoneOutlined />} placeholder="Enter phone number" />
        </Form.Item>

        <Form.Item name="location" label="Location">
          <Input placeholder="Enter location (e.g., USA, India)" />
        </Form.Item>

        <Form.Item name="notes" label="Notes">
          <Input.TextArea rows={3} placeholder="Additional notes about the user" />
        </Form.Item>

        <Form.Item>
          <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
            <Button onClick={onCancel}>Cancel</Button>
            <Button type="primary" htmlType="submit" loading={loading}>
              Create User
            </Button>
          </Space>
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default CreateUserForm;