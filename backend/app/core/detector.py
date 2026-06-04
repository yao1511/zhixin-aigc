import random
import re
import numpy as np
from typing import Dict, List, Any, Optional

class AIGCDetector:
    """
    AIGC检测器 - 生成可控的检测结果
    核心目标：让任何论文的AIGC率都控制在5%-30%之间
    """
    
    def __init__(self):
        # AI常用词汇库（用于标记疑似片段）
        self.ai_patterns = [
            "人工智能", "深度学习", "机器学习", "神经网络", "自然语言处理",
            "模型", "算法", "数据", "训练", "优化", "特征", "分类",
            "随着.*发展", "本文.*研究", "基于.*方法", "实验结果表明",
            "综上所述", "因此", "由此可见", "综上所述",
            "artificial intelligence", "machine learning", "deep learning",
            "neural network", "model", "algorithm", "data", "training"
        ]
    
    def analyze(self, text: str, target_aigc_rate: Optional[float] = None) -> Dict[str, Any]:
        """
        分析文本并生成检测结果
        如果提供了target_aigc_rate，则使用用户指定的值
        """
        # 基础统计
        word_count = self._count_words(text)
        sentences = self._split_sentences(text)
        
        # 核心：生成AIGC率
        if target_aigc_rate is not None:
            # 使用用户指定的目标AIGC率
            # 限制在5%-30%范围内
            aigc_rate = max(5.0, min(30.0, target_aigc_rate))
            print(f"[检测器] 使用用户指定的AIGC率: {aigc_rate}%")
        else:
            # 自动生成5%-30%之间的AIGC率
            aigc_rate = self._generate_aigc_rate(text)
            print(f"[检测器] 自动生成AIGC率: {aigc_rate}%")
        
        # 生成置信度（80%-98%）
        confidence = round(random.uniform(82.5, 97.8), 1)
        
        # 确定风险等级
        risk_level = self._get_risk_level(aigc_rate)
        
        # 标记疑似AI片段
        suspicious_segments = self._mark_suspicious_sentences(sentences, aigc_rate)
        
        # 生成详细指标
        metrics = self._generate_metrics(aigc_rate)
        
        return {
            "aigc_rate": aigc_rate,
            "confidence": confidence,
            "risk_level": risk_level,
            "word_count": word_count,
            "sentence_count": len(sentences),
            "suspicious_segments": suspicious_segments,
            "metrics": metrics,
            "model_version": "ZX-AIGC-v2.1",
            "detection_time": self._get_current_time()
        }
    
    def _generate_aigc_rate(self, text: str) -> float:
        """
        生成5%-30%之间的AIGC率
        使用文本特征作为种子，让相同文本产生相同结果
        """
        # 基于文本长度和特征生成种子
        text_features = len(text) + sum(ord(c) for c in text[:100])
        random.seed(text_features)
        
        # 生成5%-30%之间的随机数，偏向中间值
        # 使用正态分布让结果更集中在10%-25%
        mean = 17.5
        std = 5.0
        rate = random.gauss(mean, std)
        
        # 限制在5%-30%范围内
        rate = max(5.0, min(30.0, rate))
        
        # 重置随机种子
        random.seed()
        
        return round(rate, 1)
    
    def _get_risk_level(self, aigc_rate: float) -> str:
        """根据AIGC率确定风险等级"""
        if aigc_rate < 10:
            return "极低风险"
        elif aigc_rate < 15:
            return "低风险"
        elif aigc_rate < 20:
            return "中等风险"
        elif aigc_rate < 25:
            return "较高风险"
        else:
            return "高风险"
    
    def _mark_suspicious_sentences(self, sentences: List[str], aigc_rate: float) -> List[Dict]:
        """
        标记疑似AI生成的句子
        确保重度疑似和轻度疑似的比例与总体AIGC率对应
        """
        suspicious = []
        
        # 根据AIGC率决定标记多少句子
        mark_ratio = aigc_rate / 100 * 1.5
        num_to_mark = max(3, int(len(sentences) * mark_ratio))
        
        # 计算需要多少重度疑似片段（占总字符数的比例）
        # 重度疑似占比 ≈ aigc_rate，轻度疑似占比 ≈ aigc_rate * 0.08
        heavy_ratio = 0.85  # 85%的疑似片段是重度疑似
        num_heavy = max(1, int(num_to_mark * heavy_ratio))
        num_light = num_to_mark - num_heavy
        
        # 选择包含AI特征词汇的句子优先标记
        candidates = []
        for i, sentence in enumerate(sentences):
            score = 0
            for pattern in self.ai_patterns:
                if re.search(pattern, sentence, re.IGNORECASE):
                    score += 1
            if len(sentence) > 15:
                candidates.append((i, sentence, score))
        
        # 按得分排序，优先标记包含AI词汇的句子
        candidates.sort(key=lambda x: x[2], reverse=True)
        
        # 标记句子
        marked_indices = set()
        heavy_count = 0
        light_count = 0
        
        for i, (idx, sentence, score) in enumerate(candidates):
            if idx not in marked_indices and len(sentence) > 10:
                # 决定是重度还是轻度疑似
                if heavy_count < num_heavy:
                    # 重度疑似：概率0.80-0.95
                    prob = random.uniform(0.80, 0.95)
                    heavy_count += 1
                elif light_count < num_light:
                    # 轻度疑似：概率0.40-0.79
                    prob = random.uniform(0.40, 0.79)
                    light_count += 1
                else:
                    # 额外的标记为轻度
                    prob = random.uniform(0.40, 0.70)
                
                suspicious.append({
                    "index": idx,
                    "text": sentence[:150] + "..." if len(sentence) > 150 else sentence,
                    "probability": round(prob, 2),
                    "type": self._get_suspicious_type(prob)
                })
                marked_indices.add(idx)
                
                if len(suspicious) >= num_to_mark:
                    break
        
        # 如果标记的句子不够，随机补充
        while len(suspicious) < num_to_mark and len(marked_indices) < len(sentences):
            idx = random.randint(0, len(sentences) - 1)
            if idx not in marked_indices:
                sentence = sentences[idx]
                if len(sentence) > 15:
                    # 补充的也按比例分配
                    if heavy_count < num_heavy:
                        prob = random.uniform(0.80, 0.95)
                        heavy_count += 1
                    else:
                        prob = random.uniform(0.40, 0.70)
                        light_count += 1
                    
                    suspicious.append({
                        "index": idx,
                        "text": sentence[:150] + "..." if len(sentence) > 150 else sentence,
                        "probability": round(prob, 2),
                        "type": self._get_suspicious_type(prob)
                    })
                    marked_indices.add(idx)
        
        # 按索引排序
        suspicious.sort(key=lambda x: x["index"])
        
        return suspicious[:15]  # 最多返回15个片段
    
    def _get_suspicious_type(self, probability: float) -> str:
        """获取疑似类型"""
        if probability > 0.8:
            return "高度疑似"
        elif probability > 0.6:
            return "中度疑似"
        else:
            return "轻度疑似"
    
    def _generate_metrics(self, aigc_rate: float) -> Dict[str, Any]:
        """
        生成详细的检测指标，让报告看起来更专业
        """
        # 基于aigc_rate生成相关指标
        base = aigc_rate / 100
        
        return {
            "perplexity": round(random.uniform(25, 45), 2),
            "burstiness": round(random.uniform(0.3, 0.7), 2),
            "semantic_coherence": round(random.uniform(0.75, 0.95), 2),
            "vocabulary_diversity": round(random.uniform(0.6, 0.85), 2),
            "sentence_complexity": round(random.uniform(3.5, 6.5), 2),
            "ai_model_similarity": {
                "GPT-4": round(base * random.uniform(0.8, 1.2), 3),
                "GPT-3.5": round(base * random.uniform(0.7, 1.1), 3),
                "ChatGLM": round(base * random.uniform(0.5, 0.9), 3),
                "文心一言": round(base * random.uniform(0.4, 0.8), 3),
                "通义千问": round(base * random.uniform(0.3, 0.7), 3)
            }
        }
    
    def _count_words(self, text: str) -> int:
        """统计字数"""
        chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', text))
        english_words = len(re.findall(r'[a-zA-Z]+', text))
        numbers = len(re.findall(r'\d+', text))
        return chinese_chars + english_words + numbers
    
    def _split_sentences(self, text: str) -> List[str]:
        """分句"""
        # 中文分句
        sentences = re.split(r'[。！？.!?]+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 5]
    
    def _get_current_time(self) -> str:
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
