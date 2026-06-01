from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                             QToolBar, QPushButton, QLabel, QMessageBox,
                             QFileDialog, QStatusBar)
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QIcon, QFont, QKeySequence, QAction

from app.ui.canvas.flow_canvas import FlowCanvas
from app.ui.panels.tool_panel import ToolPanel
from app.ui.panels.property_panel import PropertyPanel

class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("VisionFlow - 工业视觉框架")
        self.setGeometry(100, 100, 1600, 900)
        
        self.node_counter = 0
        self.dragging_tool = None
        
        self.init_ui()
        self.setup_connections()
    
    def init_ui(self):
        """初始化 UI"""
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 左侧：工具面板
        self.tool_panel = ToolPanel()
        main_layout.addWidget(self.tool_panel, 1)
        
        # 中间：流程图画布
        self.flow_canvas = FlowCanvas()
        main_layout.addWidget(self.flow_canvas, 3)
        
        # 右侧：属性面板
        self.property_panel = PropertyPanel()
        main_layout.addWidget(self.property_panel, 1)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 状态栏
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("就绪")
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # 新建按钮
        new_action = QAction("新建", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_project)
        toolbar.addAction(new_action)
        
        # 打开按钮
        open_action = QAction("打开", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_project)
        toolbar.addAction(open_action)
        
        # 保存按钮
        save_action = QAction("保存", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_project)
        toolbar.addAction(save_action)
        
        toolbar.addSeparator()
        
        # 运行按钮
        run_action = QAction("▶ 运行", self)
        run_action.triggered.connect(self.run_flow)
        toolbar.addAction(run_action)
        
        # 暂停按钮
        pause_action = QAction("⏸ 暂停", self)
        pause_action.triggered.connect(self.pause_flow)
        toolbar.addAction(pause_action)
        
        # 停止按钮
        stop_action = QAction("⏹ 停止", self)
        stop_action.triggered.connect(self.stop_flow)
        toolbar.addAction(stop_action)
        
        toolbar.addSeparator()
        
        # 缩放按钮
        zoom_in_action = QAction("放大", self)
        zoom_in_action.triggered.connect(self.flow_canvas.zoom_in)
        toolbar.addAction(zoom_in_action)
        
        zoom_out_action = QAction("缩小", self)
        zoom_out_action.triggered.connect(self.flow_canvas.zoom_out)
        toolbar.addAction(zoom_out_action)
        
        reset_zoom_action = QAction("重置", self)
        reset_zoom_action.triggered.connect(self.flow_canvas.reset_zoom)
        toolbar.addAction(reset_zoom_action)
        
        toolbar.addSeparator()
        
        # 清空按钮
        clear_action = QAction("清空", self)
        clear_action.triggered.connect(self.clear_canvas)
        toolbar.addAction(clear_action)
    
    def setup_connections(self):
        """建立信号连接"""
        # 工具选中
        self.tool_panel.tool_selected.connect(self.on_tool_selected)
        
        # 流程图事件
        self.flow_canvas.node_selected.connect(self.on_node_selected)
        self.flow_canvas.node_added.connect(self.on_node_added)
        self.flow_canvas.node_removed.connect(self.on_node_removed)
        
        # 属性修改
        self.property_panel.parameter_changed.connect(self.on_parameter_changed)
    
    def on_tool_selected(self, tool_name: str):
        """工具被选中"""
        self.dragging_tool = tool_name
        self.statusBar.showMessage(f"已选中工具: {tool_name}")
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        if self.dragging_tool:
            # 在流程图上创建节点
            pos = self.flow_canvas.mapFromGlobal(event.globalPos())
            scene_pos = self.flow_canvas.mapToScene(pos)
            
            if self.flow_canvas.geometry().contains(self.mapFromGlobal(event.globalPos())):
                self.add_node_to_canvas(self.dragging_tool, scene_pos)
    
    def add_node_to_canvas(self, tool_name: str, pos: QPointF):
        """添加节点到画布"""
        self.node_counter += 1
        node_id = f"{tool_name}_{self.node_counter}"
        
        self.flow_canvas.add_node(tool_name, node_id, pos)
        self.statusBar.showMessage(f"已添加节点: {node_id}")
    
    def on_node_selected(self, node_id: str):
        """节点被选中"""
        if node_id in self.flow_canvas.nodes:
            node_item = self.flow_canvas.nodes[node_id]
            self.property_panel.load_node(node_id, node_item.tool_name)
    
    def on_node_added(self, node_id: str, pos: QPointF):
        """节点被添加"""
        self.statusBar.showMessage(f"节点已添加: {node_id} at ({int(pos.x())}, {int(pos.y())})")
    
    def on_node_removed(self, node_id: str):
        """节点被移除"""
        self.property_panel.clear()
        self.statusBar.showMessage(f"节点已删除: {node_id}")
    
    def on_parameter_changed(self, node_id: str, param_name: str, value):
        """参数改变"""
        self.statusBar.showMessage(f"参数改变: {node_id}.{param_name} = {value}")
    
    def run_flow(self):
        """运行流程"""
        self.statusBar.showMessage("流程正在运行...")
        QMessageBox.information(self, "运行", "流程开始执行\n\n当前为 Demo 版本，仅展示 UI")
    
    def pause_flow(self):
        """暂停流程"""
        self.statusBar.showMessage("流程已暂停")
    
    def stop_flow(self):
        """停止流程"""
        self.statusBar.showMessage("流程已停止")
    
    def new_project(self):
        """新建项目"""
        self.flow_canvas.clear()
        self.property_panel.clear()
        self.node_counter = 0
        self.statusBar.showMessage("新建项目")
    
    def open_project(self):
        """打开项目"""
        file_path, _ = QFileDialog.getOpenFileName(self, "打开项目", "", "JSON Files (*.json)")
        if file_path:
            self.statusBar.showMessage(f"打开项目: {file_path}")
    
    def save_project(self):
        """保存项目"""
        file_path, _ = QFileDialog.getSaveFileName(self, "保存项目", "", "JSON Files (*.json)")
        if file_path:
            data = self.flow_canvas.get_node_data()
            self.statusBar.showMessage(f"项目已保存: {file_path}")
    
    def clear_canvas(self):
        """清空画布"""
        reply = QMessageBox.question(self, "确认", "确实要清空所有节点吗?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.flow_canvas.clear()
            self.property_panel.clear()
            self.statusBar.showMessage("画布已清空")
