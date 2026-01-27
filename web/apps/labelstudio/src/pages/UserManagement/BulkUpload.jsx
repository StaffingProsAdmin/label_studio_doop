/**
 * BulkUpload Component
 * CSV bulk upload form for users
 */

import React, { useState } from 'react';
import { Modal, Upload, Button, Alert, Table, Space, message } from 'antd';
import { UploadOutlined, DownloadOutlined } from '@ant-design/icons';
import rbacAPI from '../../services/rbacAPI';

const { Dragger } = Upload;

export const BulkUpload = ({ visible, onCancel, onSuccess }) => {
  const [fileList, setFileList] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [previewData, setPreviewData] = useState(null);
  const [uploadResult, setUploadResult] = useState(null);

  const handleFileChange = ({ fileList }) => {
    setFileList(fileList.slice(-1)); // Only keep last file
  };

  const parseCSV = (file) => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const text = e.target.result;
        const lines = text.split('\n').filter(line => line.trim());
        
        if (lines.length < 2) {
          reject(new Error('CSV file is empty or has no data'));
          return;
        }

        const headers = lines[0].split(',').map(h => h.trim());
        const data = lines.slice(1).map(line => {
          const values = line.split(',');
          const obj = {};
          headers.forEach((header, index) => {
            obj[header] = values[index] ? values[index].trim() : '';
          });
          return obj;
        });

        // Validate required fields
        const requiredFields = ['name', 'email', 'role'];
        const missingFields = requiredFields.filter(field => !headers.includes(field));
        
        if (missingFields.length > 0) {
          reject(new Error(`Missing required columns: ${missingFields.join(', ')}`));
          return;
        }

        resolve({ headers, data });
      };
      reader.onerror = reject;
      reader.readAsText(file);
    });
  };

  const handlePreview = async () => {
    if (fileList.length === 0) {
      message.warning('Please select a CSV file first');
      return;
    }

    try {
      const file = fileList[0].originFileObj;
      const { headers, data } = await parseCSV(file);
      
      setPreviewData({
        headers,
        data,
        totalRows: data.length
      });
    } catch (error) {
      message.error(`Failed to parse CSV: ${error.message}`);
    }
  };

  const handleUpload = async () => {
    if (fileList.length === 0) {
      message.warning('Please select a CSV file first');
      return;
    }

    setUploading(true);
    try {
      const file = fileList[0].originFileObj;
      const response = await rbacAPI.bulkUploadUsers(file);
      
      setUploadResult({
        success: true,
        created: response.created_count || 0,
        failed: response.failed_count || 0,
        errors: response.errors || []
      });
      
      message.success(`Import completed: ${response.created_count || 0} users created`);
      
      if (onSuccess) onSuccess();
    } catch (error) {
      const errorData = error.response?.data;
      setUploadResult({
        success: false,
        created: 0,
        failed: errorData?.failed_count || 0,
        errors: errorData?.errors || [error.message]
      });
      message.error(`Upload failed: ${error.response?.data?.detail || error.message}`);
    } finally {
      setUploading(false);
    }
  };

  const downloadTemplate = () => {
    const template = `name,email,role,skills,pay_rate,rate_type,availability,phone,location,notes
John Doe,john@example.com,annotator,"LiDAR,Tracking",25,hourly,full-time,+1234567890,USA,Sample annotator
Jane Smith,jane@example.com,team_lead,"LiDAR,Segmentation",35,hourly,part-time,+0987654321,India,Sample team lead`;

    const blob = new Blob([template], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'users_upload_template.csv';
    a.click();
    URL.revokeObjectURL(url);
  };

  const columns = [
    { title: 'Name', dataIndex: 'name', key: 'name' },
    { title: 'Email', dataIndex: 'email', key: 'email' },
    { title: 'Role', dataIndex: 'role', key: 'role' },
    { title: 'Skills', dataIndex: 'skills', key: 'skills' },
    { title: 'Pay Rate', dataIndex: 'pay_rate', key: 'pay_rate' },
    { title: 'Rate Type', dataIndex: 'rate_type', key: 'rate_type' },
    { title: 'Availability', dataIndex: 'availability', key: 'availability' },
    { title: 'Phone', dataIndex: 'phone', key: 'phone' },
    { title: 'Location', dataIndex: 'location', key: 'location' },
  ];

  return (
    <Modal
      title="Bulk Upload Users from CSV"
      visible={visible}
      onCancel={onCancel}
      width={900}
      footer={null}
    >
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        <Alert
          message="CSV Format"
          description="Download the template below and fill it with your user data. Required fields: name, email, role."
          type="info"
          showIcon
          action={
            <Button icon={<DownloadOutlined />} onClick={downloadTemplate} type="primary" size="small">
              Download Template
            </Button>
          }
        />

        <Dragger
          fileList={fileList}
          onChange={handleFileChange}
          beforeUpload={() => false} // Prevent auto upload
          accept=".csv"
          multiple={false}
        >
          <p className="ant-upload-drag-icon">
            <UploadOutlined />
          </p>
          <p className="ant-upload-text">Click or drag CSV file to this area to upload</p>
          <p className="ant-upload-hint">Support for CSV files only. Max file size: 5MB</p>
        </Dragger>

        {previewData && (
          <div>
            <Alert
              message={`Preview: ${previewData.totalRows} rows found`}
              type="success"
              showIcon
              style={{ marginBottom: 16 }}
            />
            <Table
              columns={columns}
              dataSource={previewData.data}
              rowKey={(record, index) => index}
              pagination={{ pageSize: 5 }}
              scroll={{ y: 300 }}
              size="small"
            />
          </div>
        )}

        {uploadResult && (
          <Alert
            message={uploadResult.success ? 'Upload Successful' : 'Upload Failed'}
            description={
              <div>
                <p>Created: {uploadResult.created} users</p>
                <p>Failed: {uploadResult.failed} rows</p>
                {uploadResult.errors.length > 0 && (
                  <div>
                    <strong>Errors:</strong>
                    <ul>
                      {uploadResult.errors.map((error, idx) => (
                        <li key={idx}>{error}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            }
            type={uploadResult.success ? 'success' : 'error'}
            showIcon
          />
        )}

        <Space>
          {!previewData && (
            <Button onClick={handlePreview} disabled={fileList.length === 0}>
              Preview CSV
            </Button>
          )}
          {!uploadResult && (
            <Button
              type="primary"
              onClick={handleUpload}
              disabled={fileList.length === 0 || uploading}
              loading={uploading}
            >
              Upload Users
            </Button>
          )}
          <Button onClick={onCancel}>Close</Button>
          <Button onClick={() => {
            setFileList([]);
            setPreviewData(null);
            setUploadResult(null);
          }}>
            Reset
          </Button>
        </Space>
      </Space>
    </Modal>
  );
};

export default BulkUpload;