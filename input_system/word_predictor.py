"""
词汇预测模块
基于拼音输入预测中文词汇，提供候选词功能
"""

from typing import List, Dict, Tuple, Optional, Any
import json
import os
from collections import defaultdict, Counter

from utils.logger import get_logger
from utils.file_utils import load_dictionary, load_json

logger = get_logger(__name__)


class WordPredictor:
    """词汇预测器"""
    
    def __init__(self):
        """初始化词汇预测器"""
        # 加载THUOCL优化词典
        self.pinyin_dict = load_dictionary("pinyin")
        
        # 尝试加载单字母预测词典
        try:
            self.single_letter_dict = load_json("data/single_letter_predictions.json")
        except:
            self.single_letter_dict = {}
            logger.warning("无法加载单字母预测词典")
        
        if not self.pinyin_dict:
            logger.error("无法加载拼音词典")
            self.pinyin_dict = {}
        
        # 构建词频统计
        self.word_frequency = self._build_word_frequency()
        
        # 用户使用历史（增强记忆功能）
        self.user_history = Counter()
        self.recent_selections = []
        self.frequent_words = Counter()  # 高频词汇统计
        
        # 上下文信息
        self.context_words = []
        
        # 智能联想功能
        self.context_associations = self._build_context_associations()
        self.quick_phrases = self._build_quick_phrases()
        self.word_combinations = self._build_word_combinations()
        
        # 加载用户历史（如果存在）
        self._load_user_history()
        
        logger.info(f"THUOCL词汇预测器初始化完成，词频统计包含 {len(self.word_frequency)} 个词")
    
    def _load_user_history(self):
        """加载用户历史数据"""
        try:
            history_file = "data/user_history.json"
            if os.path.exists(history_file):
                with open(history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.user_history = Counter(data.get('user_history', {}))
                    self.recent_selections = data.get('recent_selections', [])
                    self.frequent_words = Counter(data.get('frequent_words', {}))
                logger.info("用户历史数据加载成功")
        except Exception as e:
            logger.warning(f"加载用户历史失败: {e}")
    
    def _save_user_history(self):
        """保存用户历史数据"""
        try:
            history_file = "data/user_history.json"
            data = {
                'user_history': dict(self.user_history),
                'recent_selections': self.recent_selections,
                'frequent_words': dict(self.frequent_words)
            }
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.debug("用户历史数据保存成功")
        except Exception as e:
            logger.error(f"保存用户历史失败: {e}")
    
    def _build_word_frequency(self) -> Dict[str, int]:
        """
        构建针对瘫痪病人优化的词频统计
        
        Returns:
            词频字典
        """
        frequency = defaultdict(int)
        
        # 瘫痪病人高频词汇分类及权重
        disability_categories = {
            "basic_needs": 1000,      # 基本需求
            "medical": 900,            # 医疗相关
            "emergency": 950,          # 紧急情况
            "daily_activities": 800,   # 日常活动
            "emotions": 700,           # 情感表达
            "communication": 850,      # 沟通交流
            "body_parts": 600,         # 身体部位
            "time": 500,               # 时间表达
            "numbers": 400             # 数字表达
        }
        
        # 遍历所有词汇，计算词频
        for pinyin, words in self.pinyin_dict.items():
            for word in words:
                base_frequency = 100  # 基础频率
                
                # 检查是否属于瘫痪病人特定类别
                for category, weight in disability_categories.items():
                    if self._is_disability_word(word, category):
                        base_frequency = max(base_frequency, weight)
                        break
                
                # 单字优先
                if len(word) == 1:
                    base_frequency = max(base_frequency, 300)  # 单字优先
                
                frequency[word] = base_frequency
        
        return dict(frequency)
    
    def _is_disability_word(self, word: str, category: str) -> bool:
        """
        检查词汇是否属于瘫痪病人特定类别
        
        Args:
            word: 词汇
            category: 类别
        
        Returns:
            是否属于该类别
        """
        # 瘫痪病人高频词汇分类
        disability_words = {
            "basic_needs": {
                "吃", "喝", "睡", "醒", "疼", "痒", "冷", "热", "饿", "渴",
                "累", "困", "舒服", "不舒服", "好", "不好", "可以", "不可以",
                "要", "不要", "想", "不想", "能", "不能", "会", "不会"
            },
            "medical": {
                "医生", "护士", "药", "打针", "输液", "检查", "治疗", "康复",
                "医院", "诊所", "急救", "救护车", "手术", "住院", "出院", "复查",
                "头疼", "肚子疼", "牙疼", "发烧", "感冒", "咳嗽", "流鼻涕", "打喷嚏",
                "恶心", "头晕", "胸闷", "心慌", "无力", "麻木", "抽搐", "痉挛"
            },
            "emergency": {
                "帮助", "救命", "紧急", "危险", "小心", "快", "慢", "停",
                "报警", "火警", "急救", "家人", "朋友", "联系", "疼", "不舒服",
                "呼吸困难", "胸闷", "心慌", "无力", "摔倒", "出血", "骨折", "昏迷"
            },
            "daily_activities": {
                "起床", "睡觉", "洗澡", "刷牙", "洗脸", "穿衣服", "脱衣服",
                "上厕所", "吃饭", "喝水", "吃药", "锻炼", "休息", "看电视",
                "听音乐", "读书", "写字", "画画", "散步", "运动", "按摩"
            },
            "emotions": {
                "高兴", "开心", "快乐", "兴奋", "满意", "舒服", "轻松", "愉快",
                "难过", "伤心", "痛苦", "失望", "沮丧", "郁闷", "烦恼", "担心",
                "生气", "愤怒", "恼火", "不满", "讨厌", "厌烦", "无聊", "疲倦",
                "害怕", "紧张", "焦虑", "不安", "恐惧", "惊讶", "震惊", "困惑"
            },
            "communication": {
                "你好", "再见", "谢谢", "不客气", "对不起", "没关系", "请", "麻烦",
                "早上好", "晚安", "祝你好运", "生日快乐", "新年快乐", "恭喜",
                "欢迎", "加油", "辛苦了", "保重", "小心", "慢走", "我", "你", "他",
                "她", "我们", "你们", "他们", "她们", "是", "不是", "有", "没有"
            },
            "body_parts": {
                "头", "脸", "眼睛", "鼻子", "嘴巴", "耳朵", "头发", "眉毛",
                "脖子", "肩膀", "胳膊", "手", "手指", "胸", "背", "腰",
                "腿", "脚", "脚趾", "心脏", "肺", "胃", "肝", "肾",
                "手臂", "大腿", "小腿", "关节", "肌肉", "神经", "血管"
            },
            "time": {
                "现在", "刚才", "马上", "等会", "一会", "今天", "明天", "昨天",
                "上午", "下午", "晚上", "中午", "早上", "夜里", "白天", "黑夜",
                "年", "月", "日", "星期", "小时", "分钟", "秒", "时间"
            },
            "numbers": {
                "零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
                "十一", "十二", "二十", "三十", "一百", "一千", "一万", "第一", "第二",
                "一半", "全部", "一些", "很多", "很少", "几个", "几个", "第一", "最后"
            }
        }
        
        return word in disability_words.get(category, set())
    
    def _build_context_associations(self) -> Dict[str, List[str]]:
        """
        构建上下文联想词典
        
        Returns:
            上下文联想字典
        """
        associations = {
            # 人称代词联想
            "我": ["是", "想", "要", "能", "会", "有", "在", "的", "了"],
            "你": ["好", "是", "有", "要", "能", "会", "在", "的", "了"],
            "他": ["是", "有", "在", "要", "能", "会", "的", "了"],
            "她": ["是", "有", "在", "要", "能", "会", "的", "了"],
            
            # 动词联想
            "想": ["要", "去", "做", "吃", "喝", "睡", "走", "坐", "站"],
            "要": ["吃", "喝", "睡", "走", "坐", "站", "去", "来", "看"],
            "能": ["吃", "喝", "睡", "走", "坐", "站", "去", "来", "看"],
            "会": ["吃", "喝", "睡", "走", "坐", "站", "去", "来", "看"],
            
            # 医疗相关联想
            "疼": ["的", "了", "很", "非常", "特别", "难受", "不舒服"],
            "药": ["吃", "喝", "要", "需要", "给", "拿", "买"],
            "医生": ["来", "去", "叫", "找", "看", "检查", "治疗"],
            "护士": ["来", "去", "叫", "找", "看", "打针", "输液"],
            
            # 情感联想
            "好": ["的", "了", "很", "非常", "特别", "谢谢", "再见"],
            "不好": ["的", "了", "很", "非常", "特别", "难受", "不舒服"],
            "舒服": ["的", "了", "很", "非常", "特别", "谢谢"],
            "不舒服": ["的", "了", "很", "非常", "特别", "难受"],
            
            # 时间联想
            "现在": ["是", "要", "去", "来", "看", "做", "吃", "喝"],
            "今天": ["是", "要", "去", "来", "看", "做", "吃", "喝"],
            "明天": ["要", "去", "来", "看", "做", "吃", "喝"],
            
            # 地点联想
            "这里": ["是", "有", "在", "来", "去", "看"],
            "那里": ["是", "有", "在", "来", "去", "看"],
            "医院": ["去", "来", "在", "看", "检查", "治疗"],
            "家": ["在", "回", "去", "来", "看", "休息"],
            
            # 否定词联想
            "不": ["想", "要", "能", "会", "去", "来", "看", "做", "吃", "喝"],
            "没": ["有", "去", "来", "看", "做", "吃", "喝"],
            "别": ["去", "来", "看", "做", "吃", "喝", "走"],
            
            # 程度词联想
            "很": ["好", "坏", "疼", "难受", "舒服", "不舒服", "累", "困"],
            "非常": ["好", "坏", "疼", "难受", "舒服", "不舒服", "累", "困"],
            "特别": ["好", "坏", "疼", "难受", "舒服", "不舒服", "累", "困"]
        }
        
        return associations
    
    def _build_quick_phrases(self) -> Dict[str, List[str]]:
        """
        构建快速短语词典
        
        Returns:
            快速短语字典
        """
        phrases = {
            # 基本需求短语
            "w": ["我要", "我想", "我能", "我会", "我有", "我在"],
            "n": ["你好", "你能", "你会", "你有", "你在", "你要"],
            "t": ["他是", "他有", "他在", "他要", "他能", "我会"],
            "s": ["是的", "不是", "说是", "事是", "时是", "手是"],
            
            # 医疗短语
            "y": ["医生", "药", "要", "有", "也", "一", "医"],
            "t": ["头疼", "他", "她", "它", "天", "头", "疼"],
            "b": ["不好", "不", "把", "被", "比", "病", "帮"],
            "h": ["喝水", "好", "会", "还", "很", "和", "后"],
            
            # 情感短语
            "x": ["想", "下", "小", "心", "行", "学", "先"],
            "g": ["高兴", "给", "高", "工", "国", "过", "关"],
            "n": ["难过", "你", "能", "那", "年", "内", "男"],
            "k": ["可以", "看", "开", "快", "困"],
            
            # 动作短语
            "z": ["在", "这", "中", "走", "坐", "站", "住"],
            "q": ["去", "请", "轻", "起", "千", "潜"],
            "l": ["来", "了", "里", "两", "力", "冷", "累"],
            "d": ["的", "地", "得", "大", "多", "都", "对"]
        }
        
        return phrases
    
    def _build_word_combinations(self) -> Dict[str, List[str]]:
        """
        构建词汇组合词典
        
        Returns:
            词汇组合字典
        """
        combinations = {
            # 常用组合
            "我": ["是", "想", "要", "能", "会", "有", "在"],
            "你": ["好", "是", "有", "要", "能", "会", "在"],
            "他": ["是", "有", "在", "要", "能", "会"],
            "她": ["是", "有", "在", "要", "能", "会"],
            
            # 医疗组合
            "我": ["疼", "难受", "不舒服", "想", "要", "能"],
            "医生": ["来", "去", "叫", "找", "看", "检查"],
            "护士": ["来", "去", "叫", "找", "看", "打针"],
            "药": ["吃", "喝", "要", "需要", "给", "拿"],
            
            # 情感组合
            "我": ["好", "不好", "舒服", "不舒服", "累", "困"],
            "你": ["好", "不好", "舒服", "不舒服", "累", "困"],
            "他": ["好", "不好", "舒服", "不舒服", "累", "困"],
            
            # 动作组合
            "我": ["想", "要", "能", "会", "去", "来", "看"],
            "你": ["想", "要", "能", "会", "去", "来", "看"],
            "他": ["想", "要", "能", "会", "去", "来", "看"]
        }
        
        return combinations
    
    def predict_words(self, pinyin: str, max_candidates: int = 9) -> List[Tuple[str, float]]:
        """
        根据拼音预测词汇（针对瘫痪病人优化，增强智能联想）

        Args:
            pinyin: 拼音字符串
            max_candidates: 最大候选词数量

        Returns:
            (词汇, 置信度) 的列表
        """
        if not pinyin:
            return []

        candidates = []

        # 单字母快速预测（针对瘫痪病人）
        if len(pinyin) == 1 and pinyin in self.single_letter_dict:
            single_letter_candidates = self._get_single_letter_predictions(pinyin)
            candidates.extend(single_letter_candidates)
            
            # 添加快速短语联想
            quick_phrase_candidates = self._get_quick_phrase_predictions(pinyin)
            candidates.extend(quick_phrase_candidates)

        # 新增：缩写输入预测
        if len(pinyin) >= 2:
            abbreviation_candidates = self._get_abbreviation_predictions(pinyin)
            candidates.extend(abbreviation_candidates)

        # 直接匹配
        direct_matches = self._get_direct_matches(pinyin)
        candidates.extend(direct_matches)

        # 如果没有直接匹配，尝试前缀匹配
        if not direct_matches:
            prefix_matches = self._get_prefix_matches(pinyin)
            candidates.extend(prefix_matches)

        # 模糊匹配
        fuzzy_matches = self._get_fuzzy_matches(pinyin)
        candidates.extend(fuzzy_matches)

        # 上下文联想匹配（新增功能）
        context_matches = self._get_context_association_matches(pinyin)
        candidates.extend(context_matches)

        # 词汇组合匹配（新增功能）
        combination_matches = self._get_word_combination_matches(pinyin)
        candidates.extend(combination_matches)

        # 去重并排序
        final_candidates = self._deduplicate_and_rank(candidates)
        
        return final_candidates[:max_candidates]
    
    def _get_single_letter_predictions(self, letter: str) -> List[Tuple[str, float]]:
        """
        获取单字母预测（针对瘫痪病人快速输入）
        
        Args:
            letter: 单个字母
        
        Returns:
            预测词汇列表
        """
        candidates = []
        
        if letter in self.single_letter_dict:
            words = self.single_letter_dict[letter]
            for word in words:
                # 单字母预测给予高置信度
                confidence = self._calculate_confidence(word, letter, "single_letter")
                candidates.append((word, confidence))
        
        return candidates
    
    def _get_quick_phrase_predictions(self, letter: str) -> List[Tuple[str, float]]:
        """
        获取快速短语预测（针对瘫痪病人快速输入）
        
        Args:
            letter: 单个字母
        
        Returns:
            快速短语预测列表
        """
        candidates = []
        
        if letter in self.quick_phrases:
            phrases = self.quick_phrases[letter]
            for phrase in phrases:
                # 快速短语给予高置信度
                confidence = self._calculate_confidence(phrase, letter, "quick_phrase")
                candidates.append((phrase, confidence))
        
        return candidates
    
    def _get_abbreviation_predictions(self, abbreviation: str) -> List[Tuple[str, float]]:
        """
        为缩写输入提供词汇预测
        
        Args:
            abbreviation: 缩写字符串
        
        Returns:
            (词汇, 置信度) 的列表
        """
        # 定义常见的缩写映射
        abbreviation_mappings = {
            "cf": ["吃饭", "吃药", "检查", "复查"],  # 吃饭相关
            "hs": ["喝水", "喝水"],  # 喝水
            "sb": ["散步", "散步"],  # 散步
            "cs": ["厕所", "厕所"],  # 厕所
            "t": ["头疼", "头疼"],  # 头疼
            "b": ["不好", "不好"],  # 不好
            "h": ["好吗", "好吗"],  # 好吗
            "x": ["谢谢", "谢谢"],  # 谢谢
            "z": ["再见", "再见"],  # 再见
            "n": ["你好", "你好"],  # 你好
            "w": ["我要", "我要"],  # 我要
            "k": ["可以", "可以"],  # 可以
            "l": ["来了", "来了"],  # 来了
            "q": ["去了", "去了"],  # 去了
            "d": ["对了", "对了"],  # 对了
            "g": ["给我", "给我"],  # 给我
            "j": ["救命", "救命"],  # 救命
            "y": ["医生", "医生"],  # 医生
            "m": ["妈妈", "妈妈"],  # 妈妈
            "b": ["爸爸", "爸爸"],  # 爸爸
        }
        
        if abbreviation.lower() in abbreviation_mappings:
            words = abbreviation_mappings[abbreviation.lower()]
            return [(word, 0.9) for word in words]  # 高置信度
        
        return []
    
    def _get_direct_matches(self, pinyin: str) -> List[Tuple[str, float]]:
        """
        获取直接匹配的词汇
        
        Args:
            pinyin: 拼音字符串
        
        Returns:
            匹配的词汇列表
        """
        matches = []
        
        if pinyin in self.pinyin_dict:
            for word in self.pinyin_dict[pinyin]:
                # 计算置信度
                confidence = self._calculate_confidence(word, pinyin, "direct")
                matches.append((word, confidence))
        
        return matches

    def _get_prefix_matches(self, pinyin: str) -> List[Tuple[str, float]]:
        """
        获取前缀匹配的词汇（用于部分拼音输入）

        Args:
            pinyin: 部分拼音字符串

        Returns:
            匹配的词汇列表
        """
        matches = []

        # 查找以输入拼音开头的完整拼音
        matching_pinyins = []
        for full_pinyin in self.pinyin_dict.keys():
            if full_pinyin.startswith(pinyin) and full_pinyin != pinyin:
                matching_pinyins.append(full_pinyin)

        # 按拼音长度排序，优先显示较短的拼音对应的词汇
        matching_pinyins.sort(key=len)

        # 为每个匹配的拼音获取词汇
        for full_pinyin in matching_pinyins[:5]:  # 限制最多5个拼音
            if full_pinyin in self.pinyin_dict:
                for word in self.pinyin_dict[full_pinyin][:3]:  # 每个拼音最多3个词
                    confidence = self._calculate_confidence(word, pinyin, "prefix")
                    matches.append((word, confidence))

        return matches

    def _get_fuzzy_matches(self, pinyin: str) -> List[Tuple[str, float]]:
        """
        获取模糊匹配的词汇
        
        Args:
            pinyin: 拼音字符串
        
        Returns:
            模糊匹配的词汇列表
        """
        matches = []
        
        # 查找相似的拼音
        similar_pinyin = self._find_similar_pinyin(pinyin)
        
        for similar in similar_pinyin:
            if similar in self.pinyin_dict:
                for word in self.pinyin_dict[similar]:
                    confidence = self._calculate_confidence(word, pinyin, "fuzzy")
                    matches.append((word, confidence))
        
        return matches
    
    def _get_context_association_matches(self, pinyin: str) -> List[Tuple[str, float]]:
        """
        获取基于上下文联想的匹配词汇
        
        Args:
            pinyin: 拼音字符串
        
        Returns:
            上下文联想匹配的词汇列表
        """
        matches = []
        
        if not self.context_associations:
            return matches
        
        # 获取最近的上下文词汇
        last_word = self.context_words[-1] if self.context_words else ""
        
        # 查找上下文联想候选词
        context_candidates = self._find_context_association_candidates(last_word, pinyin)
        
        for word in context_candidates:
            confidence = self._calculate_confidence(word, pinyin, "context_association")
            matches.append((word, confidence))
        
        return matches
    
    def _find_context_association_candidates(self, last_word: str, pinyin: str) -> List[str]:
        """
        基于上下文联想查找候选词
        
        Args:
            last_word: 上一个词
            pinyin: 当前拼音
        
        Returns:
            候选词列表
        """
        candidates = []
        
        if last_word in self.context_associations:
            for candidate in self.context_associations[last_word]:
                # 检查候选词是否与拼音匹配
                if self._word_matches_pinyin(candidate, pinyin):
                    candidates.append(candidate)
        
        return candidates
    
    def _get_word_combination_matches(self, pinyin: str) -> List[Tuple[str, float]]:
        """
        获取基于词汇组合的匹配词汇
        
        Args:
            pinyin: 拼音字符串
        
        Returns:
            词汇组合匹配的词汇列表
        """
        matches = []
        
        if not self.word_combinations:
            return matches
        
        # 基于词汇组合的简单预测
        last_word = self.context_words[-1] if self.context_words else ""
        
        # 查找常见的词汇搭配
        combination_candidates = self._find_word_combination_candidates(last_word, pinyin)
        
        for word in combination_candidates:
            confidence = self._calculate_confidence(word, pinyin, "word_combination")
            matches.append((word, confidence))
        
        return matches
    
    def _find_similar_pinyin(self, pinyin: str) -> List[str]:
        """
        查找相似的拼音
        
        Args:
            pinyin: 目标拼音
        
        Returns:
            相似拼音列表
        """
        similar = []
        
        for p in self.pinyin_dict.keys():
            # 简单的相似度计算
            if self._pinyin_similarity(pinyin, p) > 0.7:
                similar.append(p)
        
        return similar[:5]  # 限制数量
    
    def _pinyin_similarity(self, p1: str, p2: str) -> float:
        """
        计算拼音相似度
        
        Args:
            p1, p2: 两个拼音
        
        Returns:
            相似度 (0.0-1.0)
        """
        if p1 == p2:
            return 1.0
        
        # 简单的编辑距离相似度
        max_len = max(len(p1), len(p2))
        if max_len == 0:
            return 1.0
        
        # 计算公共前缀长度
        common_prefix = 0
        for i in range(min(len(p1), len(p2))):
            if p1[i] == p2[i]:
                common_prefix += 1
            else:
                break
        
        return common_prefix / max_len
    
    def _find_context_candidates(self, last_word: str, pinyin: str) -> List[str]:
        """
        基于上下文查找候选词
        
        Args:
            last_word: 上一个词
            pinyin: 当前拼音
        
        Returns:
            候选词列表
        """
        candidates = []
        
        # 简单的上下文规则
        context_rules = {
            "我": ["是", "要", "想", "有", "没有", "会", "不会"],
            "你": ["好", "是", "要", "想", "有", "没有"],
            "他": ["是", "要", "想", "有", "没有", "会", "不会"],
            "今天": ["天气", "很好", "下雨", "晴天"],
            "明天": ["天气", "很好", "下雨", "晴天"],
            "现在": ["几点", "时间", "很晚", "很早"]
        }
        
        if last_word in context_rules:
            for candidate in context_rules[last_word]:
                # 检查候选词是否与拼音匹配
                if self._word_matches_pinyin(candidate, pinyin):
                    candidates.append(candidate)
        
        return candidates
    
    def _find_word_combination_candidates(self, last_word: str, pinyin: str) -> List[str]:
        """
        基于词汇组合查找候选词
        
        Args:
            last_word: 上一个词
            pinyin: 当前拼音
        
        Returns:
            候选词列表
        """
        candidates = []
        
        # 简单的词汇组合规则
        combination_rules = {
            "我": ["是", "想", "要", "能", "会", "有", "在"],
            "你": ["好", "是", "有", "要", "能", "会", "在"],
            "他": ["是", "有", "在", "要", "能", "会"],
            "她": ["是", "有", "在", "要", "能", "会"],
            "医生": ["来", "去", "叫", "找", "看", "检查"],
            "护士": ["来", "去", "叫", "找", "看", "打针"],
            "药": ["吃", "喝", "要", "需要", "给", "拿"],
            "好": ["不好", "舒服", "不舒服", "累", "困"],
            "不好": ["舒服", "不舒服", "累", "困"],
            "舒服": ["不舒服", "累", "困"],
            "不舒服": ["累", "困"],
            "想": ["要", "能", "会", "去", "来", "看"],
            "要": ["能", "会", "去", "来", "看"],
            "能": ["会", "去", "来", "看"]
        }
        
        if last_word in combination_rules:
            for candidate in combination_rules[last_word]:
                # 检查候选词是否与拼音匹配
                if self._word_matches_pinyin(candidate, pinyin):
                    candidates.append(candidate)
        
        return candidates
    
    def _word_matches_pinyin(self, word: str, pinyin: str) -> bool:
        """
        检查词汇是否与拼音匹配
        
        Args:
            word: 词汇
            pinyin: 拼音
        
        Returns:
            是否匹配
        """
        # 简化的匹配逻辑
        for p, words in self.pinyin_dict.items():
            if word in words and (p == pinyin or p.startswith(pinyin)):
                return True
        return False
    
    def _calculate_confidence(self, word: str, pinyin: str, match_type: str) -> float:
        """
        计算词汇的置信度（针对瘫痪病人优化）
        
        Args:
            word: 词汇
            pinyin: 拼音
            match_type: 匹配类型
        
        Returns:
            置信度 (0.0-1.0)
        """
        base_confidence = 0.5
        
        # 根据匹配类型调整基础置信度
        if match_type == "single_letter":
            base_confidence = 0.95  # 单字母预测最高优先级
        elif match_type == "direct":
            base_confidence = 0.9
        elif match_type == "prefix":
            base_confidence = 0.8
        elif match_type == "fuzzy":
            base_confidence = 0.6
        elif match_type == "context":
            base_confidence = 0.7
        elif match_type == "context_association":
            base_confidence = 0.75 # 上下文联想优先级
        elif match_type == "word_combination":
            base_confidence = 0.8 # 词汇组合优先级
        elif match_type == "quick_phrase":
            base_confidence = 0.9 # 快速短语最高优先级
        
        # 根据词频调整
        frequency_bonus = 0.0
        if word in self.word_frequency:
            # 归一化词频到0-0.3范围
            max_freq = max(self.word_frequency.values()) if self.word_frequency else 1
            frequency_bonus = (self.word_frequency[word] / max_freq) * 0.3
        
        # 根据用户历史调整（增强记忆功能）
        history_bonus = 0.0
        if word in self.user_history:
            # 归一化历史使用次数到0-0.25范围
            max_usage = max(self.user_history.values()) if self.user_history else 1
            history_bonus = (self.user_history[word] / max_usage) * 0.25
        
        # 高频词汇额外加分
        frequent_bonus = 0.0
        if word in self.frequent_words:
            max_frequent = max(self.frequent_words.values()) if self.frequent_words else 1
            frequent_bonus = (self.frequent_words[word] / max_frequent) * 0.15
        
        # 最近选择的词汇获得额外加分
        recent_bonus = 0.0
        if word in self.recent_selections[-10:]:  # 最近10个选择
            recent_bonus = 0.1
        
        # 检查是否为瘫痪病人高频词汇
        disability_bonus = 0.0
        if self._is_disability_word(word, "basic_needs") or self._is_disability_word(word, "emergency"):
            disability_bonus = 0.2  # 基本需求和紧急情况词汇额外加分
        
        final_confidence = min(1.0, base_confidence + frequency_bonus + history_bonus + 
                              frequent_bonus + recent_bonus + disability_bonus)
        
        return final_confidence
    
    def _deduplicate_and_rank(self, candidates: List[Tuple[str, float]]) -> List[Tuple[str, float]]:
        """
        去重并排序候选词
        
        Args:
            candidates: 候选词列表
        
        Returns:
            去重排序后的候选词列表
        """
        # 去重，保留最高置信度
        word_confidence = {}
        for word, confidence in candidates:
            if word not in word_confidence or confidence > word_confidence[word]:
                word_confidence[word] = confidence
        
        # 转换回列表并排序
        result = [(word, confidence) for word, confidence in word_confidence.items()]
        result.sort(key=lambda x: x[1], reverse=True)
        
        return result
    
    def add_user_selection(self, word: str, pinyin: str):
        """
        记录用户选择（增强记忆功能）
        
        Args:
            word: 选择的词汇
            pinyin: 对应的拼音
        """
        # 更新用户历史
        self.user_history[word] += 1
        
        # 更新高频词汇统计
        self.frequent_words[word] += 1
        
        # 更新最近选择
        self.recent_selections.append(word)
        if len(self.recent_selections) > 50:
            self.recent_selections.pop(0)
        
        # 更新上下文
        self.context_words.append(word)
        if len(self.context_words) > 10:
            self.context_words.pop(0)
        
        # 保存用户历史
        try:
            # 保存用户历史数据
            self._save_user_history()
            logger.info("用户历史数据保存成功")
        except Exception as e:
            logger.error(f"保存用户历史数据失败: {e}")
    
    def get_word_suggestions(self, partial_input: str) -> List[str]:
        """
        获取词汇建议
        
        Args:
            partial_input: 部分输入
        
        Returns:
            建议词汇列表
        """
        suggestions = []
        
        # 基于部分输入查找匹配的词汇
        for word in self.word_frequency.keys():
            if word.startswith(partial_input):
                suggestions.append(word)
        
        # 按频率排序
        suggestions.sort(key=lambda w: self.word_frequency.get(w, 0), reverse=True)
        
        return suggestions[:10]
    
    def clear_context(self):
        """清空上下文"""
        self.context_words.clear()
        logger.info("上下文已清空")
    
    def get_prediction_statistics(self) -> Dict[str, Any]:
        """
        获取预测统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "total_predictions": len(self.recent_selections),
            "user_history_size": len(self.user_history),
            "frequent_words_count": len(self.frequent_words),
            "context_words_count": len(self.context_words),
            "context_associations_count": len(self.context_associations),
            "quick_phrases_count": len(self.quick_phrases),
            "word_combinations_count": len(self.word_combinations),
            "single_letter_dict_size": len(self.single_letter_dict),
            "pinyin_dict_size": len(self.pinyin_dict)
        }
    
    def get_enhanced_prediction_statistics(self) -> Dict[str, Any]:
        """
        获取增强预测统计信息（包含智能联想功能）
        
        Returns:
            增强统计信息字典
        """
        stats = self.get_prediction_statistics()
        
        # 添加智能联想相关统计
        enhanced_stats = {
            **stats,
            "context_association_hits": self._count_context_association_hits(),
            "quick_phrase_hits": self._count_quick_phrase_hits(),
            "word_combination_hits": self._count_word_combination_hits(),
            "single_letter_hits": self._count_single_letter_hits(),
            "total_input_reduction": self._calculate_input_reduction()
        }
        
        return enhanced_stats
    
    def _count_context_association_hits(self) -> int:
        """统计上下文联想命中次数"""
        # 这里可以添加具体的统计逻辑
        return len([s for s in self.recent_selections if "context_association" in str(s)])
    
    def _count_quick_phrase_hits(self) -> int:
        """统计快速短语命中次数"""
        return len([s for s in self.recent_selections if "quick_phrase" in str(s)])
    
    def _count_word_combination_hits(self) -> int:
        """统计词汇组合命中次数"""
        return len([s for s in self.recent_selections if "word_combination" in str(s)])
    
    def _count_single_letter_hits(self) -> int:
        """统计单字母预测命中次数"""
        return len([s for s in self.recent_selections if "single_letter" in str(s)])
    
    def _calculate_input_reduction(self) -> float:
        """计算输入次数减少比例"""
        if not self.recent_selections:
            return 0.0
        
        # 简单的输入减少计算
        total_selections = len(self.recent_selections)
        enhanced_predictions = (
            self._count_context_association_hits() +
            self._count_quick_phrase_hits() +
            self._count_word_combination_hits() +
            self._count_single_letter_hits()
        )
        
        if total_selections == 0:
            return 0.0
        
        return (enhanced_predictions / total_selections) * 100
    
    def export_user_data(self) -> Dict[str, Any]:
        """
        导出用户数据
        
        Returns:
            用户数据字典
        """
        return {
            "user_history": dict(self.user_history),
            "recent_selections": self.recent_selections,
            "context_words": self.context_words
        }
    
    def import_user_data(self, data: Dict[str, Any]):
        """
        导入用户数据
        
        Args:
            data: 用户数据字典
        """
        try:
            if "user_history" in data:
                self.user_history = Counter(data["user_history"])
            
            if "recent_selections" in data:
                self.recent_selections = data["recent_selections"]
            
            if "context_words" in data:
                self.context_words = data["context_words"]
            
            logger.info("用户数据导入成功")
        
        except Exception as e:
            logger.error(f"导入用户数据失败: {e}")
