"""
芯片研发助手主程序
交互式命令行界面
"""

import sys
from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.agent import ChipAgent
from chipagent.core.utils import format_error_message

logger = LoggerManager.get_logger("main")


def print_banner():
    """打印欢迎横幅"""
    banner = """
╔═══════════════════════════════════════════════╗
║        芯片研发助手 (ChipAgent) v2.0          ║
║     Professional Chip Design Assistant       ║
╚═══════════════════════════════════════════════╝

使用帮助:
  • 输入您的芯片设计相关问题
  • 输入 'multi' 使用多Agent协作模式
  • 输入 'help' 查看可用工具列表
  • 输入 'clear' 清空对话历史
  • 输入 'config' 查看当前配置
  • 输入 'quit' 或 'exit' 退出程序

                                                 """
    print(banner)


def print_help(agent: ChipAgent):
    """打印可用工具列表"""
    print("\n可用的工具:")
    print("-" * 50)
    
    tools = agent.tool_manager.list_all_tools()
    for i, tool_info in enumerate(tools, 1):
        print(f"\n{i}. {tool_info['name']}")
        print(f"   描述: {tool_info['description']}")
        if tool_info['parameters']['properties']:
            print(f"   参数: {', '.join(tool_info['parameters']['properties'].keys())}")
    
    print("\n" + "-" * 50)


def print_config():
    """打印当前配置"""
    print(Config.summary())


def main():
    """主程序"""
    logger.info("启动芯片研发助手")
    
    try:
        # 打印欢迎信息
        print_banner()
        
        # 初始化代理
        logger.info("初始化代理...")
        agent = ChipAgent()
        logger.info("代理初始化成功")
        
        # 主对话循环
        print("✅ 系统已就绪，请输入您的问题...\n")
        
        while True:
            try:
                # 获取用户输入
                user_input = input("你: ").strip()
                
                if not user_input:
                    continue
                
                # 处理特殊命令
                if user_input.lower() in ['quit', 'exit']:
                    print("\n谢谢使用！再见！")
                    logger.info("用户正常退出")
                    break
                
                elif user_input.lower() == 'help':
                    print_help(agent)
                    continue
                
                elif user_input.lower() == 'multi':
                    # 多Agent协作模式
                    query = input("请输入问题: ").strip()
                    if query:
                        logger.info(f"启用多Agent协作模式: {query[:50]}...")
                        response = agent.chat_with_multi_agents(query)
                        print(f"\n多Agent协作结果:\n{response}\n")
                    continue
                
                elif user_input.lower() == 'clear':
                    agent.reset_conversation()
                    print("✅ 对话历史已清空\n")
                    logger.info("对话历史已清空")
                    continue
                
                elif user_input.lower() == 'config':
                    print_config()
                    continue
                
                # 处理普通对话
                logger.info(f"处理用户输入: {user_input[:50]}...")
                
                response = agent.chat(user_input)
                print(f"\n助手: {response}\n")
                
                logger.info(f"对话完成，消息数: {len(agent.messages)}")
            
            except KeyboardInterrupt:
                print("\n\n已中断")
                logger.info("用户中断程序")
                break
            
            except Exception as e:
                logger.error(f"对话处理错误: {e}", exc_info=True)
                print(format_error_message(e))
                print()
    
    except Exception as e:
        logger.error(f"初始化错误: {e}", exc_info=True)
        print(format_error_message(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
