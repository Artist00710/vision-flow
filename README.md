# VisionFlow - 工业视觉框架

基于 OpenCV 和 PyQt6 的工业视觉处理框架，类似 VisionPro 的设计。

## 功能特性

- 🎨 **流程图编辑**：拖拽节点、连接工具形成处理流程
- 🛠 **视觉工具库**：20+ 常用图像处理工具
- ⚙️ **参数编辑**：图形化编辑每个节点的参数
- 🎬 **实时预览**：运行时实时显示处理结果
- 💾 **项目管理**：保存/加载工程配置
- 🔌 **插件系统**：支持自定义工具扩展

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
python run.py
```

## 项目结构

```
vision-flow/
├── app/
│   ├── ui/                  # UI 层
│   │   ├── main_window.py
│   │   ├── canvas/
│   │   │   └── flow_canvas.py
│   │   └── panels/
│   │       ├── tool_panel.py
│   │       └── property_panel.py
│   ├── core/               # 核心业务逻辑
│   ├── tools/              # 视觉工具库
│   ├── models/             # 数据模型
│   ├── utils/              # 工具函数
│   └── main.py
├── tests/                  # 单元测试
├── resources/              # 资源文件
├── docs/                   # 文档
├── run.py                  # 入口脚本
├── requirements.txt        # 依赖清单
└── README.md
```

## 使用教程

### 基本工作流程

1. **选择工具** - 从左侧工具库选择所需工具
2. **添加节点** - 在中央画布上添加节点
3. **连接节点** - 从输出端口连接到下一个节点的输入端口
4. **编辑参数** - 在右侧面板编辑节点参数
5. **运行流程** - 点击工具栏的"运行"按钮执行流程

### 工具库

- **IO 工具**：图像读取、相机捕获、图像保存、视频输出
- **预处理**：高斯模糊、二值化、形态学、降噪、直方图
- **分割**：色彩分割、边缘检测、轮廓检测、分水岭分割
- **检测**：Blob 检测、角点检测、圆形检测、直线检测、特征匹配
- **测量**：面积测量、距离测量、角度测量、形状描述
- **滤波**：高斯滤波、双边滤波、中值滤波、拉普拉斯滤波
- **变换**：旋转、缩放、透视变换、仿射变换、扭曲
- **逻辑**：条件判断、循环、合并、分支

## 开发指南

### 创建新工具

所有工具需要继承 `BaseTool` 类：

```python
from app.tools.base_tool import BaseTool, ToolParameter

class MyTool(BaseTool):
    tool_name = "我的工具"
    tool_category = "preprocessing"
    inputs = ["image"]
    outputs = ["image"]
    parameters = [
        ToolParameter("param1", "int", 5, 1, 10),
    ]
    
    def execute(self, image, **kwargs):
        # 处理逻辑
        return {"image": result}
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
