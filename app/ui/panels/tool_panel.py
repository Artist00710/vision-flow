from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTreeWidget, 
                             QTreeWidgetItem, QLineEdit, QPushButton, QLabel)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor

class ToolPanel(QWidget):
    """工具库面板"""
    
    tool_selected = pyqtSignal(str)  # tool_name
    tool_dragged = pyqtSignal(str)   # tool_name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 工具分类数据
        self.tools_data = {
            "IO 工具": [
                "图像读取", "相机捕获", "图像保存", "视频输出"
            ],
            "预处理": [
                "高斯模糊", "二值化", "形态学", "降噪", "直方图"
            ],
            "分割": [
                "色彩分割", "边缘检测", "轮廓检测", "分水岭分割"
            ],
            "检测": [
                "Blob 检测", "角点检测", "圆形检测", "直线检测", "特征匹配"
            ],
            "测量": [
                "面积测量", "距离测量", "角度测量", "形状描述"
            ],
            "滤波": [
                "高斯滤波", "双边滤波", "中值滤波", "拉普拉斯滤波"
            ],
            "变换": [
                "旋转", "缩放", "透视变换", "仿射变换", "扭曲"
            ],
            "逻辑": [
                "条件判断", "循环", "合并", "分支"
            ]
        }
        
        self.init_ui()
    
    def init_ui(self):
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 标题
        title = QLabel("工具库")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # 搜索框
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索工具...")
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)
        
        # 工具树
        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.itemClicked.connect(self.on_item_clicked)
        self.tree_widget.setStyleSheet("""
            QTreeWidget {
                background-color: #3a3a3a;
                color: #ffffff;
                border: none;
            }
            QTreeWidget::item:hover {
                background-color: #4a4a4a;
            }
            QTreeWidget::item:selected {
                background-color: #0078d4;
            }
        """)
        layout.addWidget(self.tree_widget)
        
        self.populate_tools()
    
    def populate_tools(self):
        """填充工具树"""
        self.tree_widget.clear()
        
        for category, tools in self.tools_data.items():
            category_item = QTreeWidgetItem([category])
            category_item.setFont(0, QFont("Arial", 10, QFont.Weight.Bold))
            category_item.setForeground(0, QColor(100, 200, 255))
            self.tree_widget.addTopLevelItem(category_item)
            
            for tool in tools:
                tool_item = QTreeWidgetItem([tool])
                tool_item.setFont(0, QFont("Arial", 9))
                tool_item.setData(0, Qt.ItemDataRole.UserRole, tool)
                category_item.addChild(tool_item)
    
    def on_search(self, text: str):
        """搜索工具"""
        text = text.lower()
        
        for category_index in range(self.tree_widget.topLevelItemCount()):
            category_item = self.tree_widget.topLevelItem(category_index)
            category_visible = False
            
            for tool_index in range(category_item.childCount()):
                tool_item = category_item.child(tool_index)
                tool_name = tool_item.text(0).lower()
                
                is_match = text in tool_name
                tool_item.setHidden(not is_match)
                
                if is_match:
                    category_visible = True
            
            category_item.setHidden(not category_visible)
    
    def on_item_clicked(self, item: QTreeWidgetItem, column: int):
        """工具被点击"""
        tool_name = item.data(0, Qt.ItemDataRole.UserRole)
        if tool_name:
            self.tool_selected.emit(tool_name)
    
    def get_all_tools(self):
        """获取所有工具列表"""
        all_tools = []
        for tools in self.tools_data.values():
            all_tools.extend(tools)
        return all_tools
