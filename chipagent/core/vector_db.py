"""
向量数据库管理模块
使用FAISS实现高效的向量存储和检索
"""

import numpy as np
from typing import List, Dict, Tuple, Any, Optional
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.vector_db")


class VectorDatabase:
    """向量数据库"""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """初始化向量数据库
        
        Args:
            model_name: 使用的嵌入模型名称
        """
        logger.info(f"初始化向量数据库，使用模型: {model_name}")
        
        self.model_name = model_name
        self.model = None
        self.dimension = 384  # all-MiniLM-L6-v2 的默认维度
        self.documents: List[str] = []
        self.embeddings: Optional[np.ndarray] = None
        self.index = None
        self.faiss = None
        self._init_faiss()
    
    def _init_faiss(self):
        """初始化FAISS索引"""
        try:
            import faiss
            self.faiss = faiss
            logger.info("FAISS初始化成功")
        except ImportError:
            logger.error("FAISS未安装，请运行: pip install faiss-cpu")
            raise
    
    def _load_model(self):
        """延迟加载嵌入模型"""
        if self.model is not None:
            return
        
        logger.info(f"加载嵌入模型: {self.model_name}")
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name)
            self.dimension = self.model.get_sentence_embedding_dimension()
            logger.info(f"嵌入模型加载成功，维度: {self.dimension}")
        except Exception as e:
            logger.error(f"嵌入模型加载失败: {e}")
            raise
    
    def add_documents(self, documents: List[str]) -> None:
        """添加文档到向量数据库
        
        Args:
            documents: 文档列表
        """
        logger.info(f"添加{len(documents)}个文档到向量数据库")
        
        # 延迟加载模型
        self._load_model()
        
        # 获取文档的嵌入向量
        embeddings = self.model.encode(documents, convert_to_numpy=True)
        logger.debug(f"文档嵌入完成，形状: {embeddings.shape}")
        
        # 添加到文档列表
        self.documents.extend(documents)
        
        # 更新嵌入矩阵
        if self.embeddings is None:
            self.embeddings = embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, embeddings])
        
        # 重建索引
        self._build_index()
        logger.info(f"向量数据库已更新，当前文档数: {len(self.documents)}")
    
    def _build_index(self):
        """构建FAISS索引"""
        if self.embeddings is None or len(self.embeddings) == 0:
            return
        
        logger.debug("构建FAISS索引...")
        self.index = self.faiss.IndexFlatL2(self.dimension)
        self.index.add(self.embeddings.astype(np.float32))
        logger.debug(f"索引构建完成，包含{self.index.ntotal}个向量")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """搜索相似文档
        
        Args:
            query: 查询文本
            top_k: 返回的最相似文档数
            
        Returns:
            [(文档, 相似度), ...] 的列表
        """
        if self.index is None or len(self.documents) == 0:
            logger.warning("向量数据库为空，无法进行搜索")
            return []
        
        logger.debug(f"执行向量搜索，查询: {query[:50]}...")
        
        # 延迟加载模型
        self._load_model()
        
        # 获取查询的嵌入向量
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # 搜索最相似的文档
        k = min(top_k, len(self.documents))
        distances, indices = self.index.search(query_embedding.astype(np.float32), k)
        
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                # 将L2距离转换为相似度分数(0-1)
                similarity = 1 / (1 + distance)
                results.append((self.documents[idx], similarity))
                logger.debug(f"搜索结果: {self.documents[idx][:50]}... (相似度: {similarity:.3f})")
        
        return results
    
    def clear(self):
        """清空向量数据库"""
        logger.info("清空向量数据库")
        self.documents = []
        self.embeddings = None
        self.index = None
    
    def get_stats(self) -> Dict[str, Any]:
        """获取数据库统计信息"""
        return {
            "total_documents": len(self.documents),
            "embedding_dimension": self.dimension,
            "model_name": self.model_name
        }
