#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EyeTalk 词库管理工具
用于管理和更新拼音词库，支持搜狗词库集成
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import json
from typing import Dict, List, Set
from collections import defaultdict, Counter

from utils.logger import get_logger
from utils.file_utils import save_json, load_json
from utils.sogou_dict_loader import SogouDictLoader

logger = get_logger(__name__)


class DictManager:
    """词库管理器"""
    
    def __init__(self):
        """初始化词库管理器"""
        self.sogou_loader = SogouDictLoader()
        self.base_dict_path = "data/pinyin_dict.json"
        self.enhanced_dict_path = "data/pinyin_dict_enhanced.json"
        self.user_dict_path = "data/user_dict.json"
        self.phrase_dict_path = "data/phrase_dict.json"
        
        logger.info("词库管理器初始化完成")
    
    def create_base_enhanced_dict(self):
        """创建基础增强词典（不依赖网络）"""
        print("创建基础增强词典...")
        
        # 加载原始词典
        base_dict = load_json(self.base_dict_path) or {}
        print(f"加载基础词典: {len(base_dict)} 个拼音")
        
        # 扩展词典
        enhanced_dict = defaultdict(list)
        
        # 复制基础词典
        for pinyin, words in base_dict.items():
            enhanced_dict[pinyin].extend(words)
        
        # 添加更多常用词汇
        additional_words = self._get_additional_words()
        
        for pinyin, words in additional_words.items():
            existing = set(enhanced_dict[pinyin])
            new_words = [w for w in words if w not in existing]
            enhanced_dict[pinyin].extend(new_words)
        
        # 保存增强词典
        save_json(dict(enhanced_dict), self.enhanced_dict_path)
        print(f"增强词典创建完成: {len(enhanced_dict)} 个拼音")
        
        return True
    
    def _get_additional_words(self) -> Dict[str, List[str]]:
        """获取额外的词汇"""
        additional = {
            # 常用动词
            "zou": ["走", "奏"],
            "pao": ["跑", "泡", "炮"],
            "fei": ["飞", "非", "费", "肥"],
            "tiao": ["跳", "条", "调"],
            "zhan": ["站", "战", "占"],
            "zuo": ["坐", "做", "作", "左"],
            "tang": ["躺", "糖", "汤", "堂"],
            "shui": ["睡", "水", "谁"],
            
            # 常用形容词
            "da": ["大", "打", "达"],
            "xiao": ["小", "笑", "校"],
            "gao": ["高", "告"],
            "ai": ["矮", "爱", "哀"],
            "pang": ["胖", "旁"],
            "shou": ["瘦", "手", "受", "收"],
            "piao": ["漂", "票", "飘"],
            "chou": ["丑", "抽", "愁"],
            
            # 身体部位
            "tou": ["头", "投", "偷"],
            "lian": ["脸", "连", "联", "练"],
            "yan": ["眼", "言", "严", "研"],
            "bi": ["鼻", "比", "笔", "必"],
            "zui": ["嘴", "最", "醉"],
            "er": ["耳", "而", "二"],
            "bo": ["脖", "博", "薄"],
            "xiong": ["胸", "雄", "兄"],
            "bei": ["背", "北", "被", "杯"],
            "yao": ["腰", "要", "药", "摇"],
            "tui": ["腿", "推", "退"],
            "jiao": ["脚", "叫", "教", "交"],
            
            # 家庭称谓
            "ba": ["爸", "八", "把", "吧"],
            "ma": ["妈", "马", "吗", "麻"],
            "ye": ["爷", "也", "夜", "叶"],
            "nai": ["奶", "耐"],
            "ge": ["哥", "个", "各", "歌"],
            "jie": ["姐", "接", "街", "结"],
            "di": ["弟", "地", "第", "低"],
            "mei": ["妹", "没", "美", "每"],
            
            # 食物
            "fan": ["饭", "反", "返"],
            "cai": ["菜", "才", "财"],
            "rou": ["肉", "柔"],
            "yu": ["鱼", "与", "于", "语", "雨"],
            "dan": ["蛋", "但", "单", "担"],
            "nai": ["奶", "耐"],
            "shui": ["水", "睡", "谁"],
            "cha": ["茶", "查", "差"],
            "jiu": ["酒", "就", "九", "久"],
            
            # 颜色
            "hong": ["红", "洪"],
            "huang": ["黄", "皇", "慌"],
            "lan": ["蓝", "懒", "烂"],
            "lv": ["绿", "律"],
            "zi": ["紫", "自", "字", "子"],
            "hei": ["黑"],
            "bai": ["白", "百", "拜"],
            "hui": ["灰", "会", "回", "挥"],
            
            # 数字
            "ling": ["零", "领", "另", "灵"],
            "yi": ["一", "以", "已", "意", "医"],
            "er": ["二", "而", "耳"],
            "san": ["三", "散"],
            "si": ["四", "死", "思", "私"],
            "wu": ["五", "无", "物", "务", "午"],
            "liu": ["六", "流", "留"],
            "qi": ["七", "其", "起", "气", "期"],
            "ba": ["八", "把", "爸", "吧"],
            "jiu": ["九", "就", "久", "酒"],
            "shi": ["十", "是", "时", "事", "实"],
            
            # 方位
            "shang": ["上", "商", "伤"],
            "xia": ["下", "夏", "吓"],
            "zuo": ["左", "做", "作", "坐"],
            "you": ["右", "有", "又", "游"],
            "qian": ["前", "钱", "千", "签"],
            "hou": ["后", "候", "厚"],
            "li": ["里", "理", "力", "立", "利"],
            "wai": ["外", "歪"],
            "zhong": ["中", "重", "种", "众"],
            "dong": ["东", "动", "懂", "冬"],
            "xi": ["西", "系", "希", "习", "喜"],
            "nan": ["南", "男", "难"],
            "bei": ["北", "背", "被", "杯"],
            
            # 时间
            "nian": ["年", "念"],
            "yue": ["月", "越", "约"],
            "ri": ["日"],
            "tian": ["天", "田", "甜", "添"],
            "xiao": ["小", "笑", "校", "效"],
            "shi": ["时", "是", "十", "事", "实"],
            "fen": ["分", "份", "粉"],
            "miao": ["秒", "妙"],
            "zao": ["早", "造", "糟"],
            "wan": ["晚", "完", "万", "玩"],
            
            # 医疗健康
            "bing": ["病", "并", "冰"],
            "teng": ["疼", "腾"],
            "yao": ["药", "要", "腰", "摇"],
            "yi": ["医", "一", "以", "已", "意"],
            "yuan": ["院", "远", "元", "原", "园"],
            "hu": ["护", "呼", "湖", "胡", "户"],
            "shi": ["士", "是", "时", "十", "事"],
            "zhen": ["针", "真", "震"],
            "liao": ["疗", "了", "料", "聊"],
            "shou": ["手", "受", "收", "首"],
            "shu": ["术", "书", "数", "树"],
            
            # 情感
            "ai": ["爱", "哀", "矮", "癌"],
            "hen": ["恨", "很"],
            "xi": ["喜", "西", "系", "希", "习"],
            "nu": ["怒", "努"],
            "le": ["乐", "了"],
            "ku": ["哭", "苦", "库"],
            "xiao": ["笑", "小", "校", "效"],
            "pa": ["怕", "爬"],
            "dan": ["担", "但", "单", "蛋"],
            "xin": ["心", "新", "信"]
        }
        
        return additional
    
    def create_phrase_dict(self):
        """创建短语词典"""
        print("创建短语词典...")
        
        phrases = {
            # 日常问候
            "greetings": [
                "你好", "早上好", "下午好", "晚上好", "晚安",
                "再见", "欢迎", "谢谢", "不客气", "对不起", "没关系"
            ],
            
            # 基本需求
            "basic_needs": [
                "我要", "我想", "我需要", "请给我", "帮助我",
                "我饿了", "我渴了", "我累了", "我困了", "我冷了", "我热了"
            ],
            
            # 医疗相关
            "medical": [
                "我不舒服", "我头疼", "我肚子疼", "我发烧了", "我咳嗽",
                "叫医生", "我要吃药", "我要休息", "我要检查", "救命"
            ],
            
            # 情感表达
            "emotions": [
                "我高兴", "我难过", "我生气", "我害怕", "我担心",
                "我爱你", "我想你", "我关心你", "我支持你"
            ],
            
            # 时间相关
            "time": [
                "现在几点", "今天星期几", "明天", "昨天", "下周", "下个月",
                "等一下", "快点", "慢点", "时间到了"
            ],
            
            # 位置方向
            "location": [
                "在哪里", "去哪里", "回家", "出去", "进来", "上楼", "下楼",
                "左边", "右边", "前面", "后面", "旁边"
            ]
        }
        
        # 保存短语词典
        save_json(phrases, self.phrase_dict_path)
        print(f"短语词典创建完成: {sum(len(v) for v in phrases.values())} 个短语")
        
        return True
    
    def analyze_dict_stats(self):
        """分析词典统计信息"""
        print("\n=== 词典统计分析 ===")
        
        # 基础词典
        base_dict = load_json(self.base_dict_path) or {}
        base_word_count = sum(len(words) for words in base_dict.values())
        print(f"基础词典: {len(base_dict)} 个拼音, {base_word_count} 个词汇")
        
        # 增强词典
        if os.path.exists(self.enhanced_dict_path):
            enhanced_dict = load_json(self.enhanced_dict_path) or {}
            enhanced_word_count = sum(len(words) for words in enhanced_dict.values())
            print(f"增强词典: {len(enhanced_dict)} 个拼音, {enhanced_word_count} 个词汇")
            print(f"增加词汇: {enhanced_word_count - base_word_count} 个")
        
        # 短语词典
        if os.path.exists(self.phrase_dict_path):
            phrase_dict = load_json(self.phrase_dict_path) or {}
            phrase_count = sum(len(phrases) for phrases in phrase_dict.values())
            print(f"短语词典: {len(phrase_dict)} 个类别, {phrase_count} 个短语")
        
        # 拼音覆盖率分析
        print(f"\n拼音覆盖率分析:")
        all_pinyin = set()
        for pinyin in base_dict.keys():
            all_pinyin.add(pinyin)
        
        single_syllable = [p for p in all_pinyin if len(p) <= 3]
        multi_syllable = [p for p in all_pinyin if len(p) > 3]
        
        print(f"单音节拼音: {len(single_syllable)} 个")
        print(f"多音节拼音: {len(multi_syllable)} 个")
        
        # 词汇长度分析
        word_lengths = Counter()
        for words in base_dict.values():
            for word in words:
                word_lengths[len(word)] += 1
        
        print(f"\n词汇长度分布:")
        for length in sorted(word_lengths.keys()):
            print(f"  {length}字词: {word_lengths[length]} 个")
    
    def optimize_dict(self):
        """优化词典"""
        print("优化词典...")
        
        # 加载词典
        dict_data = load_json(self.enhanced_dict_path) or load_json(self.base_dict_path) or {}
        
        optimized_dict = {}
        
        for pinyin, words in dict_data.items():
            # 去重
            unique_words = list(dict.fromkeys(words))
            
            # 按词汇长度和常用程度排序
            sorted_words = sorted(unique_words, key=lambda w: (len(w), w))
            
            # 限制每个拼音的词汇数量
            optimized_dict[pinyin] = sorted_words[:15]
        
        # 保存优化后的词典
        optimized_path = "data/pinyin_dict_optimized.json"
        save_json(optimized_dict, optimized_path)
        
        print(f"词典优化完成: {optimized_path}")
        return True
    
    def export_for_eyetalk(self):
        """导出供EyeTalk使用的词典"""
        print("导出EyeTalk词典...")
        
        # 选择最佳词典
        if os.path.exists(self.enhanced_dict_path):
            source_dict = load_json(self.enhanced_dict_path)
            print("使用增强词典")
        else:
            source_dict = load_json(self.base_dict_path)
            print("使用基础词典")
        
        if not source_dict:
            print("错误: 无法加载词典")
            return False
        
        # 备份原词典
        backup_path = "data/pinyin_dict_backup.json"
        if os.path.exists(self.base_dict_path):
            import shutil
            shutil.copy2(self.base_dict_path, backup_path)
            print(f"原词典已备份到: {backup_path}")
        
        # 更新主词典
        save_json(source_dict, self.base_dict_path)
        print(f"EyeTalk词典更新完成: {len(source_dict)} 个拼音")
        
        return True


def main():
    """主函数"""
    print("EyeTalk 词库管理工具")
    print("=" * 40)
    
    manager = DictManager()
    
    while True:
        print("\n请选择操作:")
        print("1. 创建基础增强词典")
        print("2. 创建短语词典")
        print("3. 分析词典统计")
        print("4. 优化词典")
        print("5. 导出EyeTalk词典")
        print("6. 更新搜狗词库（需要网络）")
        print("0. 退出")
        
        choice = input("\n请输入选择 (0-6): ").strip()
        
        if choice == "1":
            manager.create_base_enhanced_dict()
        elif choice == "2":
            manager.create_phrase_dict()
        elif choice == "3":
            manager.analyze_dict_stats()
        elif choice == "4":
            manager.optimize_dict()
        elif choice == "5":
            manager.export_for_eyetalk()
        elif choice == "6":
            print("搜狗词库更新功能需要合法的词库来源...")
            print("请参考 utils/sogou_dict_loader.py 实现")
        elif choice == "0":
            print("退出词库管理工具")
            break
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    main()
