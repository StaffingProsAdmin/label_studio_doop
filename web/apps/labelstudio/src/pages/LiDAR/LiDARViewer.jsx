/**
 * LiDAR Viewer Component
 * Advanced LiDAR point cloud visualization and annotation interface
 */

import React, { useState, useEffect, useRef } from 'react';
import { Card, Button, Select, Slider, Space, Tag, message, Spin } from 'antd';
import { 
  EyeOutlined, 
  EyeInvisibleOutlined,
  RotateLeftOutlined,
  ZoomInOutlined,
  ZoomOutOutlined,
  ExpandOutlined,
  CompressOutlined
} from '@ant-design/icons';
import * as THREE from 'three';
import lidarAPI from '../../services/lidarAPI';

const { Option } = Select;

const LiDARViewer = ({ filePath, onAnnotationChange }) => {
  // State
  const [loading, setLoading] = useState(false);
  const [pointCloudInfo, setPointCloudInfo] = useState(null);
  const [objectsDetected, setObjectsDetected] = useState([]);
  const [showGround, setShowGround] = useState(true);
  const [colormap, setColormap] = useState('jet');
  const [viewMode, setViewMode] = useState('3d'); // '3d', 'bev', 'front', 'side'
  const [pointSize, setPointSize] = useState(1.0);
  const [opacity, setOpacity] = useState(1.0);
  const [downsampleVoxelSize, setDownsampleVoxelSize] = useState(0.1);
  const [objectClasses, setObjectClasses] = useState([]);
  const [selectedObject, setSelectedObject] = useState(null);
  
  // Three.js refs
  const containerRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const rendererRef = useRef(null);
  const pointCloudRef = useRef(null);
  
  // Load object classes on mount
  useEffect(() => {
    loadObjectClasses();
  }, []);
  
  // Load point cloud info when file path changes
  useEffect(() => {
    if (filePath) {
      loadPointCloudInfo();
    }
  }, [filePath]);
  
  const loadObjectClasses = async () => {
    try {
      const response = await lidarAPI.getObjectClasses();
      if (response.success) {
        setObjectClasses(response.object_classes);
      }
    } catch (error) {
      console.error('Failed to load object classes:', error);
    }
  };
  
  const loadPointCloudInfo = async () => {
    try {
      setLoading(true);
      const response = await lidarAPI.getPointCloudInfo(filePath);
      if (response.success) {
        setPointCloudInfo(response);
        message.success(`Loaded ${response.num_points} points`);
      }
    } catch (error) {
      message.error('Failed to load point cloud info');
    } finally {
      setLoading(false);
    }
  };
  
  const handleProcessPointCloud = async () => {
    try {
      setLoading(true);
      const response = await lidarAPI.processPointCloud(filePath, {
        downsample: true,
        voxel_size: downsampleVoxelSize,
        remove_ground: !showGround,
        color_by: 'height',
        colormap: colormap
      });
      
      if (response.success) {
        message.success(`Processed ${response.num_points} points`);
      }
    } catch (error) {
      message.error('Failed to process point cloud');
    } finally {
      setLoading(false);
    }
  };
  
  const handleDetectObjects = async () => {
    try {
      setLoading(true);
      const response = await lidarAPI.detectObjects(filePath, 0.5, 10);
      
      if (response.success) {
        setObjectsDetected(response.bounding_boxes);
        message.success(`Detected ${response.objects_detected} objects`);
      }
    } catch (error) {
      message.error('Failed to detect objects');
    } finally {
      setLoading(false);
    }
  };
  
  const handleViewModeChange = (mode) => {
    setViewMode(mode);
    // Update camera position based on view mode
    if (cameraRef.current) {
      switch (mode) {
        case 'bev':
          cameraRef.current.position.set(0, 50, 0);
          cameraRef.current.lookAt(0, 0, 0);
          break;
        case 'front':
          cameraRef.current.position.set(0, 0, 50);
          cameraRef.current.lookAt(0, 0, 0);
          break;
        case 'side':
          cameraRef.current.position.set(50, 0, 0);
          cameraRef.current.lookAt(0, 0, 0);
          break;
        default:
          cameraRef.current.position.set(20, 20, 20);
          cameraRef.current.lookAt(0, 0, 0);
      }
    }
  };
  
  return (
    <div className="lidar-viewer" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Toolbar */}
      <Card size="small" style={{ marginBottom: 8 }}>
        <Space wrap>
          <Select
            value={viewMode}
            onChange={handleViewModeChange}
            style={{ width: 120 }}
          >
            <Option value="3d">3D View</Option>
            <Option value="bev">Bird's Eye</Option>
            <Option value="front">Front View</Option>
            <Option value="side">Side View</Option>
          </Select>
          
          <Button
            type="primary"
            onClick={handleProcessPointCloud}
            loading={loading}
          >
            Process
          </Button>
          
          <Button
            onClick={handleDetectObjects}
            loading={loading}
          >
            Detect Objects
          </Button>
          
          <Select
            value={colormap}
            onChange={setColormap}
            style={{ width: 120 }}
          >
            <Option value="jet">Jet</Option>
            <Option value="viridis">Viridis</Option>
            <Option value="plasma">Plasma</Option>
            <Option value="rainbow">Rainbow</Option>
            <Option value="gray">Gray</Option>
          </Select>
          
          <Button
            icon={showGround ? <EyeOutlined /> : <EyeInvisibleOutlined />}
            onClick={() => setShowGround(!showGround)}
          >
            {showGround ? 'Hide Ground' : 'Show Ground'}
          </Button>
        </Space>
      </Card>
      
      {/* Main Viewer */}
      <Card 
        style={{ flex: 1, display: 'flex', flexDirection: 'column' }}
        bodyStyle={{ flex: 1, padding: 0, position: 'relative' }}
      >
        {loading && (
          <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            background: 'rgba(255, 255, 255, 0.8)',
            zIndex: 1000
          }}>
            <Spin size="large" />
          </div>
        )}
        
        {/* Three.js Canvas Container */}
        <div
          ref={containerRef}
          style={{
            width: '100%',
            height: '100%',
            background: '#1a1a1a'
          }}
        />
        
        {/* Controls Panel */}
        <div style={{
          position: 'absolute',
          top: 16,
          right: 16,
          background: 'rgba(255, 255, 255, 0.95)',
          padding: 16,
          borderRadius: 8,
          boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
          width: 280
        }}>
          <h4 style={{ marginTop: 0, marginBottom: 12 }}>Point Cloud Controls</h4>
          
          <div style={{ marginBottom: 12 }}>
            <label style={{ display: 'block', marginBottom: 4, fontSize: 12, fontWeight: 500 }}>
              Point Size: {pointSize.toFixed(1)}
            </label>
            <Slider
              min={0.1}
              max={5.0}
              step={0.1}
              value={pointSize}
              onChange={setPointSize}
            />
          </div>
          
          <div style={{ marginBottom: 12 }}>
            <label style={{ display: 'block', marginBottom: 4, fontSize: 12, fontWeight: 500 }}>
              Opacity: {opacity.toFixed(2)}
            </label>
            <Slider
              min={0.1}
              max={1.0}
              step={0.05}
              value={opacity}
              onChange={setOpacity}
            />
          </div>
          
          <div style={{ marginBottom: 12 }}>
            <label style={{ display: 'block', marginBottom: 4, fontSize: 12, fontWeight: 500 }}>
              Voxel Size (Downsampling): {downsampleVoxelSize.toFixed(2)}
            </label>
            <Slider
              min={0.01}
              max={1.0}
              step={0.01}
              value={downsampleVoxelSize}
              onChange={setDownsampleVoxelSize}
            />
          </div>
        </div>
        
        {/* Info Panel */}
        {pointCloudInfo && (
          <div style={{
            position: 'absolute',
            bottom: 16,
            left: 16,
            background: 'rgba(255, 255, 255, 0.95)',
            padding: 12,
            borderRadius: 8,
            boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
            fontSize: 12
          }}>
            <div><strong>Points:</strong> {pointCloudInfo.num_points.toLocaleString()}</div>
            {pointCloudInfo.bounds && (
              <>
                <div><strong>Min:</strong> [{pointCloudInfo.bounds.min.map(v => v.toFixed(2)).join(', ')}]</div>
                <div><strong>Max:</strong> [{pointCloudInfo.bounds.max.map(v => v.toFixed(2)).join(', ')}]</div>
              </>
            )}
            {objectsDetected.length > 0 && (
              <div style={{ marginTop: 4 }}>
                <Tag color="blue">Objects: {objectsDetected.length}</Tag>
              </div>
            )}
          </div>
        )}
      </Card>
      
      {/* Detected Objects Panel */}
      {objectsDetected.length > 0 && (
        <Card 
          size="small" 
          style={{ marginTop: 8, maxHeight: 200, overflowY: 'auto' }}
          title="Detected Objects"
        >
          <Space direction="vertical" style={{ width: '100%' }} size={4}>
            {objectsDetected.map((obj, index) => (
              <Card 
                key={obj.cluster_id || index}
                size="small"
                style={{ 
                  cursor: 'pointer',
                  border: selectedObject === index ? '2px solid #1890ff' : '1px solid #d9d9d9'
                }}
                onClick={() => setSelectedObject(index)}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>
                    <strong>Object {index + 1}</strong>
                    <Tag style={{ marginLeft: 8 }}>{obj.num_points} pts</Tag>
                  </span>
                  <Select
                    size="small"
                    placeholder="Class"
                    style={{ width: 120 }}
                    defaultValue="Vehicle"
                    onChange={(value) => {
                      if (onAnnotationChange) {
                        onAnnotationChange(obj, value);
                      }
                    }}
                  >
                    {objectClasses.map(cls => (
                      <Option key={cls} value={cls}>{cls}</Option>
                    ))}
                  </Select>
                </div>
              </Card>
            ))}
          </Space>
        </Card>
      )}
    </div>
  );
};

export default LiDARViewer;