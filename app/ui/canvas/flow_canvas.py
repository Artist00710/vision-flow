from PyQt6.QtWidgets import (QGraphicsView, QGraphicsScene, QGraphicsItem, 
                             QGraphicsEllipseItem, QGraphicsPathItem, QMenu)
from PyQt6.QtCore import Qt, QTimer, QPointF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QFont, QPainterPath
from PyQt6.QtWidgets import QGraphicsTextItem, QGraphicsRectItem
import math

class FlowCanvas(QGraphicsView):
    """流程图编辑画布"""
    
    # 信号定义
    node_added = pyqtSignal(str, QPointF)
    node_removed = pyqtSignal(str)
    edge_created = pyqtSignal(str, str)  # source_id, target_id
    node_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        # 画布配置
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setBackgroundBrush(QBrush(QColor(45, 45, 48)))
        
        # 节点和边的存储
        self.nodes = {}  # node_id -> NodeItem
        self.edges = {}  # (source_id, target_id) -> EdgeItem
        
        # 编辑状态
        self.selected_node = None
        self.is_connecting = False
        self.connection_start_node = None
        self.temp_line = None
        
        # 网格设置
        self.grid_size = 20
        self.show_grid = True
        
        self.setup_ui()
    
    def setup_ui(self):
        """初始化 UI"""
        # 绘制网格
        if self.show_grid:
            self.draw_grid()
    
    def draw_grid(self):
        """绘制背景网格"""
        scene_rect = self.sceneRect()
        if scene_rect.isNull():
            scene_rect = self.scene.itemsBoundingRect()
        if scene_rect.isNull():
            scene_rect = self.rect()
        
        pen = QPen(QColor(70, 70, 70), 0.5)
        
        x = int(scene_rect.left())
        while x < scene_rect.right():
            self.scene.addLine(x, int(scene_rect.top()), x, int(scene_rect.bottom()), pen)
            x += self.grid_size
        
        y = int(scene_rect.top())
        while y < scene_rect.bottom():
            self.scene.addLine(int(scene_rect.left()), y, int(scene_rect.right()), y, pen)
            y += self.grid_size
    
    def add_node(self, tool_name: str, node_id: str, pos: QPointF):
        """添加节点到画布"""
        node_item = NodeItem(node_id, tool_name, pos)
        node_item.selected.connect(self.on_node_selected)
        node_item.delete_requested.connect(self.delete_node)
        node_item.connection_started.connect(self.start_connection)
        
        self.scene.addItem(node_item)
        self.nodes[node_id] = node_item
        self.node_added.emit(node_id, pos)
        
        return node_item
    
    def delete_node(self, node_id: str):
        """删除节点"""
        if node_id not in self.nodes:
            return
        
        # 删除相关的边
        edges_to_remove = []
        for (src, dst), edge in self.edges.items():
            if src == node_id or dst == node_id:
                edges_to_remove.append((src, dst))
        
        for edge_key in edges_to_remove:
            self.remove_edge(edge_key[0], edge_key[1])
        
        # 删除节点
        self.scene.removeItem(self.nodes[node_id])
        del self.nodes[node_id]
        self.node_removed.emit(node_id)
    
    def start_connection(self, node_id: str, output_port_index: int):
        """开始连接"""
        if node_id not in self.nodes:
            return
        
        self.is_connecting = True
        self.connection_start_node = node_id
        
        # 创建临时连接线
        node = self.nodes[node_id]
        start_pos = node.get_output_port_pos(output_port_index)
        
        self.temp_line = self.scene.addLine(
            start_pos.x(), start_pos.y(),
            start_pos.x(), start_pos.y(),
            QPen(QColor(100, 200, 255), 2)
        )
    
    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        super().mouseMoveEvent(event)
        
        # 更新临时连接线
        if self.is_connecting and self.temp_line:
            scene_pos = self.mapToScene(event.pos())
            node = self.nodes[self.connection_start_node]
            start_pos = node.get_output_port_pos(0)
            
            self.temp_line.setLine(
                start_pos.x(), start_pos.y(),
                scene_pos.x(), scene_pos.y()
            )
    
    def mouseReleaseEvent(self, event):
        """鼠标释放事件"""
        if self.is_connecting:
            self.end_connection(event)
        
        super().mouseReleaseEvent(event)
    
    def end_connection(self, event):
        """结束连接"""
        scene_pos = self.mapToScene(event.pos())
        
        # 查找目标节点
        target_node = None
        for item in self.scene.items(scene_pos):
            if isinstance(item, NodeItem):
                target_node = item
                break
        
        if target_node and target_node.node_id != self.connection_start_node:
            # 创建边
            self.create_edge(self.connection_start_node, target_node.node_id)
            self.edge_created.emit(self.connection_start_node, target_node.node_id)
        
        # 清除临时线
        if self.temp_line:
            self.scene.removeItem(self.temp_line)
            self.temp_line = None
        
        self.is_connecting = False
        self.connection_start_node = None
    
    def create_edge(self, source_id: str, target_id: str):
        """创建边"""
        if (source_id, target_id) in self.edges:
            return  # 边已存在
        
        source_node = self.nodes[source_id]
        target_node = self.nodes[target_id]
        
        edge = EdgeItem(source_node, target_node)
        self.scene.addItem(edge)
        self.edges[(source_id, target_id)] = edge
        
        # 将边放在节点后面
        edge.setZValue(-1)
    
    def remove_edge(self, source_id: str, target_id: str):
        """删除边"""
        key = (source_id, target_id)
        if key in self.edges:
            self.scene.removeItem(self.edges[key])
            del self.edges[key]
    
    def on_node_selected(self, node_id: str):
        """节点被选中"""
        # 取消之前的选中
        if self.selected_node and self.selected_node in self.nodes:
            self.nodes[self.selected_node].set_selected(False)
        
        self.selected_node = node_id
        self.node_selected.emit(node_id)
    
    def get_node_data(self) -> dict:
        """获取画布上所有节点和边的数据"""
        nodes_data = []
        edges_data = []
        
        for node_id, node_item in self.nodes.items():
            nodes_data.append({
                "id": node_id,
                "tool": node_item.tool_name,
                "x": node_item.pos().x(),
                "y": node_item.pos().y()
            })
        
        for (src, dst), edge in self.edges.items():
            edges_data.append({
                "source": src,
                "target": dst
            })
        
        return {
            "nodes": nodes_data,
            "edges": edges_data
        }
    
    def load_from_data(self, data: dict):
        """从数据加载画布"""
        self.clear()
        
        # 加载节点
        for node_data in data.get("nodes", []):
            pos = QPointF(node_data["x"], node_data["y"])
            self.add_node(node_data["tool"], node_data["id"], pos)
        
        # 加载边
        for edge_data in data.get("edges", []):
            self.create_edge(edge_data["source"], edge_data["target"])
    
    def clear(self):
        """清空画布"""
        self.scene.clear()
        self.nodes.clear()
        self.edges.clear()
        self.selected_node = None
    
    def zoom_in(self):
        """放大"""
        self.scale(1.2, 1.2)
    
    def zoom_out(self):
        """缩小"""
        self.scale(0.8, 0.8)
    
    def reset_zoom(self):
        """重置缩放"""
        self.resetTransform()


class NodeItem(QGraphicsRectItem):
    """流程图节点"""
    
    selected = pyqtSignal(str)
    delete_requested = pyqtSignal(str)
    connection_started = pyqtSignal(str, int)  # node_id, port_index
    
    def __init__(self, node_id: str, tool_name: str, pos: QPointF):
        super().__init__(0, 0, 200, 100)
        
        self.node_id = node_id
        self.tool_name = tool_name
        self._is_selected = False
        
        self.setPos(pos)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        
        # 样式
        self.update_style()
        
        # 标题
        self.title_text = QGraphicsTextItem(tool_name, self)
        self.title_text.setPos(10, 5)
        font = QFont("Arial", 10, QFont.Weight.Bold)
        self.title_text.setFont(font)
        self.title_text.setDefaultTextColor(QColor(255, 255, 255))
        
        # 端口
        self.input_ports = [PortItem(self, "input", 0, True)]
        self.output_ports = [PortItem(self, "output", 0, False)]
        
        # 绘制端口
        self.draw_ports()
    
    def draw_ports(self):
        """绘制输入输出端口"""
        port_radius = 5
        
        # 输入端口（左侧）
        for i, port in enumerate(self.input_ports):
            y = 30 + i * 20
            port.setPos(-port_radius, y)
        
        # 输出端口（右侧）
        for i, port in enumerate(self.output_ports):
            y = 30 + i * 20
            port.setPos(self.rect().width() - port_radius, y)
    
    def update_style(self):
        """更新样式"""
        if self._is_selected:
            self.setBrush(QBrush(QColor(70, 130, 180)))
            self.setPen(QPen(QColor(100, 200, 255), 3))
        else:
            self.setBrush(QBrush(QColor(60, 60, 60)))
            self.setPen(QPen(QColor(100, 100, 100), 2))
    
    def set_selected(self, selected: bool):
        """设置选中状态"""
        self._is_selected = selected
        self.update_style()
    
    def mousePressEvent(self, event):
        """鼠标按下"""
        self.selected.emit(self.node_id)
        self.set_selected(True)
        super().mousePressEvent(event)
    
    def contextMenuEvent(self, event):
        """右键菜单"""
        menu = QMenu()
        delete_action = menu.addAction("删除节点")
        
        action = menu.exec(event.screenPos())
        if action == delete_action:
            self.delete_requested.emit(self.node_id)
    
    def get_output_port_pos(self, index: int) -> QPointF:
        """获取输出端口位置"""
        if index < len(self.output_ports):
            port = self.output_ports[index]
            return self.mapToScene(port.pos())
        return self.mapToScene(QPointF(self.rect().width(), 50))
    
    def get_input_port_pos(self, index: int) -> QPointF:
        """获取输入端口位置"""
        if index < len(self.input_ports):
            port = self.input_ports[index]
            return self.mapToScene(port.pos())
        return self.mapToScene(QPointF(0, 50))


class PortItem(QGraphicsEllipseItem):
    """节点端口"""
    
    def __init__(self, node: 'NodeItem', port_type: str, index: int, is_input: bool):
        radius = 5
        super().__init__(-radius, -radius, radius * 2, radius * 2)
        
        self.node = node
        self.port_type = port_type
        self.index = index
        self.is_input = is_input
        
        # 样式
        color = QColor(100, 200, 100) if is_input else QColor(255, 150, 100)
        self.setBrush(QBrush(color))
        self.setPen(QPen(color, 1))
        
        self.setParentItem(node)
    
    def mousePressEvent(self, event):
        """鼠标按下开始连接"""
        if not self.is_input:  # 只能从输出端口开始连接
            self.node.connection_started.emit(self.node.node_id, self.index)


class EdgeItem(QGraphicsPathItem):
    """流程图边"""
    
    def __init__(self, source_node: 'NodeItem', target_node: 'NodeItem'):
        super().__init__()
        
        self.source_node = source_node
        self.target_node = target_node
        
        # 样式
        self.setPen(QPen(QColor(100, 200, 255), 2))
        
        self.update_path()
    
    def update_path(self):
        """更新路径"""
        source_pos = self.source_node.get_output_port_pos(0)
        target_pos = self.target_node.get_input_port_pos(0)
        
        # 贝塞尔曲线连接
        path = QPainterPath()
        path.moveTo(source_pos)
        
        # 控制点
        ctrl1 = QPointF(source_pos.x() + 50, source_pos.y())
        ctrl2 = QPointF(target_pos.x() - 50, target_pos.y())
        
        path.cubicTo(ctrl1, ctrl2, target_pos)
        
        self.setPath(path)
    
    def paint(self, painter, option, widget=None):
        """绘制边"""
        self.update_path()
        super().paint(painter, option, widget)
