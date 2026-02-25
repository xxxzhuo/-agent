"""
实用工具函数模块
提供消息格式化、结果处理等辅助函数
"""

import json
from typing import Dict, Any, List
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.utils")


def format_tool_result(result: Dict[str, Any]) -> str:
    """格式化工具执行结果为易读的字符串
    
    Args:
        result: 工具执行结果字典
        
    Returns:
        格式化的结果字符串
    """
    logger.debug("格式化工具结果")
    
    if result.get("status") == "error":
        return f"❌ 错误: {result.get('message', '未知错误')}"
    
    # 构建结果文本
    lines = []
    for key, value in result.items():
        if key != "status":
            if isinstance(value, list):
                lines.append(f"• {key}:")
                for item in value:
                    if isinstance(item, dict):
                        lines.append(f"  - {json.dumps(item, ensure_ascii=False)}")
                    else:
                        lines.append(f"  - {item}")
            elif isinstance(value, dict):
                lines.append(f"• {key}:")
                for k, v in value.items():
                    lines.append(f"  {k}: {v}")
            else:
                lines.append(f"• {key}: {value}")
    
    return "\n".join(lines)


def validate_tool_input(input_data: Dict[str, Any], required_fields: List[str]) -> tuple[bool, str]:
    """验证工具输入
    
    Args:
        input_data: 输入数据
        required_fields: 必需字段列表
        
    Returns:
        (验证结果, 错误消息)
    """
    logger.debug(f"验证工具输入，必需字段: {required_fields}")
    
    for field in required_fields:
        if field not in input_data:
            error_msg = f"缺少必需字段: {field}"
            logger.warning(error_msg)
            return False, error_msg
        
        if input_data[field] is None or input_data[field] == "":
            error_msg = f"字段 {field} 不能为空"
            logger.warning(error_msg)
            return False, error_msg
    
    return True, ""


def parse_message_content(content: str) -> Dict[str, Any]:
    """解析消息内容
    
    Args:
        content: 消息内容
        
    Returns:
        解析后的内容字典
    """
    logger.debug("解析消息内容")
    
    try:
        # 尝试作为JSON解析
        if content.strip().startswith("{"):
            return json.loads(content)
    except json.JSONDecodeError:
        pass
    
    # 返回纯文本
    return {"text": content, "type": "plain"}


def truncate_message(message: str, max_length: int = 2000) -> str:
    """截断消息到最大长度
    
    Args:
        message: 消息内容
        max_length: 最大长度
        
    Returns:
        截断后的消息
    """
    logger.debug(f"截断消息到 {max_length} 字符")
    
    if len(message) <= max_length:
        return message
    
    truncated = message[:max_length] + f"\n... (消息已截断，总长度: {len(message)}字符)"
    logger.warning(f"消息已截断: {len(message)} -> {len(truncated)}")
    return truncated


def format_error_message(error: Exception) -> str:
    """格式化错误消息
    
    Args:
        error: 异常对象
        
    Returns:
        格式化的错误消息
    """
    logger.error(f"格式化错误消息: {type(error).__name__}: {str(error)}")
    
    return f"""
❌ 发生错误
错误类型: {type(error).__name__}
错误信息: {str(error)}
"""


def format_chat_message(role: str, content: str) -> Dict[str, str]:
    """格式化聊天消息
    
    Args:
        role: 角色 (user/assistant/system)
        content: 消息内容
        
    Returns:
        格式化的消息字典
    """
    logger.debug(f"格式化聊天消息: role={role}, 长度={len(content)}")
    
    return {
        "role": role,
        "content": content
    }


def build_system_prompt() -> str:
    """构建系统提示词
    
    Returns:
        系统提示词
    """
    return """你是一个专业的芯片设计和研发助手。你具有深厚的芯片架构、工艺设计、性能优化和成本分析方面的知识。

你可以帮助用户：
1. 查询芯片规格和参数
2. 优化芯片设计（功耗、性能、面积、热量）
3. 生成测试计划
4. 进行设计验证
5. 分析芯片架构和设计权衡
6. 推荐合适的制造工艺
7. 设计内存子系统
8. 估算良率和成本

当用户提出问题时，优先使用相关的工具来获取准确的信息，然后为用户提供专业的建议和分析。"""


def extract_tool_calls(assistant_message: Any) -> List[Dict[str, Any]]:
    """从助手消息中提取工具调用
    
    Args:
        assistant_message: 助手消息对象
        
    Returns:
        工具调用列表
    """
    logger.debug("提取工具调用")
    
    tool_calls = []
    if hasattr(assistant_message, 'tool_calls') and assistant_message.tool_calls:
        for call in assistant_message.tool_calls:
            tool_calls.append({
                "id": call.id,
                "function": call.function.name,
                "arguments": call.function.arguments
            })
            logger.debug(f"提取工具调用: {call.function.name}")
    
    return tool_calls


def get_token_count(message: str) -> int:
    """估算消息的token数量（简化版）
    
    Args:
        message: 消息内容
        
    Returns:
        估算的token数
    """
    # 简单估算：中文约3-4个字符为1个token，英文约4-5个字符为1个token
    logger.debug("估算消息token数量")
    
    chinese_count = sum(1 for c in message if '\u4e00' <= c <= '\u9fff')
    english_count = len(message) - chinese_count
    
    tokens = (chinese_count / 3) + (english_count / 4)
    return int(tokens)
