"""
RAG（检索增强生成）模块
结合向量数据库和LLM进行智能检索和生成
"""

from typing import List, Dict, Any, Optional
from chipagent.core.vector_db import VectorDatabase
from chipagent.core.memory import MemoryManager
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.rag")


class RAGSystem:
    """RAG系统"""
    
    def __init__(self, vector_db: VectorDatabase, memory_manager: MemoryManager):
        """初始化RAG系统
        
        Args:
            vector_db: 向量数据库实例
            memory_manager: Memory管理器实例
        """
        logger.info("初始化RAG系统")
        self.vector_db = vector_db
        self.memory = memory_manager
        self.knowledge_base: List[str] = []
    
    def add_knowledge(self, documents: List[str]) -> None:
        """添加知识到知识库
        
        Args:
            documents: 知识文档列表
        """
        logger.info(f"添加{len(documents)}条知识到知识库")
        self.knowledge_base.extend(documents)
        self.vector_db.add_documents(documents)
    
    def add_chip_knowledge(self) -> None:
        """添加芯片设计相关的知识"""
        chip_knowledge = [
            "Apple M1是采用5nm工艺的高性能处理器，具有8个CPU核心和8个GPU核心",
            "NVIDIA H100是用于AI训练的高端GPU，包含16384个CUDA核心",
            "芯片功耗管理包括动态频率调节(DVFS)和功率上限设置",
            "三级缓存层级设计：L1缓存32KB、L2缓存512KB、L3缓存8-32MB",
            "7nm工艺相比10nm工艺性能提升约20%，功耗降低约30%",
            "芯片设计验证方法包括仿真、形式化验证和硬件仿真",
            "内存带宽是芯片性能的关键瓶颈，需要优化缓存策略",
            "制造工艺节点从28nm到3nm的演进历程和技术特点",
            "功耗优化包括时钟门控、体偏压和多电压域技术",
            "芯片成本主要受制造工艺、芯片面积和良率影响"
        ]
        self.add_knowledge(chip_knowledge)
        logger.info("芯片设计知识库已加载")
    
    def retrieve_relevant_context(self, query: str, top_k: int = 3) -> List[str]:
        """检索相关的上下文信息
        
        Args:
            query: 查询文本
            top_k: 返回的相关文档数
            
        Returns:
            相关的文档列表
        """
        logger.info(f"检索相关上下文: {query[:50]}...")
        
        results = self.vector_db.search(query, top_k=top_k)
        
        relevant_docs = [doc for doc, _ in results]
        logger.debug(f"检索到{len(relevant_docs)}条相关文档")
        
        return relevant_docs
    
    def build_augmented_prompt(self, user_query: str, include_history: bool = True) -> str:
        """构建增强的提示词
        
        Args:
            user_query: 用户查询
            include_history: 是否包含对话历史
            
        Returns:
            增强的提示词
        """
        logger.debug("构建增强提示词")
        
        prompt_parts = []
        
        # 1. 系统提示
        prompt_parts.append("你是一个专业的芯片设计和研发助手。")
        
        # 2. 检索的相关知识
        relevant_docs = self.retrieve_relevant_context(user_query, top_k=3)
        if relevant_docs:
            prompt_parts.append("\n相关背景知识:")
            for i, doc in enumerate(relevant_docs, 1):
                prompt_parts.append(f"  {i}. {doc}")
        
        # 3. 对话历史（如果启用）
        if include_history:
            context = self.memory.get_conversation_context(window_size=3)
            if context:
                prompt_parts.append("\n最近的对话:")
                prompt_parts.append(context)
        
        # 4. 当前查询
        prompt_parts.append(f"\n用户问题: {user_query}")
        
        augmented_prompt = "\n".join(prompt_parts)
        logger.debug(f"增强提示词长度: {len(augmented_prompt)} 字符")
        
        return augmented_prompt
    
    def get_augmented_context(self, user_query: str) -> Dict[str, Any]:
        """获取完整的增强上下文
        
        Args:
            user_query: 用户查询
            
        Returns:
            包含检索文档和对话历史的上下文字典
        """
        logger.debug("构建增强上下文")
        
        return {
            "user_query": user_query,
            "relevant_documents": self.retrieve_relevant_context(user_query, top_k=5),
            "conversation_history": self.memory.get_conversation_messages(),
            "long_term_facts": self.memory.long_term.facts,
            "previous_summaries": self.memory.long_term.get_summaries()
        }
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            "vector_db": self.vector_db.get_stats(),
            "memory": self.memory.get_memory_stats(),
            "knowledge_base_size": len(self.knowledge_base)
        }
