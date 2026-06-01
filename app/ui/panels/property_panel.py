from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QGroupBox, QLabel, 
                             QSpinBox, QDoubleSpinBox, QComboBox, QSlider,
                             QCheckBox, QLineEdit, QPushButton)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

class PropertyPanel(QWidget):
    """属性编辑面板"""
    
    parameter_changed = pyqtSignal(str, str, object)  # node_id, param_name, value
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.current_node_id = None
        self.param_widgets = {}
        
        self.init_ui()
    
    def init_ui(self):
        """初始化 UI"""
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)
        
        # 节点信息组
        self.info_group = QGroupBox("节点信息")
        info_layout = QVBoxLayout()
        
        self.node_id_label = QLabel("节点ID: -")
        self.tool_name_label = QLabel("工具: -")
        
        info_layout.addWidget(self.node_id_label)
        info_layout.addWidget(self.tool_name_label)
        self.info_group.setLayout(info_layout)
        self.layout.addWidget(self.info_group)
        
        # 参数编辑组
        self.param_group = QGroupBox("参数编辑")
        self.param_layout = QVBoxLayout()
        self.param_group.setLayout(self.param_layout)
        self.layout.addWidget(self.param_group)
        
        self.layout.addStretch()
    
    def load_node(self, node_id: str, tool_name: str, parameters: dict = None):
        """加载节点信息"""
        self.current_node_id = node_id
        
        # 更新信息
        self.node_id_label.setText(f"节点ID: {node_id}")
        self.tool_name_label.setText(f"工具: {tool_name}")
        
        # 清空之前的参数控件
        for widget in self.param_widgets.values():
            self.param_layout.removeWidget(widget)
            widget.deleteLater()
        self.param_widgets.clear()
        
        # 添加参数控件（示例参数）
        if parameters:
            self.add_parameters(parameters)
        else:
            self.add_default_parameters()
    
    def add_default_parameters(self):
        """添加默认参数（演示用）"""
        self.add_parameter("blur_kernel", "高斯模糊核���小", "int", 5, 3, 15)
        self.add_parameter("threshold_value", "阈值", "int", 127, 0, 255)
        self.add_parameter("sigma", "标准差", "float", 1.0, 0.1, 5.0)
        self.add_parameter("enable_preview", "启用预览", "bool", True)
        self.add_parameter("method", "方法", "select", "gaussian", options=["gaussian", "bilateral", "median"])
    
    def add_parameters(self, parameters: dict):
        """添加参数控件"""
        for param_name, param_info in parameters.items():
            param_type = param_info.get("type", "string")
            default_value = param_info.get("default", "")
            
            if param_type == "int":
                self.add_parameter(param_name, param_info.get("label", param_name), "int", 
                                 default_value, param_info.get("min", 0), param_info.get("max", 100))
            elif param_type == "float":
                self.add_parameter(param_name, param_info.get("label", param_name), "float",
                                 default_value, param_info.get("min", 0.0), param_info.get("max", 1.0))
            elif param_type == "select":
                self.add_parameter(param_name, param_info.get("label", param_name), "select",
                                 default_value, options=param_info.get("options", []))
            elif param_type == "bool":
                self.add_parameter(param_name, param_info.get("label", param_name), "bool",
                                 default_value)
    
    def add_parameter(self, param_name: str, label: str, param_type: str, 
                     default_value=None, min_val=None, max_val=None, options=None):
        """添加单个参数控件"""
        label_widget = QLabel(label + ":")
        label_widget.setFont(QFont("Arial", 10))
        self.param_layout.addWidget(label_widget)
        
        if param_type == "int":
            spin_box = QSpinBox()
            spin_box.setRange(min_val or 0, max_val or 100)
            spin_box.setValue(int(default_value or 0))
            spin_box.valueChanged.connect(
                lambda v: self.on_parameter_changed(param_name, v)
            )
            self.param_layout.addWidget(spin_box)
            self.param_widgets[param_name] = spin_box
        
        elif param_type == "float":
            double_spin = QDoubleSpinBox()
            double_spin.setRange(min_val or 0.0, max_val or 1.0)
            double_spin.setValue(float(default_value or 0.0))
            double_spin.setSingleStep(0.1)
            double_spin.valueChanged.connect(
                lambda v: self.on_parameter_changed(param_name, v)
            )
            self.param_layout.addWidget(double_spin)
            self.param_widgets[param_name] = double_spin
        
        elif param_type == "bool":
            checkbox = QCheckBox("启用")
            checkbox.setChecked(bool(default_value))
            checkbox.stateChanged.connect(
                lambda state: self.on_parameter_changed(param_name, state == Qt.CheckState.Checked)
            )
            self.param_layout.addWidget(checkbox)
            self.param_widgets[param_name] = checkbox
        
        elif param_type == "select":
            combo = QComboBox()
            if options:
                combo.addItems(options)
            combo.setCurrentText(str(default_value or ""))
            combo.currentTextChanged.connect(
                lambda v: self.on_parameter_changed(param_name, v)
            )
            self.param_layout.addWidget(combo)
            self.param_widgets[param_name] = combo
        
        elif param_type == "string":
            line_edit = QLineEdit()
            line_edit.setText(str(default_value or ""))
            line_edit.textChanged.connect(
                lambda v: self.on_parameter_changed(param_name, v)
            )
            self.param_layout.addWidget(line_edit)
            self.param_widgets[param_name] = line_edit
    
    def on_parameter_changed(self, param_name: str, value):
        """参数改变回调"""
        if self.current_node_id:
            self.parameter_changed.emit(self.current_node_id, param_name, value)
    
    def clear(self):
        """清空面板"""
        self.current_node_id = None
        self.node_id_label.setText("节点ID: -")
        self.tool_name_label.setText("工具: -")
        
        for widget in self.param_widgets.values():
            self.param_layout.removeWidget(widget)
            widget.deleteLater()
        self.param_widgets.clear()
