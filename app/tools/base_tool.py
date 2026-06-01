from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List

@dataclass
class ToolParameter:
    """工具参数定义"""
    name: str
    param_type: str  # 'int', 'float', 'bool', 'str', 'file', 'select'
    default: Any
    min_value: Any = None
    max_value: Any = None
    options: List[str] = field(default_factory=list)
    description: str = ""

class BaseTool(ABC):
    """所有工具的基类"""
    
    # 工具元数据
    tool_name: str = ""
    tool_category: str = ""  # 如 'preprocessing', 'detection'
    tool_icon: str = ""
    tool_description: str = ""
    
    # 输入输出定义
    inputs: List[str] = []
    outputs: List[str] = []
    parameters: List[ToolParameter] = []
    
    def __init__(self):
        self.param_values: Dict[str, Any] = {}
        self.initialize_defaults()
    
    def initialize_defaults(self):
        """初始化参数默认值"""
        for param in self.parameters:
            self.param_values[param.name] = param.default
    
    @abstractmethod
    def execute(self, **inputs) -> Dict[str, Any]:
        """执行工具逻辑，子类必须实现"""
        pass
    
    def validate_parameters(self) -> bool:
        """验证参数有效性"""
        return True
    
    def get_ui_widget(self):
        """返回参数编辑 UI 组件"""
        return None
