"""
拼音输入处理模块
处理拼音输入逻辑，包括拼音验证、分词等功能
"""

import re
from typing import List, Tuple, Optional, Dict, Any

from utils.logger import get_logger
from utils.file_utils import load_dictionary

logger = get_logger(__name__)


class PinyinInputProcessor:
    """拼音输入处理器"""
    
    def __init__(self):
        """初始化拼音输入处理器"""
        # 加载拼音词典
        self.pinyin_dict = load_dictionary("pinyin")
        if not self.pinyin_dict:
            logger.error("无法加载拼音词典")
            self.pinyin_dict = {}
        
        # 有效的拼音声母和韵母
        self.initials = {
            'b', 'p', 'm', 'f', 'd', 't', 'n', 'l', 'g', 'k', 'h',
            'j', 'q', 'x', 'zh', 'ch', 'sh', 'r', 'z', 'c', 's', 'y', 'w'
        }
        
        self.finals = {
            'a', 'o', 'e', 'i', 'u', 'v', 'ai', 'ei', 'ui', 'ao', 'ou', 'iu',
            'ie', 've', 'er', 'an', 'en', 'in', 'un', 'vn', 'ang', 'eng', 'ing', 'ong'
        }
        
        # 完整的有效拼音列表
        self.valid_pinyin = set(self.pinyin_dict.keys()) if self.pinyin_dict else set()
        
        # 当前输入状态
        self.current_input = ""
        self.input_history = []
        
        logger.info(f"拼音输入处理器初始化完成，词典包含 {len(self.valid_pinyin)} 个拼音")
    
    def add_character(self, char: str) -> Dict[str, Any]:
        """
        添加字符到当前输入
        
        Args:
            char: 输入的字符
        
        Returns:
            处理结果字典
        """
        if not char.isalpha():
            return {
                "success": False,
                "error": "只能输入字母",
                "current_input": self.current_input,
                "suggestions": []
            }
        
        # 转换为小写
        char = char.lower()
        
        # 添加到当前输入
        new_input = self.current_input + char
        
        # 验证输入是否有效
        validation_result = self.validate_pinyin_input(new_input)
        
        if validation_result["is_valid"] or validation_result["is_partial"]:
            self.current_input = new_input
            
            # 获取建议
            suggestions = self.get_pinyin_suggestions(self.current_input)
            
            return {
                "success": True,
                "current_input": self.current_input,
                "suggestions": suggestions,
                "is_complete": validation_result["is_complete"],
                "is_partial": validation_result["is_partial"]
            }
        else:
            return {
                "success": False,
                "error": "无效的拼音输入",
                "current_input": self.current_input,
                "suggestions": []
            }
    
    def remove_character(self) -> Dict[str, Any]:
        """
        删除最后一个字符
        
        Returns:
            处理结果字典
        """
        if not self.current_input:
            return {
                "success": False,
                "error": "没有可删除的字符",
                "current_input": self.current_input,
                "suggestions": []
            }
        
        self.current_input = self.current_input[:-1]
        
        # 获取新的建议
        suggestions = self.get_pinyin_suggestions(self.current_input)
        
        return {
            "success": True,
            "current_input": self.current_input,
            "suggestions": suggestions
        }
    
    def clear_input(self) -> Dict[str, Any]:
        """
        清空当前输入
        
        Returns:
            处理结果字典
        """
        self.current_input = ""
        
        return {
            "success": True,
            "current_input": self.current_input,
            "suggestions": []
        }
    
    def validate_pinyin_input(self, input_str: str) -> Dict[str, bool]:
        """
        验证拼音输入是否有效
        
        Args:
            input_str: 输入字符串
        
        Returns:
            验证结果字典
        """
        if not input_str:
            return {
                "is_valid": True,
                "is_partial": False,
                "is_complete": False
            }
        
        # 检查是否是完整的有效拼音
        if input_str in self.valid_pinyin:
            return {
                "is_valid": True,
                "is_partial": False,
                "is_complete": True
            }
        
        # 检查是否是有效拼音的前缀
        for pinyin in self.valid_pinyin:
            if pinyin.startswith(input_str):
                return {
                    "is_valid": True,
                    "is_partial": True,
                    "is_complete": False
                }
        
        # 新增：检查是否是有效的缩写输入（如"cf"代表"吃饭"）
        if self._is_valid_abbreviation(input_str):
            return {
                "is_valid": True,
                "is_partial": True,
                "is_complete": False
            }
        
        return {
            "is_valid": False,
            "is_partial": False,
            "is_complete": False
        }
    
    def _is_valid_abbreviation(self, input_str: str) -> bool:
        """
        检查是否是有效的缩写输入
        
        Args:
            input_str: 输入字符串
        
        Returns:
            是否是有效缩写
        """
        if len(input_str) < 2:
            return False
        
        # 定义常见的缩写映射
        abbreviation_mappings = {
            "cf": ["chi", "fan"],  # 吃饭
            "hs": ["he", "shui"],  # 喝水
            "sb": ["san", "bu"],   # 散步
            "cs": ["ce", "suo"],   # 厕所
            "t": ["tou", "teng"],  # 头疼
            "b": ["bu", "hao"],    # 不好
            "h": ["hao", "ma"],    # 好吗
            "x": ["xie", "xie"],   # 谢谢
            "z": ["zai", "jian"],  # 再见
            "n": ["ni", "hao"],    # 你好
            "w": ["wo", "yao"],    # 我要
            "k": ["ke", "yi"],     # 可以
            "l": ["lai", "le"],    # 来了
            "q": ["qu", "le"],     # 去了
            "d": ["dui", "le"],    # 对了
            "g": ["gei", "wo"],    # 给我
            "j": ["jiu", "ming"],  # 救命
            "y": ["yi", "sheng"],  # 医生
            "m": ["ma", "ma"],     # 妈妈
            "b": ["ba", "ba"],     # 爸爸
        }
        
        return input_str.lower() in abbreviation_mappings
    
    def get_pinyin_suggestions(self, input_str: str) -> List[str]:
        """
        获取拼音建议列表

        Args:
            input_str: 输入字符串

        Returns:
            建议的拼音列表
        """
        if not input_str:
            return []

        suggestions = []

        # 查找以输入字符串开头的拼音
        for pinyin in sorted(self.valid_pinyin):
            if pinyin.startswith(input_str):
                suggestions.append(pinyin)

                # 限制建议数量
                if len(suggestions) >= 10:
                    break
        
        # 新增：为缩写输入提供拼音建议
        if len(input_str) >= 2:
            abbreviation_suggestions = self._get_abbreviation_suggestions(input_str)
            suggestions.extend(abbreviation_suggestions)

        return suggestions
    
    def _get_abbreviation_suggestions(self, input_str: str) -> List[str]:
        """
        为缩写输入提供拼音建议
        
        Args:
            input_str: 输入字符串
        
        Returns:
            拼音建议列表
        """
        # 定义常见的缩写映射
        abbreviation_mappings = {
            "cf": ["chi", "fan"],  # 吃饭
            "hs": ["he", "shui"],  # 喝水
            "sb": ["san", "bu"],   # 散步
            "cs": ["ce", "suo"],   # 厕所
            "t": ["tou", "teng"],  # 头疼
            "b": ["bu", "hao"],    # 不好
            "h": ["hao", "ma"],    # 好吗
            "x": ["xie", "xie"],   # 谢谢
            "z": ["zai", "jian"],  # 再见
            "n": ["ni", "hao"],    # 你好
            "w": ["wo", "yao"],    # 我要
            "k": ["ke", "yi"],     # 可以
            "l": ["lai", "le"],    # 来了
            "q": ["qu", "le"],     # 去了
            "d": ["dui", "le"],    # 对了
            "g": ["gei", "wo"],    # 给我
            "j": ["jiu", "ming"],  # 救命
            "y": ["yi", "sheng"],  # 医生
            "m": ["ma", "ma"],     # 妈妈
            "b": ["ba", "ba"],     # 爸爸
        }
        
        if input_str.lower() in abbreviation_mappings:
            return abbreviation_mappings[input_str.lower()]
        
        return []
    
    def get_characters_for_pinyin(self, pinyin: str) -> List[str]:
        """
        获取指定拼音对应的汉字列表
        
        Args:
            pinyin: 拼音字符串
        
        Returns:
            汉字列表
        """
        if pinyin in self.pinyin_dict:
            return self.pinyin_dict[pinyin]
        return []
    
    def split_pinyin_sequence(self, sequence: str) -> List[str]:
        """
        分割拼音序列
        
        Args:
            sequence: 拼音序列字符串
        
        Returns:
            分割后的拼音列表
        """
        if not sequence:
            return []
        
        # 简单的贪婪匹配算法
        result = []
        i = 0
        
        while i < len(sequence):
            # 尝试匹配最长的有效拼音
            matched = False
            
            for length in range(min(6, len(sequence) - i), 0, -1):
                candidate = sequence[i:i + length]
                
                if candidate in self.valid_pinyin:
                    result.append(candidate)
                    i += length
                    matched = True
                    break
            
            if not matched:
                # 如果没有匹配到有效拼音，跳过当前字符
                i += 1
        
        return result
    
    def auto_complete_pinyin(self, partial_pinyin: str) -> Optional[str]:
        """
        自动补全拼音
        
        Args:
            partial_pinyin: 部分拼音
        
        Returns:
            补全的拼音，如果无法补全则返回None
        """
        if not partial_pinyin:
            return None
        
        # 查找唯一匹配的拼音
        matches = [p for p in self.valid_pinyin if p.startswith(partial_pinyin)]
        
        if len(matches) == 1:
            return matches[0]
        
        return None
    
    def get_input_statistics(self) -> Dict[str, Any]:
        """
        获取输入统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "current_input": self.current_input,
            "input_length": len(self.current_input),
            "is_valid": self.validate_pinyin_input(self.current_input)["is_valid"],
            "available_characters": len(self.get_characters_for_pinyin(self.current_input)),
            "suggestions_count": len(self.get_pinyin_suggestions(self.current_input)),
            "history_count": len(self.input_history)
        }
    
    def add_to_history(self, pinyin: str):
        """
        添加到输入历史
        
        Args:
            pinyin: 拼音字符串
        """
        if pinyin and pinyin not in self.input_history:
            self.input_history.append(pinyin)
            
            # 限制历史记录数量
            if len(self.input_history) > 50:
                self.input_history.pop(0)
    
    def get_history(self) -> List[str]:
        """获取输入历史"""
        return self.input_history.copy()
    
    def clear_history(self):
        """清空输入历史"""
        self.input_history.clear()
        logger.info("输入历史已清空")
    
    def is_valid_pinyin_character(self, char: str) -> bool:
        """
        检查字符是否是有效的拼音字符
        
        Args:
            char: 字符
        
        Returns:
            是否有效
        """
        return char.isalpha() and char.lower() in 'abcdefghijklmnopqrstuvwxyz'
    
    def get_current_input(self) -> str:
        """获取当前输入"""
        return self.current_input
    
    def set_current_input(self, input_str: str):
        """
        设置当前输入
        
        Args:
            input_str: 输入字符串
        """
        if self.validate_pinyin_input(input_str)["is_valid"]:
            self.current_input = input_str
        else:
            logger.warning(f"尝试设置无效的拼音输入: {input_str}")
    
    def get_completion_candidates(self, input_str: str) -> List[Tuple[str, int]]:
        """
        获取补全候选项及其优先级
        
        Args:
            input_str: 输入字符串
        
        Returns:
            (候选项, 优先级) 的列表，优先级越高越靠前
        """
        if not input_str:
            return []
        
        candidates = []
        
        for pinyin in self.valid_pinyin:
            if pinyin.startswith(input_str) and pinyin != input_str:
                # 计算优先级：越短的拼音优先级越高
                priority = 100 - len(pinyin)
                
                # 如果在历史记录中，提高优先级
                if pinyin in self.input_history:
                    priority += 50
                
                candidates.append((pinyin, priority))
        
        # 按优先级排序
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        return candidates[:10]  # 返回前10个候选项
